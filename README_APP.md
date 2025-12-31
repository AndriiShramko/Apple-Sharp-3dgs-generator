# SHARP 3DGS Generator - GUI Application

Modern desktop application for converting images to 3D Gaussian Splatting using Apple's SHARP model.

**Copyright 2025 ANDRII SHRAMKO**

## Features

- 🖼️ **Image Upload**: Drag & drop or browse to select images
- 🎨 **Quality Control**: Full control over 3DGS generation parameters
- 📦 **Batch Processing**: Process multiple images at once
- 📊 **Progress Tracking**: Real-time progress bar and status updates
- 📜 **History**: Track recent conversions
- 🎯 **Auto Conversion**: Automatically converts to standard PLY format compatible with all viewers
- ⚙️ **Settings**: Comprehensive quality settings panel

## Installation

All dependencies are already installed. Just run:

```bash
python sharp_3dgs_app.py
```

## Usage

1. **Select Images**: Click "Browse Images" or drag & drop images onto the upload area
2. **Configure Settings** (optional): Click the settings icon to adjust quality parameters
3. **Generate**: Click "Generate 3DGS" to start processing
4. **View Results**: Click on history items to open output folder

## Quality Settings

Access via the settings icon (⚙️) in the top right:

- **Device**: Auto/CUDA/CPU selection
- **Initializer Stride**: Controls initial Gaussian density (1-4)
- **Number of Layers**: Multi-layer Gaussian prediction (1-4)
- **Scale Factor**: Multiplier for Gaussian scale (0.5-2.0)
- **Max/Min Scale**: Scale limits for Gaussians
- **Auto Convert**: Automatically convert to standard PLY format

## Output

Files are saved to `output_3dgs/` directory:
- `image_name.ply` - Original SHARP format
- `image_name_standard.ply` - Standard format (recommended, compatible with all viewers)

## Requirements

- Python 3.13
- PyTorch 2.8.0
- Flet 0.80.0
- All SHARP dependencies (already installed)

## Troubleshooting

- **Slow processing**: Use CUDA device if available (Settings → Device)
- **Memory errors**: Reduce batch size or use CPU
- **Import errors**: Ensure ml-sharp directory exists

## License

Copyright 2025 ANDRII SHRAMKO




