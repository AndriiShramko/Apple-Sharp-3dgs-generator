"""
SHARP 3DGS Generator - Modern GUI Application
Copyright 2025 ANDRII SHRAMKO

Modern desktop application for converting images to 3D Gaussian Splatting
using Apple's SHARP model with full quality control and batch processing.
"""

import flet as ft
import threading
import time
from pathlib import Path
from typing import List, Dict
import json
import os
from datetime import datetime
import sys

# Import SHARP modules
ml_sharp_path = Path(__file__).parent / "ml-sharp" / "src"
if str(ml_sharp_path) not in sys.path:
    sys.path.insert(0, str(ml_sharp_path))

from sharp.cli.predict import predict_image, DEFAULT_MODEL_URL
from sharp.models import create_predictor, PredictorParams
from sharp.utils import io
from sharp.utils.gaussians import save_ply
from convert_sharp_ply import convert_sharp_ply_to_standard
import torch
import torch.nn.functional as F
import numpy as np
import logging

# Configure logging
logging.basicConfig(level=logging.WARNING)
logging.getLogger("sharp").setLevel(logging.WARNING)


class Sharp3DGSApp:
    """Main application class for SHARP 3DGS Generator."""
    
    def __init__(self, page: ft.Page):
        self.page = page
        self.page.title = "SHARP 3DGS Generator"
        self.page.window.width = 1200
        self.page.window.height = 800
        self.page.window.resizable = True
        self.page.theme_mode = ft.ThemeMode.DARK
        self.page.padding = 20
        
        # State
        self.selected_images: List[Path] = []
        self.output_dir = Path("output_3dgs")
        self.output_dir.mkdir(exist_ok=True)
        self.is_processing = False
        self.current_progress = 0.0
        self.current_status = ""
        self.history: List[Dict] = []
        self.load_history()
        
        # Quality settings
        self.quality_settings = {
            "device": "default",
            "initializer_stride": 2,
            "initializer_num_layers": 2,
            "initializer_scale_factor": 1.0,
            "gaussian_decoder_stride": 2,
            "max_scale": 10.0,
            "min_scale": 0.0,
            "color_space": "linearRGB",
            "auto_convert_to_standard": True,
        }
        
        self.build_ui()
    
    def build_ui(self):
        """Build the main UI."""
        # Header
        header = ft.Container(
            content=ft.Row(
                controls=[
                    ft.Icon(ft.icons.Icons.PHOTO, size=32, color=ft.Colors.BLUE_400),
                    ft.Text(
                        "SHARP 3DGS Generator",
                        size=28,
                        weight=ft.FontWeight.BOLD,
                        color=ft.Colors.WHITE,
                    ),
                    ft.Container(expand=True),
                    ft.IconButton(
                        icon=ft.icons.Icons.SETTINGS,
                        tooltip="Settings",
                        on_click=self.open_settings,
                    ),
                ],
                alignment=ft.MainAxisAlignment.START,
            ),
            padding=ft.Padding(0, 0, 0, 20),
        )
        
        # Image selection area
        self.image_preview = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Icon(ft.icons.Icons.CLOUD_UPLOAD, size=64, color=ft.Colors.GREY_400),
                    ft.Text(
                        "Drag & Drop Images Here\nor click to browse",
                        size=16,
                        color=ft.Colors.GREY_400,
                        text_align=ft.TextAlign.CENTER,
                    ),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                alignment=ft.MainAxisAlignment.CENTER,
            ),
            width=400,
            height=300,
            border=ft.Border(
                ft.BorderSide(2, ft.Colors.GREY_700),
                ft.BorderSide(2, ft.Colors.GREY_700),
                ft.BorderSide(2, ft.Colors.GREY_700),
                ft.BorderSide(2, ft.Colors.GREY_700),
            ),
            border_radius=10,
            padding=20,
            alignment=ft.Alignment.CENTER,
            on_click=self.browse_images,
        )
        
        # File picker
        self.file_picker = ft.FilePicker()
        self.page.overlay.append(self.file_picker)
        
        # Image list
        self.image_list = ft.ListView(
            height=200,
            spacing=10,
        )
        
        # Buttons
        self.generate_button = ft.Button(
            "Generate 3DGS",
            icon=ft.icons.Icons.PLAY_ARROW,
            on_click=self.start_generation,
            style=ft.ButtonStyle(
                color=ft.Colors.WHITE,
                bgcolor=ft.Colors.GREEN_600,
            ),
            disabled=True,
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
        
        # Progress bar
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
        """Open file picker to select images."""
        def on_files_selected(e):
            if e and hasattr(e, 'files') and e.files:
                for file in e.files:
                    path = Path(file.path)
                    if path.exists() and path not in self.selected_images:
                        self.selected_images.append(path)
                self.update_image_list()
                self.update_generate_button()
        
        self.file_picker.on_result = on_files_selected
        self.file_picker.pick_files(
            dialog_title="Select Images",
            allowed_extensions=["png", "jpg", "jpeg", "webp"],
            allow_multiple=True,
        )
    
    def clear_images(self, e):
        """Clear all selected images."""
        self.selected_images.clear()
        self.update_image_list()
        self.update_generate_button()
        self.reset_preview()
    
    def update_image_list(self):
        """Update the image list display."""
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
        """Remove an image from the selection."""
        if path in self.selected_images:
            self.selected_images.remove(path)
            self.update_image_list()
            self.update_generate_button()
    
    def update_generate_button(self):
        """Update generate button state."""
        self.generate_button.disabled = len(self.selected_images) == 0 or self.is_processing
        self.page.update()
    
    def reset_preview(self):
        """Reset image preview area."""
        self.image_preview.content = ft.Column(
            controls=[
                ft.Icon(ft.icons.Icons.CLOUD_UPLOAD, size=64, color=ft.Colors.GREY_400),
                ft.Text(
                    "Drag & Drop Images Here\nor click to browse",
                    size=16,
                    color=ft.Colors.GREY_400,
                    text_align=ft.TextAlign.CENTER,
                ),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            alignment=ft.MainAxisAlignment.CENTER,
        )
        self.page.update()
    
    def update_progress(self, value: float, status: str):
        """Update progress bar and status."""
        self.current_progress = value
        self.current_status = status
        self.progress_bar.value = value
        self.status_text.value = status
        self.page.update()
    
    def start_generation(self, e):
        """Start 3DGS generation for selected images."""
        if self.is_processing or len(self.selected_images) == 0:
            return
        
        self.is_processing = True
        self.update_generate_button()
        self.update_progress(0, "Initializing...")
        
        # Start generation in separate thread
        thread = threading.Thread(target=self.process_images, daemon=True)
        thread.start()
    
    def process_images(self):
        """Process all selected images."""
        total = len(self.selected_images)
        
        try:
            # Load model once
            self.update_progress(0.1, "Loading SHARP model...")
            device = self.get_device()
            
            checkpoint_path = self.quality_settings.get("checkpoint_path")
            if checkpoint_path and Path(checkpoint_path).exists():
                state_dict = torch.load(checkpoint_path, map_location=device, weights_only=True)
            else:
                self.update_progress(0.15, "Downloading model (first time only)...")
                state_dict = torch.hub.load_state_dict_from_url(DEFAULT_MODEL_URL, progress=False, map_location=device)
            
            params = PredictorParams()
            # Apply quality settings
            params.initializer.stride = self.quality_settings["initializer_stride"]
            params.initializer.num_layers = self.quality_settings["initializer_num_layers"]
            params.initializer.scale_factor = self.quality_settings["initializer_scale_factor"]
            params.gaussian_decoder.stride = self.quality_settings["gaussian_decoder_stride"]
            params.max_scale = self.quality_settings["max_scale"]
            params.min_scale = self.quality_settings["min_scale"]
            params.color_space = self.quality_settings["color_space"]
            
            gaussian_predictor = create_predictor(params)
            gaussian_predictor.load_state_dict(state_dict)
            gaussian_predictor.eval()
            gaussian_predictor.to(device)
            
            self.update_progress(0.2, "Model loaded successfully")
            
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
                    height, width = image.shape[:2]
                    
                    # Predict
                    self.update_progress(
                        progress_start + 0.1,
                        f"Generating 3DGS for {image_path.name}..."
                    )
                    gaussians = predict_image(gaussian_predictor, image, f_px, device)
                    
                    # Save SHARP PLY
                    sharp_ply = self.output_dir / f"{image_path.stem}.ply"
                    self.update_progress(
                        progress_start + 0.5,
                        f"Saving 3DGS file for {image_path.name}..."
                    )
                    save_ply(gaussians, f_px, (height, width), sharp_ply)
                    
                    # Convert to standard format
                    if self.quality_settings["auto_convert_to_standard"]:
                        self.update_progress(
                            progress_start + 0.7,
                            f"Converting to standard format for {image_path.name}..."
                        )
                        standard_ply = self.output_dir / f"{image_path.stem}_standard.ply"
                        convert_sharp_ply_to_standard(sharp_ply, standard_ply)
                        output_file = standard_ply
                    else:
                        output_file = sharp_ply
                    
                    # Add to history
                    self.add_to_history(image_path, output_file)
                    
                    self.update_progress(progress_end, f"Completed {image_path.name}")
                    
                except Exception as ex:
                    self.update_progress(
                        progress_start,
                        f"Error processing {image_path.name}: {str(ex)}"
                    )
                    time.sleep(1)
            
            self.update_progress(1.0, f"All {total} image(s) processed successfully!")
            time.sleep(2)
            self.update_progress(0, "Ready")
            
        except Exception as ex:
            self.update_progress(0, f"Error: {str(ex)}")
        
        finally:
            self.is_processing = False
            self.update_generate_button()
    
    def get_device(self):
        """Get the appropriate device."""
        device_str = self.quality_settings["device"]
        if device_str == "default":
            if torch.cuda.is_available():
                return torch.device("cuda")
            elif hasattr(torch, "mps") and torch.mps.is_available():
                return torch.device("mps")
            else:
                return torch.device("cpu")
        return torch.device(device_str)
    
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
        """Update history list display."""
        self.history_list.controls.clear()
        for entry in self.history[:5]:
            timestamp = datetime.fromisoformat(entry["timestamp"]).strftime("%Y-%m-%d %H:%M")
            self.history_list.controls.append(
                ft.ListTile(
                    leading=ft.Icon(ft.icons.Icons.CHECK_CIRCLE, color=ft.Colors.GREEN_400),
                    title=ft.Text(Path(entry["input"]).name, size=12),
                    subtitle=ft.Text(f"{timestamp} → {Path(entry['output']).name}", size=10),
                    on_click=lambda e, path=entry["output"]: self.open_output_folder(path),
                )
            )
        self.page.update()
    
    def open_output_folder(self, file_path: str):
        """Open output folder in file explorer."""
        path = Path(file_path)
        if sys.platform == "win32":
            os.startfile(path.parent)
        elif sys.platform == "darwin":
            os.system(f"open '{path.parent}'")
        else:
            os.system(f"xdg-open '{path.parent}'")
    
    def save_history(self):
        """Save history to file."""
        history_file = Path("history.json")
        try:
            with open(history_file, "w") as f:
                json.dump(self.history, f, indent=2)
        except:
            pass
    
    def load_history(self):
        """Load history from file."""
        history_file = Path("history.json")
        if history_file.exists():
            try:
                with open(history_file, "r") as f:
                    self.history = json.load(f)
            except:
                self.history = []
    
    def open_settings(self, e):
        """Open settings dialog."""
        # Create controls with callbacks
        stride_slider = ft.Slider(
            value=self.quality_settings["initializer_stride"],
            min=1,
            max=4,
            divisions=3,
            label="{value}",
        )
        stride_slider.on_change = lambda e: self.update_setting("initializer_stride", int(e.control.value))
        
        layers_slider = ft.Slider(
            value=self.quality_settings["initializer_num_layers"],
            min=1,
            max=4,
            divisions=3,
            label="{value}",
        )
        layers_slider.on_change = lambda e: self.update_setting("initializer_num_layers", int(e.control.value))
        
        scale_slider = ft.Slider(
            value=self.quality_settings["initializer_scale_factor"],
            min=0.5,
            max=2.0,
            divisions=15,
            label="{value:.2f}",
        )
        scale_slider.on_change = lambda e: self.update_setting("initializer_scale_factor", e.control.value)
        
        max_scale_slider = ft.Slider(
            value=self.quality_settings["max_scale"],
            min=1.0,
            max=20.0,
            divisions=19,
            label="{value}",
        )
        max_scale_slider.on_change = lambda e: self.update_setting("max_scale", e.control.value)
        
        min_scale_slider = ft.Slider(
            value=self.quality_settings["min_scale"],
            min=0.0,
            max=5.0,
            divisions=10,
            label="{value}",
        )
        min_scale_slider.on_change = lambda e: self.update_setting("min_scale", e.control.value)
        
        convert_checkbox = ft.Checkbox(
            label="Auto convert to standard PLY format",
            value=self.quality_settings["auto_convert_to_standard"],
        )
        convert_checkbox.on_change = lambda e: self.update_setting("auto_convert_to_standard", e.control.value)
        
        # Create settings dialog
        settings_dialog = ft.AlertDialog(
            title=ft.Text("Quality Settings"),
            content=ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Text("Device:", size=14, weight=ft.FontWeight.BOLD),
                        ft.Dropdown(
                            value=self.quality_settings["device"],
                            options=[
                                ft.dropdown.Option("default", "Auto (Recommended)"),
                                ft.dropdown.Option("cuda", "CUDA (GPU)"),
                                ft.dropdown.Option("cpu", "CPU"),
                            ],
                        ),
                        ft.Divider(),
                        ft.Text("Initializer Stride:", size=14, weight=ft.FontWeight.BOLD),
                        stride_slider,
                        ft.Text("Number of Layers:", size=14, weight=ft.FontWeight.BOLD),
                        layers_slider,
                        ft.Text("Scale Factor:", size=14, weight=ft.FontWeight.BOLD),
                        scale_slider,
                        ft.Divider(),
                        ft.Text("Max Scale:", size=14, weight=ft.FontWeight.BOLD),
                        max_scale_slider,
                        ft.Text("Min Scale:", size=14, weight=ft.FontWeight.BOLD),
                        min_scale_slider,
                        ft.Divider(),
                        convert_checkbox,
                    ],
                    height=500,
                    scroll=ft.ScrollMode.AUTO,
                ),
                width=400,
                height=500,
            ),
            actions=[
                ft.TextButton("Close", on_click=lambda e: self.close_dialog(settings_dialog)),
            ],
        )
        self.page.dialog = settings_dialog
        settings_dialog.open = True
        self.page.update()
    
    def update_setting(self, key: str, value):
        """Update a quality setting."""
        self.quality_settings[key] = value
    
    def close_dialog(self, dialog: ft.AlertDialog):
        """Close dialog."""
        dialog.open = False
        self.page.update()


def main(page: ft.Page):
    """Main entry point."""
    app = Sharp3DGSApp(page)
    page.update()


if __name__ == "__main__":
    ft.app(target=main, view=ft.AppView.FLET_APP)




