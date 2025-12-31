"""
Image list UI module for SHARP 3DGS Generator.
Copyright 2025 ANDRII SHRAMKO

Provides UI components for displaying image list with thumbnails.
"""

import flet as ft
from pathlib import Path
from typing import List, Callable, Optional
from PIL import Image
import io
import base64


class ImageListItem:
    """Represents a single image in the list with metadata."""
    
    def __init__(self, path: Path, focal_length: Optional[float] = None):
        """Initialize image item."""
        self.path = path
        self.focal_length = focal_length
        self.thumbnail: Optional[bytes] = None
        self._load_thumbnail()
    
    def _load_thumbnail(self):
        """Load thumbnail for preview."""
        try:
            img = Image.open(self.path)
            # Resize to thumbnail (max 150x150)
            img.thumbnail((150, 150), Image.Resampling.LANCZOS)
            
            # Convert to bytes
            buffer = io.BytesIO()
            img.save(buffer, format='PNG')
            self.thumbnail = buffer.getvalue()
        except Exception as e:
            print(f"Error loading thumbnail for {self.path}: {e}")
            self.thumbnail = None


class ImageListUI:
    """UI component for displaying image list with thumbnails."""
    
    def __init__(
        self,
        on_remove: Callable[[Path], None] = None,
        on_focal_edit: Callable[[Path, float], None] = None,
        page: Optional[ft.Page] = None,
    ):
        """Initialize image list UI."""
        self.on_remove = on_remove
        self.on_focal_edit = on_focal_edit
        self.page = page
        self.image_items: List[ImageListItem] = []
        self.list_view = ft.ListView(
            height=300,
            spacing=10,
            padding=10,
        )
    
    def add_image(self, path: Path, focal_length: Optional[float] = None):
        """Add image to list."""
        item = ImageListItem(path, focal_length)
        self.image_items.append(item)
        self._update_display()
    
    def remove_image(self, path: Path):
        """Remove image from list."""
        self.image_items = [item for item in self.image_items if item.path != path]
        self._update_display()
    
    def clear(self):
        """Clear all images."""
        self.image_items.clear()
        self._update_display()
    
    def get_images(self) -> List[Path]:
        """Get list of image paths."""
        return [item.path for item in self.image_items]
    
    def get_focal_length(self, path: Path) -> Optional[float]:
        """Get focal length for image."""
        for item in self.image_items:
            if item.path == path:
                return item.focal_length
        return None
    
    def set_focal_length(self, path: Path, focal_length: float):
        """Set focal length for image."""
        for item in self.image_items:
            if item.path == path:
                item.focal_length = focal_length
                break
        self._update_display()
    
    def _update_display(self):
        """Update list view display."""
        self.list_view.controls.clear()
        
        if not self.image_items:
            self.list_view.controls.append(
                ft.Container(
                    content=ft.Text(
                        "No images selected",
                        size=14,
                        color=ft.Colors.GREY_500,
                        text_align=ft.TextAlign.CENTER,
                    ),
                    padding=20,
                    alignment=ft.Alignment.CENTER,
                )
            )
        else:
            for item in self.image_items:
                self.list_view.controls.append(
                    self._create_image_tile(item)
                )
    
    def _create_image_tile(self, item: ImageListItem) -> ft.Container:
        """Create tile for single image."""
        # Thumbnail
        thumbnail_widget = None
        if item.thumbnail:
            try:
                # Convert bytes to base64 for display
                img_base64 = base64.b64encode(item.thumbnail).decode()
                thumbnail_widget = ft.Image(
                    src_base64=img_base64,
                    width=100,
                    height=100,
                    fit=ft.BoxFit.CONTAIN,
                )
            except Exception as e:
                print(f"Error displaying thumbnail: {e}")
                thumbnail_widget = ft.Icon(
                    ft.icons.Icons.IMAGE,
                    size=50,
                    color=ft.Colors.GREY_500,
                )
        else:
            thumbnail_widget = ft.Icon(
                ft.icons.Icons.IMAGE,
                size=50,
                color=ft.Colors.GREY_500,
            )
        
        # Focal length display/edit
        focal_text = f"Focal: {item.focal_length:.2f}mm" if item.focal_length else "Focal: Not set"
        focal_color = ft.Colors.GREEN_400 if item.focal_length else ft.Colors.ORANGE_400
        
        focal_row = ft.Row(
            controls=[
                ft.Text(
                    focal_text,
                    size=11,
                    color=focal_color,
                    weight=ft.FontWeight.BOLD,
                ),
                ft.IconButton(
                    icon=ft.icons.Icons.EDIT,
                    icon_size=16,
                    tooltip="Edit focal length",
                    on_click=lambda e, p=item.path: self._edit_focal_length(p),
                ),
            ],
            spacing=5,
        )
        
        # File info
        file_name = item.path.name
        if len(file_name) > 30:
            file_name = file_name[:27] + "..."
        
        # Remove button
        remove_btn = ft.IconButton(
            icon=ft.icons.Icons.CLOSE,
            icon_size=18,
            tooltip="Remove image",
            on_click=lambda e, p=item.path: self._remove_image(p),
            style=ft.ButtonStyle(
                color=ft.Colors.RED_400,
            ),
        )
        
        # Main tile
        tile = ft.Container(
            content=ft.Row(
                controls=[
                    # Thumbnail
                    ft.Container(
                        content=thumbnail_widget,
                        width=100,
                        height=100,
                        border=ft.Border.all(1, ft.Colors.GREY_700),
                        border_radius=5,
                        padding=5,
                    ),
                    # Info
                    ft.Column(
                        controls=[
                            ft.Text(
                                file_name,
                                size=12,
                                weight=ft.FontWeight.BOLD,
                                width=200,
                            ),
                            ft.Text(
                                str(item.path.parent),
                                size=10,
                                color=ft.Colors.GREY_500,
                                width=200,
                            ),
                            focal_row,
                        ],
                        spacing=5,
                        expand=True,
                    ),
                    # Remove button
                    remove_btn,
                ],
                spacing=10,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=10,
            border=ft.Border.all(1, ft.Colors.GREY_700),
            border_radius=8,
            bgcolor=ft.Colors.GREY_900,
        )
        
        return tile
    
    def _remove_image(self, path: Path):
        """Handle image removal."""
        if self.on_remove:
            self.on_remove(path)
        else:
            self.remove_image(path)
    
    def _edit_focal_length(self, path: Path):
        """Open dialog to edit focal length."""
        # Find current value
        current_value = self.get_focal_length(path)
        
        # Create dialog
        focal_input = ft.TextField(
            label="Focal Length (mm)",
            value=str(current_value) if current_value else "",
            width=200,
            keyboard_type=ft.KeyboardType.NUMBER,
        )
        
        def save_focal(e):
            try:
                value = float(focal_input.value)
                if value > 0:
                    self.set_focal_length(path, value)
                    if self.on_focal_edit:
                        self.on_focal_edit(path, value)
                    if self.page:
                        self.page.pop_dialog()
            except ValueError:
                pass
        
        def cancel_focal(e):
            if self.page:
                self.page.pop_dialog()
        
        dialog = ft.AlertDialog(
            title=ft.Text("Edit Focal Length"),
            content=ft.Column(
                controls=[
                    ft.Text(f"Image: {path.name}", size=12, color=ft.Colors.GREY_400),
                    focal_input,
                ],
                tight=True,
            ),
            actions=[
                ft.TextButton(
                    content=ft.Text("Cancel"),
                    on_click=cancel_focal,
                ),
                ft.TextButton(
                    content=ft.Text("Save"),
                    on_click=save_focal,
                ),
            ],
        )
        
        # Show dialog using stored page reference
        if self.page:
            self.page.show_dialog(dialog)
        else:
            print("ERROR: Page not available for dialog")

