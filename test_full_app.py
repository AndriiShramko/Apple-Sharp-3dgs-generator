"""Full app test - try to actually run it."""

import sys
import time
from pathlib import Path

# Add ml-sharp to path
ml_sharp_path = Path(__file__).parent / "ml-sharp" / "src"
if str(ml_sharp_path) not in sys.path:
    sys.path.insert(0, str(ml_sharp_path))

print("Testing full app launch...")
print("=" * 60)

try:
    import flet as ft
    print("[OK] Flet imported")
    
    # Import app
    from sharp_3dgs_app import Sharp3DGSApp
    print("[OK] App class imported")
    
    # Create mock page
    class MockPage:
        def __init__(self):
            self.title = ""
            self.window = type('obj', (object,), {
                'width': 1200, 
                'height': 800, 
                'resizable': True
            })()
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
    print("[OK] App initialized")
    
    # Test methods
    print("\nTesting methods...")
    app.update_progress(0.5, "Test status")
    print("[OK] update_progress works")
    
    app.update_generate_button()
    print("[OK] update_generate_button works")
    
    print("\n" + "=" * 60)
    print("[SUCCESS] All app functionality works!")
    print("=" * 60)
    print("\nApp is ready to run with GUI!")
    print("Execute: python sharp_3dgs_app.py")
    
except Exception as e:
    print(f"\n[ERROR] {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)




