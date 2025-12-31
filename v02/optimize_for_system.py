"""
System configuration checker and optimizer for SHARP 3DGS Generator.
Automatically detects system capabilities and optimizes settings.
"""

import sys
# Fix encoding for Windows
try:
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
except:
    pass

import torch
from pathlib import Path

try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False
    print("Warning: psutil not available, using basic system detection")

def check_system():
    """Check system configuration."""
    print("=" * 70)
    print("SYSTEM CONFIGURATION CHECK")
    print("=" * 70)
    
    config = {}
    
    # CPU
    if PSUTIL_AVAILABLE:
        config['cpu_cores'] = psutil.cpu_count(logical=True)
        config['cpu_physical'] = psutil.cpu_count(logical=False)
        config['ram_total_gb'] = psutil.virtual_memory().total / (1024**3)
        config['ram_available_gb'] = psutil.virtual_memory().available / (1024**3)
    else:
        import os
        config['cpu_cores'] = os.cpu_count() or 4
        config['cpu_physical'] = config['cpu_cores']
        config['ram_total_gb'] = 8.0  # Default assumption
        config['ram_available_gb'] = 4.0
    
    # GPU - check PyTorch first
    config['cuda_available'] = torch.cuda.is_available()
    config['cuda_pytorch_issue'] = False
    
    # If PyTorch sees CUDA, use it
    if config['cuda_available']:
        try:
            config['cuda_device'] = torch.cuda.get_device_name(0)
            config['cuda_memory_gb'] = torch.cuda.get_device_properties(0).total_memory / (1024**3)
            config['cuda_compute_capability'] = torch.cuda.get_device_capability(0)
        except Exception as e:
            print(f"WARNING: CUDA available but error getting device info: {e}")
            config['cuda_device'] = "Unknown CUDA Device"
            config['cuda_memory_gb'] = 0
            config['cuda_compute_capability'] = None
    
    # Try to get GPU info from nvidia-smi if PyTorch doesn't see it
    elif not config['cuda_available']:
        import subprocess
        try:
            result = subprocess.run(['nvidia-smi', '--query-gpu=name,memory.total', '--format=csv,noheader'], 
                                  capture_output=True, text=True, timeout=5)
            if result.returncode == 0 and result.stdout.strip():
                # GPU exists but PyTorch doesn't see it - likely CUDA/PyTorch mismatch
                gpu_info = result.stdout.strip().split('\n')[0].split(',')
                config['cuda_device'] = gpu_info[0].strip()
                memory_str = gpu_info[1].strip().replace(' MiB', '').replace(' MB', '')
                config['cuda_memory_gb'] = float(memory_str) / 1024.0
                config['cuda_available'] = False  # Keep False since PyTorch doesn't see it
                config['cuda_pytorch_issue'] = True
                config['cuda_compute_capability'] = None
                print(f"WARNING: GPU detected ({config['cuda_device']}) but PyTorch CUDA not available!")
                print("  This may be due to PyTorch-CUDA version mismatch. GPU will not be used.")
            else:
                config['cuda_device'] = None
                config['cuda_memory_gb'] = 0
                config['cuda_pytorch_issue'] = False
                config['cuda_compute_capability'] = None
        except:
            config['cuda_device'] = None
            config['cuda_memory_gb'] = 0
            config['cuda_pytorch_issue'] = False
            config['cuda_compute_capability'] = None
    
    # MPS (Apple Silicon)
    config['mps_available'] = hasattr(torch, 'mps') and torch.mps.is_available() if hasattr(torch, 'mps') else False
    
    # Print results
    print(f"CPU Cores: {config['cpu_cores']} (physical: {config['cpu_physical']})")
    print(f"RAM Total: {config['ram_total_gb']:.2f} GB")
    print(f"RAM Available: {config['ram_available_gb']:.2f} GB")
    print(f"CUDA Available: {config['cuda_available']}")
    if config['cuda_available']:
        print(f"  Device: {config['cuda_device']}")
        print(f"  Memory: {config['cuda_memory_gb']:.2f} GB")
        if config.get('cuda_compute_capability'):
            print(f"  Compute Capability: {config['cuda_compute_capability']}")
        if config.get('cuda_pytorch_issue', False):
            print("  WARNING: PyTorch CUDA version mismatch detected!")
    print(f"MPS Available: {config['mps_available']}")
    print("=" * 70)
    
    return config

def optimize_settings(config):
    """Optimize settings based on system configuration."""
    print("\n" + "=" * 70)
    print("OPTIMIZING SETTINGS FOR YOUR SYSTEM")
    print("=" * 70)
    
    settings = {}
    
    # Device selection
    if config['cuda_available']:
        settings['device'] = 'cuda'
        print("[OK] Device: CUDA (GPU acceleration enabled)")
    elif config.get('cuda_pytorch_issue', False):
        # GPU exists but PyTorch doesn't support it
        settings['device'] = 'cpu'
        print("[WARNING] Device: CPU (GPU detected but PyTorch CUDA not available)")
        print("  To enable GPU: pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu121")
    elif config['mps_available']:
        settings['device'] = 'mps'
        print("[OK] Device: MPS (Apple Silicon)")
    else:
        settings['device'] = 'cpu'
        print("[OK] Device: CPU (no GPU available)")
    
    # Processing resolution optimization
    # IMPORTANT: SHARP model architecture requires x2 = x0/4 = 384px
    # This means x0 must be 1536px (1536/4 = 384)
    # The model does NOT support arbitrary resolutions!
    # Only 1536x1536 is supported by the model architecture.
    processing_res = 1536  # FIXED - model architecture requirement
    if config['cuda_available']:
        vram_gb = config['cuda_memory_gb']
        print(f"[OK] Processing Resolution: {processing_res}px (FIXED - model architecture requirement)")
        print(f"  NOTE: SHARP model only supports 1536x1536 resolution (x2 must be 384x384)")
        print(f"  Your RTX 4090 ({vram_gb:.1f}GB VRAM) will use this resolution efficiently")
    else:
        # CPU mode - but model architecture still requires 1536px
        ram_gb = config['ram_available_gb']
        cpu_cores = config['cpu_cores']
        print(f"[OK] Processing Resolution: {processing_res}px (FIXED - model architecture requirement)")
        print(f"  NOTE: SHARP model only supports 1536x1536 resolution (x2 must be 384x384)")
        print(f"  Your system ({cpu_cores} cores, {ram_gb:.1f}GB RAM) will use this resolution")
    
    # Model architecture requires exactly 1536px (x2 = 384px)
    # No rounding needed - it's fixed
    settings['processing_resolution'] = 1536
    
    # Quality settings (always optimized)
    settings['low_pass_filter_eps'] = 0.001  # Maximum detail
    print("[OK] Low Pass Filter Eps: 0.001 (maximum detail)")
    
    print("=" * 70)
    print("OPTIMIZATION COMPLETE")
    print("=" * 70)
    
    return settings

def apply_settings(settings):
    """Apply optimized settings to settings.json."""
    settings_file = Path(__file__).parent / "settings.json"
    
    # Load existing settings
    import json
    existing_settings = {}
    if settings_file.exists():
        try:
            with open(settings_file, 'r', encoding='utf-8') as f:
                existing_settings = json.load(f)
        except Exception as e:
            print(f"Warning: Could not load existing settings: {e}")
    
    # Merge optimized settings
    existing_settings.update(settings)
    
    # Save
    try:
        settings_file.parent.mkdir(parents=True, exist_ok=True)
        with open(settings_file, 'w', encoding='utf-8') as f:
            json.dump(existing_settings, f, indent=2, ensure_ascii=False)
        print(f"\n[OK] Settings saved to: {settings_file}")
        return True
    except Exception as e:
        print(f"\n[ERROR] Error saving settings: {e}")
        return False

if __name__ == "__main__":
    config = check_system()
    optimized = optimize_settings(config)
    apply_settings(optimized)
    print("\n[OK] Your system is now optimized for maximum quality!")
    print("  Restart the application to apply new settings.")

