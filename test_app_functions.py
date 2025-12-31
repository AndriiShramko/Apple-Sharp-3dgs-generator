"""Test script for SHARP 3DGS App functions."""

import sys
from pathlib import Path

# Add ml-sharp to path
ml_sharp_path = Path(__file__).parent / "ml-sharp" / "src"
if str(ml_sharp_path) not in sys.path:
    sys.path.insert(0, str(ml_sharp_path))

try:
    from sharp.cli.predict import predict_image, DEFAULT_MODEL_URL
    from sharp.models import create_predictor, PredictorParams
    from sharp.utils import io
    from sharp.utils.gaussians import save_ply
    from convert_sharp_ply import convert_sharp_ply_to_standard
    import torch
    print("[OK] All imports successful")
    
    # Test device detection
    if torch.cuda.is_available():
        print(f"[OK] CUDA available: {torch.cuda.get_device_name(0)}")
    elif hasattr(torch, "mps") and torch.mps.is_available():
        print("[OK] MPS available")
    else:
        print("[OK] Using CPU")
    
    # Test image loading
    test_image = Path("sapmles-photo/Gemini_Generated_Image_bp486cbp486cbp48.png")
    if test_image.exists():
        image, _, f_px = io.load_rgb(test_image)
        print(f"[OK] Image loaded: {image.shape}, f_px={f_px:.2f}")
    else:
        print("[WARN] Test image not found")
    
    print("\n[OK] All basic functions working!")
    
except Exception as e:
    print(f"[ERROR] Error: {e}")
    import traceback
    traceback.print_exc()

