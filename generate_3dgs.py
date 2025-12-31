"""
Automated 3DGS generation script with automatic standard format conversion.
This script generates 3DGS from images using SHARP and automatically converts
to standard PLY format compatible with all viewers.
"""

import sys
import subprocess
from pathlib import Path


def generate_3dgs(image_path: str, output_dir: str = "output_3dgs"):
    """
    Generate 3DGS from image and automatically convert to standard format.
    
    Args:
        image_path: Path to input image
        output_dir: Output directory for 3DGS files
    """
    image_path = Path(image_path)
    output_dir = Path(output_dir)
    
    if not image_path.exists():
        raise FileNotFoundError(f"Image not found: {image_path}")
    
    output_dir.mkdir(exist_ok=True, parents=True)
    
    print("=" * 70)
    print("SHARP 3DGS Generator - Automated Workflow")
    print("=" * 70)
    print(f"Input image: {image_path}")
    print(f"Output directory: {output_dir}")
    print()
    
    # Step 1: Generate 3DGS using SHARP
    print("Step 1: Generating 3DGS using SHARP model...")
    print("(This may take 1-2 minutes depending on image size)")
    print()
    
    sharp_ply = output_dir / f"{image_path.stem}.ply"
    
    # Run SHARP prediction
    from sharp.cli import main_cli
    import sys as sys_module
    
    original_argv = sys_module.argv.copy()
    try:
        sys_module.argv = [
            'sharp', 'predict',
            '-i', str(image_path),
            '-o', str(output_dir),
            '-v'
        ]
        main_cli()
    finally:
        sys_module.argv = original_argv
    
    if not sharp_ply.exists():
        raise FileNotFoundError(f"SHARP PLY file not generated: {sharp_ply}")
    
    print()
    print(f"✓ SHARP PLY generated: {sharp_ply}")
    print(f"  Size: {sharp_ply.stat().st_size / (1024*1024):.2f} MB")
    
    # Step 2: Convert to standard format
    print()
    print("Step 2: Converting to standard PLY format...")
    
    standard_ply = output_dir / f"{image_path.stem}_standard.ply"
    
    # Import and run converter
    from convert_sharp_ply import convert_sharp_ply_to_standard
    convert_sharp_ply_to_standard(sharp_ply, standard_ply)
    
    print()
    print("=" * 70)
    print("SUCCESS! 3DGS Generation Complete")
    print("=" * 70)
    print(f"Standard PLY file (compatible with all viewers):")
    print(f"  {standard_ply}")
    print()
    print(f"File details:")
    print(f"  - Size: {standard_ply.stat().st_size / (1024*1024):.2f} MB")
    print(f"  - Format: Standard 3DGS PLY")
    print(f"  - Compatible with: All 3DGS viewers and renderers")
    print()
    print("You can now use this file in any 3DGS viewer!")
    print("=" * 70)
    
    return standard_ply


def main():
    if len(sys.argv) < 2:
        print("Usage: python generate_3dgs.py <image_path> [output_dir]")
        print()
        print("Examples:")
        print("  python generate_3dgs.py sapmles-photo/image.png")
        print("  python generate_3dgs.py sapmles-photo/image.png output_3dgs")
        print()
        sys.exit(1)
    
    image_path = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else "output_3dgs"
    
    try:
        generate_3dgs(image_path, output_dir)
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()




