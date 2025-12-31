"""
EXIF data manager for SHARP 3DGS Generator.
Copyright 2025 ANDRII SHRAMKO

Handles EXIF data extraction and focal length management.
"""

from pathlib import Path
from typing import Optional, Dict
from PIL import Image
from PIL.ExifTags import TAGS
import json
import numpy as np


class EXIFManager:
    """Manages EXIF data extraction and focal length."""
    
    def __init__(self, metadata_file: Path = None):
        """Initialize EXIF manager."""
        if metadata_file is None:
            metadata_file = Path(__file__).parent / "image_metadata.json"
        self.metadata_file = metadata_file
        self.metadata_cache: Dict[str, Dict] = {}
        self.load_metadata()
    
    def get_focal_length(self, image_path: Path) -> Optional[float]:
        """Get focal length from EXIF or cache."""
        path_str = str(image_path)
        
        # Check cache first
        if path_str in self.metadata_cache:
            return self.metadata_cache[path_str].get("focal_length")
        
        # Try to read from EXIF
        try:
            with Image.open(image_path) as img:
                exif_data = img._getexif()
                if exif_data:
                    focal_length = self._extract_focal_length(exif_data)
                    if focal_length:
                        self.metadata_cache[path_str] = {
                            "focal_length": focal_length,
                            "source": "exif",
                        }
                        return focal_length
        except Exception as e:
            print(f"Error reading EXIF from {image_path}: {e}")
        
        # Check saved metadata
        if path_str in self.metadata_cache:
            return self.metadata_cache[path_str].get("focal_length")
        
        return None
    
    def set_focal_length(self, image_path: Path, focal_length: float):
        """Set focal length (manual override)."""
        path_str = str(image_path)
        if path_str not in self.metadata_cache:
            self.metadata_cache[path_str] = {}
        
        self.metadata_cache[path_str]["focal_length"] = focal_length
        self.metadata_cache[path_str]["source"] = "manual"
        self.save_metadata()
    
    def _extract_focal_length(self, exif_data: Dict) -> Optional[float]:
        """Extract focal length from EXIF data."""
        try:
            # Focal length tag (37386)
            focal_length_tag = 37386
            if focal_length_tag in exif_data:
                focal_length = exif_data[focal_length_tag]
                # EXIF stores as (numerator, denominator)
                if isinstance(focal_length, tuple):
                    return focal_length[0] / focal_length[1]
                return float(focal_length)
            
            # Try alternative tag
            for tag_id, value in exif_data.items():
                tag = TAGS.get(tag_id, tag_id)
                if tag == "FocalLength":
                    if isinstance(value, tuple):
                        return value[0] / value[1]
                    return float(value)
                elif tag == "FocalLengthIn35mmFilm":
                    # Convert to actual focal length if we have sensor info
                    return float(value)
        except Exception as e:
            print(f"Error extracting focal length: {e}")
        
        return None
    
    def get_focal_length_px(self, image_path: Path, sensor_width_mm: float = 36.0) -> Optional[float]:
        """Get focal length in pixels using the same formula as io.load_rgb()."""
        focal_length_mm = self.get_focal_length(image_path)
        if not focal_length_mm:
            return None
        
        try:
            with Image.open(image_path) as img:
                width_px = float(img.width)
                height_px = float(img.height)
                # Use the same formula as io.load_rgb() convert_focallength()
                focal_length_px = focal_length_mm * np.sqrt(width_px**2.0 + height_px**2.0) / np.sqrt(36**2 + 24**2)
                return focal_length_px
        except Exception as e:
            print(f"Error calculating focal length in pixels: {e}")
            return None
    
    def load_metadata(self):
        """Load saved metadata from file."""
        if not self.metadata_file.exists():
            return
        
        try:
            with open(self.metadata_file, "r", encoding="utf-8") as f:
                self.metadata_cache = json.load(f)
        except Exception as e:
            print(f"Error loading metadata: {e}")
            self.metadata_cache = {}
    
    def save_metadata(self):
        """Save metadata to file."""
        try:
            self.metadata_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.metadata_file, "w", encoding="utf-8") as f:
                json.dump(self.metadata_cache, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving metadata: {e}")
    
    def get_all_metadata(self, image_path: Path) -> Dict:
        """Get all available metadata for image."""
        path_str = str(image_path)
        result = {
            "focal_length": self.get_focal_length(image_path),
            "focal_length_px": self.get_focal_length_px(image_path),
        }
        
        # Add cached data
        if path_str in self.metadata_cache:
            result.update(self.metadata_cache[path_str])
        
        return result

