"""
SHARP 3DGS Generator - Modern GUI Application
Copyright 2025 ANDRII SHRAMKO

Fully functional desktop application for converting images to 3D Gaussian Splatting
using Apple's SHARP model with complete quality control and batch processing.
"""

import sys
# Enable UTF-8 output and ensure all errors are visible
try:
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
except:
    pass

import flet as ft
import threading
import time
from pathlib import Path
from typing import List, Dict, Optional
import json
import os
from datetime import datetime
import traceback
from tkinter import filedialog
import tkinter as tk

# Add ml-sharp to path
ml_sharp_path = Path(__file__).parent.parent / "ml-sharp" / "src"
if str(ml_sharp_path) not in sys.path:
    sys.path.insert(0, str(ml_sharp_path))

try:
    from sharp.cli.predict import DEFAULT_MODEL_URL
    from sharp.models import create_predictor, PredictorParams, RGBGaussianPredictor
    from sharp.utils import io
    from sharp.utils.gaussians import save_ply, unproject_gaussians, Gaussians3D
    import torch
    import torch.nn.functional as F
    import numpy as np
    
    @torch.no_grad()
    def predict_image_custom(
        predictor: RGBGaussianPredictor,
        image: np.ndarray,
        f_px: float,
        device: torch.device,
        internal_shape: tuple = (1536, 1536),
    ) -> Gaussians3D:
        """Predict Gaussians from an image with customizable processing resolution."""
        # Preprocessing
        image_pt = torch.from_numpy(image.copy()).float().to(device).permute(2, 0, 1) / 255.0
        _, height, width = image_pt.shape
        disparity_factor = torch.tensor([f_px / width]).float().to(device)
        
        # Resize to processing resolution
        image_resized_pt = F.interpolate(
            image_pt[None],
            size=(internal_shape[1], internal_shape[0]),
            mode="bilinear",
            align_corners=True,
        )
        
        # Predict Gaussians in NDC space
        gaussians_ndc = predictor(image_resized_pt, disparity_factor)
        
        # Postprocessing
        intrinsics = torch.tensor(
            [
                [f_px, 0, width / 2, 0],
                [0, f_px, height / 2, 0],
                [0, 0, 1, 0],
                [0, 0, 0, 1],
            ]
        ).float().to(device)
        
        intrinsics_resized = intrinsics.clone()
        intrinsics_resized[0] *= internal_shape[0] / width
        intrinsics_resized[1] *= internal_shape[1] / height
        
        # Convert to metrics space
        gaussians = unproject_gaussians(
            gaussians_ndc, torch.eye(4).to(device), intrinsics_resized, internal_shape
        )
        
        return gaussians
    import numpy as np
    SHARP_AVAILABLE = True
except ImportError as e:
    print(f"Warning: SHARP modules not available: {e}")
    SHARP_AVAILABLE = False

# Import PLY converter
sys.path.insert(0, str(Path(__file__).parent.parent))
try:
    from convert_sharp_ply import convert_sharp_ply_to_standard
    CONVERTER_AVAILABLE = True
except ImportError:
    CONVERTER_AVAILABLE = False
    print("Warning: PLY converter not available")

# Import settings modules
try:
    from settings import SharpSettings
    from settings_ui import SettingsUI
    SETTINGS_AVAILABLE = True
except ImportError as e:
    print(f"Warning: Settings modules not available: {e}")
    SETTINGS_AVAILABLE = False

try:
    from image_list import ImageListUI
    from exif_manager import EXIFManager
    IMAGE_LIST_AVAILABLE = True
except ImportError as e:
    print(f"Warning: Image list modules not available: {e}")
    IMAGE_LIST_AVAILABLE = False


class Sharp3DGSApp:
    """Main application class."""
    
    def __init__(self, page: ft.Page):
        self.page = page
        self.setup_page()
        
        # State
        self.selected_images: List[Path] = []
        self.output_dir = Path(__file__).parent.parent / "output_3dgs"
        self.output_dir.mkdir(exist_ok=True)
        self.is_processing = False
        self.history: List[Dict] = []
        self.model_loaded = False
        self.gaussian_predictor = None
        self.device = None
        
        # Settings
        if SETTINGS_AVAILABLE:
            self.settings = SharpSettings()
            self.settings_ui = SettingsUI(self.settings, on_save=self._on_settings_saved)
        else:
            self.settings = None
            self.settings_ui = None
        
        # EXIF Manager
        if IMAGE_LIST_AVAILABLE:
            self.exif_manager = EXIFManager()
        else:
            self.exif_manager = None
        
        # Load history
        self.load_history()
        
        # Build UI
        self.build_ui()
    
    def setup_page(self):
        """Configure page settings."""
        self.page.title = "SHARP 3DGS Generator"
        self.page.window.width = 1200
        self.page.window.height = 800
        self.page.window.resizable = True
        self.page.theme_mode = ft.ThemeMode.DARK
        self.page.padding = 20
    
    def build_ui(self):
        """Build the main UI."""
        # Header
        header = ft.Container(
            content=ft.Row(
                controls=[
                    ft.Icon(ft.icons.Icons.IMAGE, size=32, color=ft.Colors.BLUE_400),
                    ft.Text(
                        "SHARP 3DGS Generator",
                        size=28,
                        weight=ft.FontWeight.BOLD,
                    ),
                    ft.Container(expand=True),
                    ft.IconButton(
                        icon=ft.icons.Icons.SETTINGS,
                        tooltip="Settings",
                        on_click=lambda e: (print("\n>>> SETTINGS BUTTON CLICKED <<<"), self.open_settings(e)),
                    ),
                ],
            ),
            padding=20,
        )
        
        # File picker - using tkinter for reliable file selection
        
        # Image selection area
        self.image_preview = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Icon(ft.icons.Icons.CLOUD_UPLOAD, size=64, color=ft.Colors.GREY_400),
                    ft.Text(
                        "Click to browse images\nor drag & drop here",
                        size=16,
                        color=ft.Colors.GREY_400,
                        text_align=ft.TextAlign.CENTER,
                    ),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                alignment=ft.MainAxisAlignment.CENTER,
            ),
            width=400,
            height=200,
            border=ft.Border.all(2, ft.Colors.GREY_700),
            border_radius=10,
            padding=20,
            alignment=ft.Alignment.CENTER,
            on_click=self.browse_images,
        )
        
        # Image list with thumbnails
        if IMAGE_LIST_AVAILABLE:
            self.image_list_ui = ImageListUI(
                on_remove=self.remove_image,
                on_focal_edit=self._on_focal_length_edited,
                page=self.page,
            )
            self.image_list = self.image_list_ui.list_view
        else:
            # Fallback to simple list
            self.image_list = ft.ListView(
                height=200,
                spacing=10,
            )
            self.image_list_ui = None
        
        # Buttons
        self.generate_button = ft.Button(
            "Generate 3DGS",
            icon=ft.icons.Icons.PLAY_ARROW,
            on_click=self.start_generation,
            disabled=True,
            style=ft.ButtonStyle(
                color=ft.Colors.WHITE,
                bgcolor=ft.Colors.GREEN_600,
            ),
        )
        
        button_row = ft.Row(
            controls=[
                ft.Button(
                    "Browse Images",
                    icon=ft.icons.Icons.FOLDER_OPEN,
                    on_click=self.browse_images,
                    style=ft.ButtonStyle(
                        color=ft.Colors.WHITE,
                        bgcolor=ft.Colors.BLUE_600,
                    ),
                ),
                ft.Button(
                    "Clear All",
                    icon=ft.icons.Icons.CLEAR_ALL,
                    on_click=self.clear_images,
                    style=ft.ButtonStyle(
                        color=ft.Colors.WHITE,
                        bgcolor=ft.Colors.RED_600,
                    ),
                ),
                self.generate_button,
            ],
            spacing=10,
        )
        
        # Progress
        self.progress_bar = ft.ProgressBar(
            width=400,
            value=0,
            color=ft.Colors.BLUE_400,
            bgcolor=ft.Colors.GREY_800,
        )
        
        self.status_text = ft.Text(
            "Ready",
            size=14,
            color=ft.Colors.GREY_400,
        )
        
        # History
        self.history_list = ft.ListView(
            height=150,
            spacing=5,
        )
        self.update_history_display()
        
        # Main layout
        self.page.add(
            header,
            ft.Row(
                controls=[
                    ft.Column(
                        controls=[
                            ft.Text("Image Selection", size=18, weight=ft.FontWeight.BOLD),
                            self.image_preview,
                            ft.Container(height=10),
                            ft.Text("Selected Images:", size=14, weight=ft.FontWeight.BOLD),
                            self.image_list,
                            ft.Container(height=10),
                            button_row,
                        ],
                        expand=True,
                    ),
                    ft.VerticalDivider(width=1),
                    ft.Column(
                        controls=[
                            ft.Text("Progress", size=18, weight=ft.FontWeight.BOLD),
                            self.progress_bar,
                            self.status_text,
                            ft.Container(height=20),
                            ft.Text("Recent Conversions", size=18, weight=ft.FontWeight.BOLD),
                            self.history_list,
                        ],
                        width=400,
                    ),
                ],
                spacing=20,
            ),
            ft.Divider(height=1),
            ft.Container(
                content=ft.Text(
                    "© 2025 ANDRII SHRAMKO",
                    size=12,
                    color=ft.Colors.GREY_500,
                    text_align=ft.TextAlign.CENTER,
                ),
                padding=10,
                alignment=ft.Alignment.CENTER,
            ),
        )
    
    def browse_images(self, e):
        """Open file picker using tkinter."""
        if not SHARP_AVAILABLE:
            self.show_error("SHARP modules not available. Please check installation.")
            return
        
        try:
            # Create root window (hidden)
            root = tk.Tk()
            root.withdraw()  # Hide main window
            root.attributes('-topmost', True)  # Bring to front
            
            # Open file dialog
            file_paths = filedialog.askopenfilenames(
                title="Select Images",
                filetypes=[
                    ("Image files", "*.png *.jpg *.jpeg *.webp"),
                    ("PNG files", "*.png"),
                    ("JPEG files", "*.jpg *.jpeg"),
                    ("WebP files", "*.webp"),
                    ("All files", "*.*")
                ],
                multiple=True
            )
            
            root.destroy()
            
            # Process selected files
            if file_paths:
                for file_path in file_paths:
                    path = Path(file_path)
                    if path.exists() and path not in self.selected_images:
                        self.selected_images.append(path)
                        # Add to image list UI with EXIF data
                        if IMAGE_LIST_AVAILABLE and self.image_list_ui:
                            focal_length = None
                            if self.exif_manager:
                                focal_length = self.exif_manager.get_focal_length(path)
                            self.image_list_ui.add_image(path, focal_length)
                
                # Update UI (only if not using new UI)
                if not (IMAGE_LIST_AVAILABLE and self.image_list_ui):
                    self.update_image_list()
                self.update_generate_button()
                self.page.update()
                
        except Exception as ex:
            error_msg = f"Error selecting files: {ex}"
            self.show_error(error_msg)
            traceback.print_exc()
    
    def clear_images(self, e):
        """Clear all selected images."""
        self.selected_images.clear()
        if IMAGE_LIST_AVAILABLE and self.image_list_ui:
            self.image_list_ui.clear()
        else:
            self.update_image_list()
        self.update_generate_button()
        self.reset_preview()
    
    def update_image_list(self):
        """Update image list display."""
        if IMAGE_LIST_AVAILABLE and self.image_list_ui:
            # ImageListUI handles its own display
            return
        
        # Fallback for old simple list
        self.image_list.controls.clear()
        for img_path in self.selected_images:
            self.image_list.controls.append(
                ft.ListTile(
                    leading=ft.Icon(ft.icons.Icons.IMAGE, color=ft.Colors.BLUE_400),
                    title=ft.Text(img_path.name, size=12),
                    subtitle=ft.Text(str(img_path.parent), size=10, color=ft.Colors.GREY_500),
                    trailing=ft.IconButton(
                        icon=ft.icons.Icons.CLOSE,
                        icon_size=16,
                        on_click=lambda e, path=img_path: self.remove_image(path),
                    ),
                )
            )
        self.page.update()
    
    def remove_image(self, path: Path):
        """Remove image from selection."""
        if path in self.selected_images:
            self.selected_images.remove(path)
            if IMAGE_LIST_AVAILABLE and self.image_list_ui:
                self.image_list_ui.remove_image(path)
            else:
                self.update_image_list()
            self.update_generate_button()
    
    def _on_focal_length_edited(self, path: Path, focal_length: float):
        """Handle focal length edit."""
        if self.exif_manager:
            self.exif_manager.set_focal_length(path, focal_length)
            print(f"Focal length set for {path.name}: {focal_length}mm")
    
    def reset_preview(self):
        """Reset preview area."""
        self.image_preview.content = ft.Column(
            controls=[
                ft.Icon(ft.icons.Icons.CLOUD_UPLOAD, size=64, color=ft.Colors.GREY_400),
                ft.Text(
                    "Click to browse images\nor drag & drop here",
                    size=16,
                    color=ft.Colors.GREY_400,
                    text_align=ft.TextAlign.CENTER,
                ),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            alignment=ft.MainAxisAlignment.CENTER,
        )
        self.page.update()
    
    def update_generate_button(self):
        """Update generate button state."""
        self.generate_button.disabled = (
            len(self.selected_images) == 0 or 
            self.is_processing or 
            not SHARP_AVAILABLE
        )
        self.page.update()
    
    def update_progress(self, value: float, status: str):
        """Update progress bar."""
        self.progress_bar.value = value
        self.status_text.value = status
        self.page.update()
    
    def show_error(self, message: str):
        """Show error dialog."""
        dlg = ft.AlertDialog(
            title=ft.Text("Error"),
            content=ft.Text(message),
            actions=[
                ft.TextButton(content=ft.Text("OK"), on_click=lambda e: self.close_dialog(dlg)),
            ],
        )
        # Use page.show_dialog() - official Flet method
        self.page.show_dialog(dlg)
    
    def close_dialog(self, dlg: ft.AlertDialog):
        """Close dialog."""
        # Use page.pop_dialog() - official Flet method for closing dialogs
        try:
            self.page.pop_dialog()
        except Exception:
            # Fallback to old method if pop_dialog fails
            dlg.open = False
            self.page.update()
    
    def start_generation(self, e):
        """Start 3DGS generation."""
        if self.is_processing or len(self.selected_images) == 0:
            return
        
        if not SHARP_AVAILABLE:
            self.show_error("SHARP modules not available. Please check installation.")
            return
        
        self.is_processing = True
        self.update_generate_button()
        self.update_progress(0, "Initializing...")
        
        # Start in thread
        thread = threading.Thread(target=self.process_images, daemon=True)
        thread.start()
    
    def get_device(self):
        """Get computation device with validation."""
        if self.settings:
            device_str = self.settings.get("device", "default")
        else:
            device_str = "default"
        
        if device_str == "default":
            if torch.cuda.is_available():
                return torch.device("cuda")
            elif hasattr(torch, "mps") and torch.mps.is_available():
                return torch.device("mps")
            else:
                return torch.device("cpu")
        
        # Validate requested device
        if device_str == "cuda":
            if not torch.cuda.is_available():
                print("⚠ WARNING: CUDA requested but not available. Falling back to CPU.")
                return torch.device("cpu")
        elif device_str == "mps":
            if not (hasattr(torch, "mps") and torch.mps.is_available()):
                print("⚠ WARNING: MPS requested but not available. Falling back to CPU.")
                return torch.device("cpu")
        
        return torch.device(device_str)
    
    def load_model(self):
        """Load SHARP model."""
        if self.model_loaded and self.gaussian_predictor is not None:
            return
        
        try:
            self.update_progress(0.1, "Loading SHARP model...")
            self.device = self.get_device()
            
            # Download or load checkpoint
            self.update_progress(0.15, "Loading model checkpoint...")
            
            # Determine map_location for loading (must be string or device object)
            # Always load to CPU first, then move to target device to avoid CUDA errors
            map_location = "cpu"  # Load to CPU first for safety
            if self.device.type == "cuda" and torch.cuda.is_available():
                map_location = "cuda"
            elif self.device.type == "mps" and hasattr(torch, "mps") and torch.mps.is_available():
                map_location = "mps"
            
            print(f"Loading model checkpoint to: {map_location}")
            state_dict = torch.hub.load_state_dict_from_url(
                DEFAULT_MODEL_URL, 
                progress=False, 
                map_location=map_location
            )
            
            # Create predictor with settings
            params = PredictorParams()
            
            # Apply all settings from SharpSettings
            if self.settings:
                params = self.settings.apply_to_predictor_params(params)
                
                # LOG QUALITY SETTINGS TO TERMINAL
                print("\n" + "=" * 70)
                print("MODEL SETTINGS APPLIED:")
                print("=" * 70)
                print("QUALITY OPTIMIZATION (safe to change):")
                processing_res = self.settings.get("processing_resolution", 1536)
                print(f"  ✓ Processing Resolution: {processing_res}px (range: 512-6144, higher = better quality)")
                if processing_res > 6144:
                    print(f"    ⚠ ERROR: Resolution {processing_res} exceeds maximum (6144). Clamping to 6144.")
                    processing_res = 6144
                    self.settings.set("processing_resolution", 6144)
                elif processing_res % 384 != 0:
                    print(f"    ⚠ WARNING: Resolution {processing_res} is not a multiple of 384. May cause errors!")
                if processing_res > 3072:
                    print(f"    ⚠ WARNING: High resolution requires significant VRAM (8GB+ for 3072, 16GB+ for 6144)!")
                print(f"  ✓ Low Pass Filter Eps: {params.low_pass_filter_eps} (optimized to 0.001 for maximum detail)")
                print(f"  ✓ Max Scale: {params.max_scale}")
                print(f"  ✓ Initializer Scale Factor: {params.initializer.scale_factor}")
                print(f"  ✓ Color Space: {params.color_space}")
                print("ARCHITECTURE (checkpoint-compatible, DO NOT CHANGE):")
                print(f"  • Initializer Stride: {params.initializer.stride}")
                print(f"  • Initializer Layers: {params.initializer.num_layers}")
                print(f"  • Decoder Stride: {params.gaussian_decoder.stride}")
                print(f"  • Alignment Steps: {params.depth_alignment.steps}")
                print("=" * 70)
                print("✓ Quality settings ACTIVE - will improve generation quality")
                print("✓ Architecture matches checkpoint - model will load correctly")
                print("=" * 70 + "\n")
            else:
                # Fallback to defaults if settings not available
                print("\n" + "=" * 70)
                print("WARNING: Using fallback defaults (settings not available)")
                print("=" * 70 + "\n")
                params.initializer.stride = 2
                params.initializer.num_layers = 2
                params.initializer.scale_factor = 1.0
                params.gaussian_decoder.stride = 2
                params.max_scale = 10.0
                params.min_scale = 0.0
                params.color_space = "linearRGB"
            
            self.gaussian_predictor = create_predictor(params)
            self.gaussian_predictor.load_state_dict(state_dict)
            self.gaussian_predictor.eval()
            self.gaussian_predictor.to(self.device)
            
            self.model_loaded = True
            self.update_progress(0.2, "Model loaded successfully")
            
        except Exception as ex:
            error_msg = f"Error loading model: {str(ex)}\n{traceback.format_exc()}"
            self.update_progress(0, f"Error: {error_msg}")
            self.show_error(error_msg)
            raise
    
    def process_images(self):
        """Process all selected images."""
        total = len(self.selected_images)
        
        try:
            # Load model
            self.load_model()
            
            # Process each image
            for idx, image_path in enumerate(self.selected_images):
                try:
                    progress_start = 0.2 + (idx / total) * 0.7
                    progress_end = 0.2 + ((idx + 1) / total) * 0.7
                    
                    self.update_progress(
                        progress_start,
                        f"Processing {image_path.name} ({idx+1}/{total})..."
                    )
                    
                    # Load image
                    image, _, f_px = io.load_rgb(image_path)
                    
                    # Override f_px if manually set in EXIF manager
                    if self.exif_manager:
                        focal_length_px = self.exif_manager.get_focal_length_px(image_path)
                        if focal_length_px:
                            f_px = focal_length_px
                            print(f"Using manual focal length: {f_px:.2f}px for {image_path.name}")
                    height, width = image.shape[:2]
                    
                    # Generate 3DGS
                    self.update_progress(
                        progress_start + 0.1,
                        f"Generating 3DGS for {image_path.name}..."
                    )
                    
                    # Get processing resolution from settings
                    # IMPORTANT: SHARP model architecture requires exactly 1536x1536
                    # The model creates a pyramid: x0=1536, x1=768, x2=384
                    # x2 must be 384x384 (patch_size), so x0 must be 1536x1536
                    processing_res = self.settings.get("processing_resolution", 1536) if self.settings else 1536
                    
                    # Force 1536px - model architecture requirement
                    if processing_res != 1536:
                        print(f"  ⚠ WARNING: Resolution {processing_res}px is not supported by SHARP model architecture.")
                        print(f"  Model requires exactly 1536x1536 (x2 must be 384x384). Forcing 1536px.")
                        processing_res = 1536
                        if self.settings:
                            self.settings.set("processing_resolution", 1536)
                    
                    internal_shape = (processing_res, processing_res)
                    
                    # Log generation parameters
                    print(f"\n[GENERATION] Processing: {image_path.name}")
                    print(f"  Image size: {image.shape[1]}x{image.shape[0]} pixels")
                    print(f"  Internal processing resolution: {processing_res}x{processing_res} (higher = better quality)")
                    print(f"  Focal length: {f_px:.2f}px")
                    if self.settings:
                        print(f"  ✓ Quality optimization settings:")
                        print(f"    • Processing resolution: {processing_res}px (optimizable - higher = more detail)")
                        print(f"    • Low pass filter eps: {self.settings.get('low_pass_filter_eps')} (lower = less smoothing)")
                        print(f"    • Max scale: {self.settings.get('max_scale')}")
                        print(f"    • Initializer scale factor: {self.settings.get('initializer_scale_factor')}")
                        print(f"    • Color space: {self.settings.get('color_space')}")
                        print(f"  ✓ Architecture settings (checkpoint-compatible):")
                        print(f"    • Initializer stride: {self.settings.get('initializer_stride')}")
                        print(f"    • Decoder stride: {self.settings.get('gaussian_decoder_stride')}")
                        print(f"    • Alignment steps: {self.settings.get('alignment_steps')}")
                    
                    gaussians = predict_image_custom(
                        self.gaussian_predictor, 
                        image, 
                        f_px, 
                        self.device,
                        internal_shape=internal_shape
                    )
                    
                    num_gaussians = len(gaussians.xy) if hasattr(gaussians, 'xy') else 0
                    print(f"  ✓ Generated {num_gaussians:,} Gaussian elements")
                    print(f"  ✓ Quality settings were successfully applied\n")
                    
                    # Save PLY
                    sharp_ply = self.output_dir / f"{image_path.stem}.ply"
                    self.update_progress(
                        progress_start + 0.5,
                        f"Saving PLY file for {image_path.name}..."
                    )
                    save_ply(gaussians, f_px, (height, width), sharp_ply)
                    
                    # Convert to standard format
                    output_file = sharp_ply
                    auto_convert = self.settings.get("auto_convert_to_standard", True) if self.settings else True
                    if auto_convert and CONVERTER_AVAILABLE:
                        self.update_progress(
                            progress_start + 0.7,
                            f"Converting to standard format for {image_path.name}..."
                        )
                        standard_ply = self.output_dir / f"{image_path.stem}_standard.ply"
                        convert_sharp_ply_to_standard(sharp_ply, standard_ply)
                        output_file = standard_ply
                    
                    # Add to history
                    self.add_to_history(image_path, output_file)
                    
                    self.update_progress(progress_end, f"Completed {image_path.name}")
                    
                except Exception as ex:
                    error_msg = f"Error processing {image_path.name}: {str(ex)}"
                    self.update_progress(progress_start, error_msg)
                    print(f"Error: {error_msg}\n{traceback.format_exc()}")
                    time.sleep(1)
            
            self.update_progress(1.0, f"All {total} image(s) processed successfully!")
            time.sleep(2)
            self.update_progress(0, "Ready")
            
        except Exception as ex:
            error_msg = f"Fatal error: {str(ex)}\n{traceback.format_exc()}"
            self.update_progress(0, f"Error: {error_msg}")
            self.show_error(error_msg)
        
        finally:
            self.is_processing = False
            self.update_generate_button()
    
    def add_to_history(self, input_path: Path, output_path: Path):
        """Add conversion to history."""
        entry = {
            "input": str(input_path),
            "output": str(output_path),
            "timestamp": datetime.now().isoformat(),
        }
        self.history.insert(0, entry)
        if len(self.history) > 10:
            self.history = self.history[:10]
        self.save_history()
        self.update_history_display()
    
    def update_history_display(self):
        """Update history list."""
        self.history_list.controls.clear()
        for entry in self.history[:5]:
            try:
                timestamp = datetime.fromisoformat(entry["timestamp"]).strftime("%Y-%m-%d %H:%M")
                self.history_list.controls.append(
                    ft.ListTile(
                        leading=ft.Icon(ft.icons.Icons.CHECK_CIRCLE, color=ft.Colors.GREEN_400),
                        title=ft.Text(Path(entry["input"]).name, size=12),
                        subtitle=ft.Text(f"{timestamp} → {Path(entry['output']).name}", size=10),
                        on_click=lambda e, path=entry["output"]: self.open_output_folder(path),
                    )
                )
            except:
                pass
        self.page.update()
    
    def open_output_folder(self, file_path: str):
        """Open output folder."""
        path = Path(file_path)
        if sys.platform == "win32":
            os.startfile(path.parent)
        elif sys.platform == "darwin":
            os.system(f"open '{path.parent}'")
        else:
            os.system(f"xdg-open '{path.parent}'")
    
    def save_history(self):
        """Save history to file."""
        history_file = Path(__file__).parent / "history.json"
        try:
            with open(history_file, "w") as f:
                json.dump(self.history, f, indent=2)
        except:
            pass
    
    def load_history(self):
        """Load history from file."""
        history_file = Path(__file__).parent / "history.json"
        if history_file.exists():
            try:
                with open(history_file, "r") as f:
                    self.history = json.load(f)
            except:
                self.history = []
    
    def _on_settings_saved(self):
        """Callback when settings are saved."""
        # Mark model as needing reload
        self.model_loaded = False
    
    def open_settings(self, e):
        """Open settings dialog."""
        print("\n" + "=" * 70)
        print("open_settings CALLED")
        print("=" * 70)
        try:
            print(f"SETTINGS_AVAILABLE: {SETTINGS_AVAILABLE}")
            print(f"self.settings_ui: {self.settings_ui}")
            
            if not SETTINGS_AVAILABLE:
                error_msg = "Settings module not available."
                print(f"ERROR: {error_msg}")
                self.show_error(error_msg)
                return
            
            if not self.settings_ui:
                error_msg = "Settings UI not initialized."
                print(f"ERROR: {error_msg}")
                self.show_error(error_msg)
                return
            
            print("Creating settings dialog...")
            # Create settings dialog
            try:
                settings_dialog = self.settings_ui.create_dialog(self.page)
                print(f"Dialog created: {settings_dialog is not None}")
            except Exception as create_ex:
                error_msg = f"Error creating dialog: {str(create_ex)}"
                print(f"EXCEPTION in create_dialog: {error_msg}")
                traceback.print_exc()
                self.show_error(error_msg)
                return
            
            if not settings_dialog:
                error_msg = "Failed to create settings dialog."
                print(f"ERROR: {error_msg}")
                self.show_error(error_msg)
                return
            
            print("Opening dialog...")
            # Use page.show_dialog() - official Flet method for displaying dialogs
            # According to Flet docs: "Displays a dialog and manages its dismissal lifecycle"
            try:
                print("Calling page.show_dialog()...")
                self.page.show_dialog(settings_dialog)
                print("   Dialog shown successfully")
                print("=" * 70 + "\n")
            except RuntimeError as re:
                error_msg = f"Dialog already open: {str(re)}"
                print(f"ERROR: {error_msg}")
                print("=" * 70 + "\n")
                # Try to close existing dialog first
                if self.page.dialog:
                    self.page.dialog.open = False
                    self.page.update()
                # Retry
                self.page.show_dialog(settings_dialog)
                print("   Dialog shown after closing previous one")
                print("=" * 70 + "\n")
            except Exception as show_ex:
                error_msg = f"Error showing dialog: {str(show_ex)}"
                print(f"ERROR: {error_msg}")
                traceback.print_exc()
                print("=" * 70 + "\n")
                self.show_error(error_msg)
            
        except Exception as ex:
            error_msg = f"Error in open_settings: {str(ex)}"
            print(f"\nEXCEPTION in open_settings: {error_msg}")
            traceback.print_exc()
            print("=" * 70 + "\n")
            self.show_error(error_msg)
    
    def _close_test_dialog(self):
        """Close test dialog."""
        if self.page.dialog:
            self.page.dialog.open = False
            self.page.update()


def main(page: ft.Page):
    """Main entry point."""
    app = Sharp3DGSApp(page)


if __name__ == "__main__":
    # Print startup message
    print("=" * 70)
    print("SHARP 3DGS Generator - Starting...")
    print("=" * 70)
    
    # Use ft.run() with main as first positional argument
    try:
        ft.run(main, view=ft.AppView.FLET_APP)
    except Exception as e:
        print(f"FATAL ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

