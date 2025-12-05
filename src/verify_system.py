"""
Quick verification script to test all components before dataset download
Tests without Unicode characters for Windows console compatibility
"""

import sys
import os
from pathlib import Path

# Add parent directory
sys.path.append(str(Path(__file__).parent.parent))

def test_imports():
    """Test all required imports"""
    print("\n" + "="*60)
    print("TESTING IMPORTS")
    print("="*60)
    
    tests = [
        ("TensorFlow", "import tensorflow as tf"),
        ("Keras", "from tensorflow import keras"),
        ("OpenCV", "import cv2"),
        ("MTCNN", "from mtcnn import MTCNN"),
        ("NumPy", "import numpy as np"),
        ("Pandas", "import pandas as pd"),
        ("Scikit-learn", "from sklearn.utils.class_weight import compute_class_weight"),
        ("Matplotlib", "import matplotlib.pyplot as plt"),
        ("Seaborn", "import seaborn as sns"),
    ]
    
    passed = 0
    failed = []
    
    for name, import_stmt in tests:
        try:
            exec(import_stmt)
            print(f"[OK] {name}")
            passed += 1
        except Exception as e:
            print(f"[FAIL] {name}: {e}")
            failed.append(name)
    
    print(f"\nResults: {passed}/{len(tests)} passed")
    return len(failed) == 0


def test_model_creation():
    """Test model architecture creation"""
    print("\n" + "="*60)
    print("TESTING MODEL ARCHITECTURE")
    print("="*60)
    
    try:
        import config
        from tensorflow import keras
        from tensorflow.keras import layers
        from tensorflow.keras.applications import MobileNetV2
        
        print(f"[OK] Imports successful")
        
        # Create a minimal model to test
        print("[INFO] Creating MobileNetV2 backbone...")
        base_model = MobileNetV2(
            input_shape=(224, 224, 3),
            include_top=False,
            weights='imagenet',
            pooling='avg'
        )
        print(f"[OK] Backbone created: {base_model.output_shape}")
        
        # Create simple TimeDistributed + LSTM model
        print("[INFO] Creating full spatiotemporal model...")
        inputs = layers.Input(shape=(15, 224, 224, 3))
        x = layers.TimeDistributed(base_model)(inputs)
        x = layers.LSTM(64, return_sequences=False)(x)
        x = layers.Dense(128, activation='relu')(x)
        x = layers.Dense(4, activation='softmax')(x)
        
        model = keras.Model(inputs=inputs, outputs=x)
        print(f"[OK] Model created successfully")
        print(f"[INFO] Total parameters: {model.count_params():,}")
        print(f"[INFO] Input shape: {model.input_shape}")
        print(f"[INFO] Output shape: {model.output_shape}")
        
        return True
        
    except Exception as e:
        print(f"[FAIL] Model creation failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_preprocessing_components():
    """Test preprocessing components"""
    print("\n" + "="*60)
    print("TESTING PREPROCESSING COMPONENTS")
    print("="*60)
    
    try:
        import cv2
        import numpy as np
        from mtcnn import MTCNN
        
        print("[OK] Imports successful")
        
        # Test face detector initialization
        print("[INFO] Initializing MTCNN...")
        detector = MTCNN()
        print("[OK] MTCNN initialized")
        
        # Test with dummy image
        print("[INFO] Testing face detection on dummy image...")
        dummy_image = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
        result = detector.detect_faces(dummy_image)
        print(f"[OK] Face detection test completed (found {len(result)} faces in random image)")
        
        # Test OpenCV operations
        print("[INFO] Testing OpenCV operations...")
        resized = cv2.resize(dummy_image, (224, 224))
        normalized = resized.astype(np.float32) / 255.0
        print(f"[OK] OpenCV operations successful: {normalized.shape}, range [{normalized.min():.2f}, {normalized.max():.2f}]")
        
        return True
        
    except Exception as e:
        print(f"[FAIL] Preprocessing test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_configuration():
    """Test configuration file"""
    print("\n" + "="*60)
    print("TESTING CONFIGURATION")
    print("="*60)
    
    try:
        import config
        
        print(f"[OK] Config imported")
        print(f"[INFO] Sequence length: {config.SEQUENCE_LENGTH}")
        print(f"[INFO] Frame size: {config.FRAME_WIDTH}x{config.FRAME_HEIGHT}")
        print(f"[INFO] Batch size: {config.BATCH_SIZE}")
        print(f"[INFO] Learning rate: {config.LEARNING_RATE}")
        print(f"[INFO] LSTM units: {config.LSTM_UNITS}")
        print(f"[INFO] Epochs: {config.EPOCHS}")
        print(f"[INFO] Number of classes: {config.NUM_CLASSES}")
        
        # Check directories
        print(f"[INFO] Data directory: {config.DATA_DIR}")
        print(f"[INFO] Models directory: {config.MODELS_DIR}")
        
        return True
        
    except Exception as e:
        print(f"[FAIL] Configuration test failed: {e}")
        return False


def create_dummy_data():
    """Create dummy data for pipeline testing"""
    print("\n" + "="*60)
    print("CREATING DUMMY TEST DATA")
    print("="*60)
    
    try:
        import numpy as np
        import config
        
        # Create dummy sequences
        print("[INFO] Creating dummy sequences...")
        X_dummy = np.random.rand(10, config.SEQUENCE_LENGTH, 
                                 config.FRAME_HEIGHT, config.FRAME_WIDTH, 3).astype(np.float32)
        y_dummy = np.random.randint(0, config.NUM_CLASSES, 10)
        
        print(f"[OK] Created dummy data: X={X_dummy.shape}, y={y_dummy.shape}")
        
        # Save dummy data
        dummy_path = os.path.join(config.PROCESSED_DATA_DIR, 'dummy_test.npz')
        np.savez_compressed(dummy_path, X=X_dummy, y=y_dummy)
        print(f"[OK] Saved dummy data to: {dummy_path}")
        
        # Test loading
        data = np.load(dummy_path)
        print(f"[OK] Successfully loaded dummy data: X={data['X'].shape}, y={data['y'].shape}")
        
        return True
        
    except Exception as e:
        print(f"[FAIL] Dummy data creation failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all verification tests"""
    print("\n" + "="*80)
    print(" PRE-DATASET SYSTEM VERIFICATION")
    print(" Testing all components before dataset processing")
    print("="*80)
    
    results = {}
    
    # Run tests
    results['imports'] = test_imports()
    results['model'] = test_model_creation()
    results['preprocessing'] = test_preprocessing_components()
    results['config'] = test_configuration()
    results['dummy_data'] = create_dummy_data()
    
    # Summary
    print("\n" + "="*80)
    print(" VERIFICATION SUMMARY")
    print("="*80)
    
    for test_name, passed in results.items():
        status = "[PASS]" if passed else "[FAIL]"
        print(f"{status} {test_name.replace('_', ' ').title()}")
    
    all_passed = all(results.values())
    
    if all_passed:
        print("\n" + "="*80)
        print(" ALL TESTS PASSED!")
        print(" System is ready for dataset processing")
        print("="*80)
    else:
        print("\n" + "="*80)
        print(" SOME TESTS FAILED")
        print(" Please fix the issues before proceeding")
        print("="*80)
    
    return all_passed


if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
