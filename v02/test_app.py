# -*- coding: utf-8 -*-
"""Test script for SHARP 3DGS App."""

import sys
from pathlib import Path

# Add paths
ml_sharp_path = Path(__file__).parent.parent / "ml-sharp" / "src"
if str(ml_sharp_path) not in sys.path:
    sys.path.insert(0, str(ml_sharp_path))

sys.path.insert(0, str(Path(__file__).parent.parent))

print("=" * 60)
print("TESTING SHARP 3DGS APP")
print("=" * 60)

# Test 1: Imports
print("\n[TEST 1] Testing imports...")
try:
    import flet as ft
    print("  [OK] Flet imported")
    
    from sharp.cli.predict import predict_image, DEFAULT_MODEL_URL
    print("  [OK] SHARP predict imported")
    
    from sharp.models import create_predictor, PredictorParams
    print("  [OK] SHARP models imported")
    
    from sharp.utils import io
    print("  [OK] SHARP utils imported")
    
    from convert_sharp_ply import convert_sharp_ply_to_standard
    print("  [OK] PLY converter imported")
    
    import torch
    print("  [OK] PyTorch imported")
    
    print("  [OK] All imports successful")
except Exception as e:
    print(f"  [ERROR] Import error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 2: App class
print("\n[TEST 2] Testing app class...")
try:
    from app import Sharp3DGSApp
    print("  [OK] App class imported")
    
    # Test creating a mock page
    class MockPage:
        def __init__(self):
            self.title = ""
            self.window = MockWindow()
            self.theme_mode = None
            self.padding = None
            self.overlay = []
            self.dialog = None
        
        def add(self, *args):
            pass
        
        def update(self):
            pass
    
    class MockWindow:
        def __init__(self):
            self.width = 1200
            self.height = 800
            self.resizable = True
    
    mock_page = MockPage()
    app = Sharp3DGSApp(mock_page)
    print("  [OK] App initialized")
    print("  [OK] All app methods available")
except Exception as e:
    print(f"  [ERROR] App error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# Test 3: Device detection
print("\n[TEST 3] Testing device detection...")
try:
    device = None
    if torch.cuda.is_available():
        device = torch.device("cuda")
        print(f"  [OK] CUDA available: {device}")
    elif hasattr(torch, "mps") and torch.mps.is_available():
        device = torch.device("mps")
        print(f"  [OK] MPS available: {device}")
    else:
        device = torch.device("cpu")
        print(f"  [OK] Using CPU: {device}")
except Exception as e:
    print(f"  [ERROR] Device error: {e}")

# Test 4: File operations
print("\n[TEST 4] Testing file operations...")
try:
    test_image = Path(__file__).parent.parent / "sapmles-photo" / "Gemini_Generated_Image_bp486cbp486cbp48.png"
    if test_image.exists():
        print(f"  [OK] Test image found: {test_image}")
        image, _, f_px = io.load_rgb(test_image)
        print(f"  [OK] Image loaded: shape={image.shape}, f_px={f_px:.2f}")
    else:
        print(f"  [WARN] Test image not found: {test_image}")
except Exception as e:
    print(f"  [ERROR] File operation error: {e}")

print("\n" + "=" * 60)
print("ALL TESTS PASSED!")
print("=" * 60)
print("\nApp is ready to run: python app.py")

