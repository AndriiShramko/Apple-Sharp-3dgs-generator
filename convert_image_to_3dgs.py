"""
Complete workflow script for converting images to 3DGS using SHARP.
Automatically converts SHARP PLY output to standard format compatible with all 3DGS viewers.
"""

import sys
from pathlib import Path
from convert_sharp_ply import convert_sharp_ply_to_standard


def convert_image_to_3dgs(image_path: str, output_dir: str = "output_3dgs", convert_to_standard: bool = True):
    """
    Convert image to 3DGS using SHARP model.
    
    Args:
        image_path: Path to input image
        output_dir: Directory for output files
        convert_to_standard: If True, also creates standard PLY format
    """
    from sharp.cli import main_cli
    
    image_path = Path(image_path)
    output_path = Path(output_dir)
    
    if not image_path.exists():
        raise FileNotFoundError(f"Image not found: {image_path}")
    
    output_path.mkdir(exist_ok=True, parents=True)
    
    # Generate 3DGS using SHARP
    print(f"Generating 3DGS from image: {image_path}")
    print("This may take a few minutes...")
    
    import sys as sys_module
    original_argv = sys_module.argv.copy()
    
    try:
        sys_module.argv = [
            'sharp', 'predict',
            '-i', str(image_path),
            '-o', str(output_path),
            '-v'
        ]
        main_cli()
    finally:
        sys_module.argv = original_argv
    
    # Find generated PLY file
    ply_file = output_path / f"{image_path.stem}.ply"
    
    if not ply_file.exists():
        raise FileNotFoundError(f"Generated PLY file not found: {ply_file}")
    
    print(f"\nSHARP PLY file generated: {ply_file}")
    
    # Convert to standard format if requested
    if convert_to_standard:
        standard_ply = output_path / f"{image_path.stem}_standard.ply"
        print(f"\nConverting to standard PLY format...")
        convert_sharp_ply_to_standard(ply_file, standard_ply)
        print(f"\nStandard PLY file ready: {standard_ply}")
        return standard_ply
    
    return ply_file


def main():
    if len(sys.argv) < 2:
        print("Usage: python convert_image_to_3dgs.py <image_path> [output_dir]")
        print("Example: python convert_image_to_3dgs.py sapmles-photo/image.png output_3dgs")
        sys.exit(1)
    
    image_path = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else "output_3dgs"
    
    try:
        result = convert_image_to_3dgs(image_path, output_dir, convert_to_standard=True)
        print(f"\n{'='*60}")
        print(f"SUCCESS! 3DGS file ready: {result}")
        print(f"{'='*60}")
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()




