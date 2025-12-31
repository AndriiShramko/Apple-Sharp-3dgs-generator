# Apple SHARP 3DGS Generator

**Professional Desktop Application for Converting Images to 3D Gaussian Splatting (3DGS) using Apple's SHARP Model**

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.5.1%2Bcu121-orange.svg)](https://pytorch.org/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

## 🎯 Overview

This is a complete, production-ready desktop application for generating high-quality 3D Gaussian Splatting models from single images using Apple's state-of-the-art [SHARP model](https://github.com/apple/ml-sharp). The application features a modern GUI built with Flet, comprehensive quality settings, batch processing, and automatic optimization for your hardware configuration.

### Key Features

- 🖼️ **Single Image to 3DGS**: Convert any image to a 3D Gaussian Splatting model in seconds
- 🎨 **Modern GUI**: Beautiful, intuitive interface built with Flet framework
- ⚡ **GPU Acceleration**: Automatic CUDA/MPS/CPU detection and optimization
- 🎛️ **Quality Control**: Comprehensive settings for maximum detail and quality
- 📦 **Batch Processing**: Process multiple images in one go
- 🔍 **EXIF Support**: Automatic focal length extraction with manual override
- 🖼️ **Image Previews**: Mini-previews of images in processing queue
- 💾 **Auto-Conversion**: Automatic conversion to standard PLY format compatible with all viewers
- 🚀 **Hardware Optimization**: Automatic system detection and quality optimization

## 📋 Requirements

- **Python**: 3.11 or higher
- **GPU**: NVIDIA GPU with CUDA support (recommended) or Apple Silicon (MPS)
- **RAM**: 8GB+ (256GB recommended for maximum quality)
- **VRAM**: 6GB+ for GPU acceleration (24GB RTX 4090 recommended)

## 🚀 Quick Start

### Installation

1. **Clone the repository:**
```bash
git clone https://github.com/AndriiShramko/Apple-Sharp-3dgs-generator.git
cd Apple-Sharp-3dgs-generator
```

2. **Install dependencies:**
```bash
cd v02
pip install -r requirements.txt
```

3. **Run the application:**
```bash
python app.py
```

Or use the provided scripts:
- **Windows**: `run_app.bat`
- **Linux/Mac**: `run_app.sh`

### First Run

1. Launch the application
2. Click "Select Images" to choose your input images
3. Optionally adjust focal length for each image (if EXIF data is missing)
4. Click "Generate 3DGS" to start processing
5. Find your results in `output_3dgs/` directory

## 🎛️ Features in Detail

### Quality Settings

The application includes comprehensive quality settings accessible via the settings button (⚙️):

- **Processing Resolution**: Fixed at 1536px (model architecture requirement)
- **Low Pass Filter Eps**: 0.001 (maximum detail, optimized)
- **Initializer Parameters**: Fine-tune Gaussian initialization
- **Decoder Parameters**: Control Gaussian decoding behavior
- **Alignment Parameters**: Adjust depth alignment settings

### Hardware Optimization

The application automatically detects your system configuration and optimizes settings:

- **GPU Detection**: Automatically detects CUDA/MPS availability
- **VRAM Optimization**: Adjusts settings based on available GPU memory
- **CPU Optimization**: Optimizes for multi-core CPUs with large RAM
- **Quality Presets**: Maximum quality settings for your hardware

Run the optimization script manually:
```bash
python optimize_for_system.py
```

### Image Processing

- **EXIF Data Extraction**: Automatic focal length extraction from image metadata
- **Manual Focal Length**: Override EXIF data with custom values
- **Batch Processing**: Process multiple images sequentially
- **Progress Tracking**: Real-time progress updates for each image
- **Error Handling**: Comprehensive error messages and recovery

### Output Format

The application generates two PLY files:

1. **Original SHARP format** (`*.ply`): Native SHARP output
2. **Standard format** (`*_standard.ply`): Compatible with all 3DGS viewers

The standard format is recommended for maximum compatibility.

## 📁 Project Structure

```
Apple-Sharp-3dgs-generator/
├── v02/                      # Main application directory
│   ├── app.py               # Main application (GUI + logic)
│   ├── settings.py          # Settings management
│   ├── settings_ui.py        # Settings dialog UI
│   ├── image_list.py        # Image list with previews
│   ├── exif_manager.py      # EXIF data management
│   ├── optimize_for_system.py # Hardware optimization
│   └── requirements.txt     # Python dependencies
├── ml-sharp/                # Apple SHARP model (submodule)
├── output_3dgs/            # Generated 3DGS files
└── README.md                # This file
```

## 🔧 Advanced Usage

### Command Line Interface

For batch processing without GUI:

```bash
python convert_image_to_3dgs.py path/to/image.png
```

### Custom Settings

Edit `v02/settings.json` to customize default settings:

```json
{
  "device": "cuda",
  "processing_resolution": 1536,
  "low_pass_filter_eps": 0.001,
  ...
}
```

### Training on High Resolution

See `v02/TRAINING_HIGH_RESOLUTION.md` for instructions on training SHARP model on resolutions up to 20K.

## 🐛 Troubleshooting

### GPU Not Detected

If GPU is not detected:
1. Install PyTorch with CUDA support:
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121
```

2. Verify CUDA availability:
```bash
python -c "import torch; print(torch.cuda.is_available())"
```

### Out of Memory

If you encounter out-of-memory errors:
1. Reduce batch size (process fewer images at once)
2. Close other GPU-intensive applications
3. Use CPU mode (slower but uses less memory)

### Settings Dialog Not Opening

If settings dialog doesn't open:
1. Check terminal for error messages
2. Ensure Flet is properly installed: `pip install flet`
3. Try restarting the application

## 📊 Performance

### Benchmarks (RTX 4090, 24GB VRAM)

- **Image Size**: 2400x1760
- **Processing Time**: ~2-3 seconds per image
- **Output Size**: ~63 MB per 3DGS model
- **Gaussian Elements**: ~1,179,648 per model

### System Requirements

| Component | Minimum | Recommended | Optimal |
|-----------|---------|-------------|---------|
| GPU | 6GB VRAM | 12GB VRAM | 24GB VRAM |
| RAM | 8GB | 16GB | 256GB |
| CPU | 4 cores | 8 cores | 36 cores |
| Storage | 1GB | 10GB | 50GB+ |

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

The SHARP model is licensed separately - see `ml-sharp/LICENSE_MODEL` for details.

## 🙏 Acknowledgments

- **Apple ML Research** for the [SHARP model](https://github.com/apple/ml-sharp)
- **Flet** for the excellent GUI framework
- **PyTorch** for deep learning infrastructure
- **gsplat** for 3DGS rendering

## 📧 Contact

**Author**: Andrii Shramko  
**GitHub**: [@AndriiShramko](https://github.com/AndriiShramko)

## 🔗 Related Projects

- [Apple ML-SHARP](https://github.com/apple/ml-sharp) - Original SHARP model
- [3D Gaussian Splatting](https://github.com/graphdeco-inria/gaussian-splatting) - Original 3DGS paper
- [Flet](https://flet.dev/) - Python GUI framework

## 📚 Documentation

- [Quick Start Guide](v02/QUICK_START.md)
- [Installation Instructions](v02/INSTALL.md)
- [Training High Resolution](v02/TRAINING_HIGH_RESOLUTION.md)
- [Settings Reference](v02/README.md)

---

**Made with ❤️ by Andrii Shramko**
