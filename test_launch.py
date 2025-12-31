"""Test app launch and catch errors."""

import sys
import traceback
from pathlib import Path

try:
    print("Testing app launch...")
    print("=" * 60)
    
    # Test imports first
    print("\n[1] Testing imports...")
    import flet as ft
    print("  OK: flet imported")
    
    # Add ml-sharp to path
    ml_sharp_path = Path(__file__).parent / "ml-sharp" / "src"
    if str(ml_sharp_path) not in sys.path:
        sys.path.insert(0, str(ml_sharp_path))
    print(f"  OK: ml-sharp path added: {ml_sharp_path}")
    
    from sharp.cli.predict import predict_image, DEFAULT_MODEL_URL
    print("  OK: sharp.cli.predict imported")
    
    from sharp.models import create_predictor, PredictorParams
    print("  OK: sharp.models imported")
    
    from sharp.utils import io
    print("  OK: sharp.utils imported")
    
    from sharp.utils.gaussians import save_ply, unproject_gaussians
    print("  OK: sharp.utils.gaussians imported")
    
    from convert_sharp_ply import convert_sharp_ply_to_standard
    print("  OK: convert_sharp_ply imported")
    
    import torch
    import torch.nn.functional as F
    print("  OK: torch imported")
    
    print("\n[2] Testing app class import...")
    # Try to import the app class
    exec(open('sharp_3dgs_app.py').read())
    print("  OK: App class loaded")
    
    print("\n[3] Testing app initialization (without GUI)...")
    # Create a mock page
    class MockPage:
        def __init__(self):
            self.title = ""
            self.window = type('obj', (object,), {'width': 1200, 'height': 800, 'resizable': True})()
            self.theme_mode = ft.ThemeMode.DARK
            self.padding = 20
            self.controls = []
            self.overlay = []
            self.dialog = None
        
        def add(self, *args):
            self.controls.extend(args)
        
        def update(self):
            pass
    
    mock_page = MockPage()
    app = Sharp3DGSApp(mock_page)
    print("  OK: App initialized")
    
    print("\n" + "=" * 60)
    print("SUCCESS: App can be loaded and initialized!")
    print("=" * 60)
    
except Exception as e:
    print(f"\nERROR: {e}")
    print("\nTraceback:")
    traceback.print_exc()
    sys.exit(1)




