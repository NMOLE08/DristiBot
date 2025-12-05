"""
Utility script to display project structure and verify installation
"""

import os
import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))


def check_dependencies():
    """Check if all required packages are installed"""
    print("=" * 70)
    print("🔍 CHECKING DEPENDENCIES")
    print("=" * 70 + "\n")
    
    required_packages = [
        ('tensorflow', 'TensorFlow'),
        ('cv2', 'OpenCV'),
        ('mtcnn', 'MTCNN'),
        ('numpy', 'NumPy'),
        ('pandas', 'Pandas'),
        ('sklearn', 'Scikit-learn'),
        ('matplotlib', 'Matplotlib'),
        ('seaborn', 'Seaborn'),
    ]
    
    missing = []
    
    for package, name in required_packages:
        try:
            __import__(package)
            print(f"✓ {name}")
        except ImportError:
            print(f"✗ {name} - NOT INSTALLED")
            missing.append(name)
    
    if missing:
        print(f"\n⚠️ Missing packages: {', '.join(missing)}")
        print("Install with: pip install -r requirements.txt")
        return False
    else:
        print("\n✅ All dependencies installed!")
        return True


def check_gpu():
    """Check GPU availability"""
    print("\n" + "=" * 70)
    print("🎮 CHECKING GPU AVAILABILITY")
    print("=" * 70 + "\n")
    
    try:
        import tensorflow as tf
        gpus = tf.config.list_physical_devices('GPU')
        
        if gpus:
            print(f"✓ Found {len(gpus)} GPU(s):")
            for gpu in gpus:
                print(f"  - {gpu.name}")
        else:
            print("⚠️ No GPU found. Training will use CPU (slower).")
            print("For GPU support, install: tensorflow-gpu")
        
        print(f"\nTensorFlow version: {tf.__version__}")
        
    except Exception as e:
        print(f"❌ Error checking GPU: {e}")


def show_project_structure():
    """Display project directory structure"""
    print("\n" + "=" * 70)
    print("📁 PROJECT STRUCTURE")
    print("=" * 70 + "\n")
    
    base_dir = Path(__file__).parent.parent
    
    structure = {
        'src/': [
            'download_data.py',
            'data_loader.py',
            'model.py',
            'train.py',
            'live_inference.py',
        ],
        'data/': ['raw/', 'processed/'],
        'models/': [],
        'logs/': [],
        'outputs/': [],
        'Root': ['config.py', 'requirements.txt', 'README.md']
    }
    
    for directory, files in structure.items():
        if directory == 'Root':
            print("📄 Root Files:")
            path = base_dir
        else:
            print(f"📂 {directory}")
            path = base_dir / directory.rstrip('/')
        
        # Check if directory exists
        if path.exists():
            print("  ✓ Exists")
        else:
            print("  ✗ Missing")
            continue
        
        # Check files
        for file in files:
            file_path = path / file
            if file_path.exists():
                if file_path.is_dir():
                    print(f"    📁 {file}")
                else:
                    size = file_path.stat().st_size
                    print(f"    📄 {file} ({size:,} bytes)")
            else:
                print(f"    ✗ {file} - Missing")
        
        print()


def show_next_steps():
    """Display next steps for the user"""
    print("=" * 70)
    print("🚀 NEXT STEPS")
    print("=" * 70 + "\n")
    
    steps = [
        ("1. Setup Kaggle Credentials", 
         "   Download kaggle.json from https://www.kaggle.com/account\n"
         "   Place it in: C:\\Users\\<User>\\.kaggle\\kaggle.json"),
        
        ("2. Download Dataset",
         "   python src/download_data.py"),
        
        ("3. Preprocess Data",
         "   python src/data_loader.py"),
        
        ("4. Train Model",
         "   python src/train.py"),
        
        ("5. Run Live Inference",
         "   python src/live_inference.py"),
    ]
    
    for title, command in steps:
        print(f"{title}")
        print(f"{command}\n")


def main():
    """Main verification function"""
    print("\n" + "=" * 70)
    print(" CONTEXT-AWARE FRUSTRATION DETECTION SYSTEM")
    print(" Project Verification & Setup")
    print("=" * 70 + "\n")
    
    # Check dependencies
    deps_ok = check_dependencies()
    
    # Check GPU
    check_gpu()
    
    # Show structure
    show_project_structure()
    
    # Show next steps
    show_next_steps()
    
    if deps_ok:
        print("=" * 70)
        print("✅ PROJECT READY!")
        print("=" * 70)
    else:
        print("=" * 70)
        print("⚠️ PLEASE INSTALL MISSING DEPENDENCIES")
        print("=" * 70)


if __name__ == '__main__':
    main()
