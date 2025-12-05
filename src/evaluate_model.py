"""
Evaluate the trained model and generate F1-score report
"""

import os
import sys
from pathlib import Path
import numpy as np
from tensorflow import keras
from sklearn.metrics import f1_score, classification_report, confusion_matrix, accuracy_score

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))
import config
from src.data_loader import DAiSEEPreprocessor


def load_test_data():
    """Load test data"""
    preprocessor = DAiSEEPreprocessor()
    X_test, y_test = preprocessor.load_processed_data('Test')
    
    if X_test is None:
        print("❌ Test data not found!")
        sys.exit(1)
    
    # Convert labels to categorical
    y_test_cat = keras.utils.to_categorical(y_test, config.NUM_CLASSES)
    
    return X_test, y_test, y_test_cat


def evaluate_model():
    """Evaluate the trained model"""
    print("="*80)
    print("🎯 MODEL EVALUATION - F1-SCORE ANALYSIS")
    print("="*80 + "\n")
    
    # Load model
    model_path = os.path.join(config.MODELS_DIR, 'best_model.h5')
    if not os.path.exists(model_path):
        print(f"❌ Model not found at {model_path}")
        sys.exit(1)
    
    print(f"📦 Loading model from {model_path}...")
    model = keras.models.load_model(model_path)
    print("✓ Model loaded\n")
    
    # Load test data
    print("📁 Loading test data...")
    X_test, y_test, y_test_cat = load_test_data()
    print(f"✓ Test set: {X_test.shape}\n")
    
    # Predict
    print("🔮 Running predictions...")
    y_pred = model.predict(X_test, verbose=1)
    y_pred_classes = np.argmax(y_pred, axis=1)
    y_true_classes = y_test
    
    print("\n" + "="*80)
    print("📊 EVALUATION METRICS")
    print("="*80 + "\n")
    
    # Overall accuracy
    accuracy = accuracy_score(y_true_classes, y_pred_classes)
    print(f"🎯 Accuracy: {accuracy:.4f} ({accuracy*100:.2f}%)\n")
    
    # F1-Scores
    f1_macro = f1_score(y_true_classes, y_pred_classes, average='macro')
    f1_weighted = f1_score(y_true_classes, y_pred_classes, average='weighted')
    f1_per_class = f1_score(y_true_classes, y_pred_classes, average=None)
    
    print(f"📈 F1-Score (Macro): {f1_macro:.4f}")
    print(f"📈 F1-Score (Weighted): {f1_weighted:.4f}\n")
    
    print("📊 F1-Score Per Class:")
    print("-" * 40)
    for i, (class_name, f1) in enumerate(zip(config.CLASS_NAMES, f1_per_class)):
        print(f"  Class {i} ({class_name:12s}): {f1:.4f}")
    print()
    
    # Classification Report
    print("="*80)
    print("📋 CLASSIFICATION REPORT")
    print("="*80 + "\n")
    
    # Get unique classes
    unique_classes = np.unique(np.concatenate([y_true_classes, y_pred_classes]))
    class_names_used = [config.CLASS_NAMES[i] for i in unique_classes]
    
    report = classification_report(
        y_true_classes,
        y_pred_classes,
        labels=unique_classes,
        target_names=class_names_used,
        digits=4
    )
    print(report)
    
    # Confusion Matrix
    cm = confusion_matrix(y_true_classes, y_pred_classes)
    print("="*80)
    print("🔢 CONFUSION MATRIX")
    print("="*80 + "\n")
    print("        Predicted →")
    print(f"        {' '.join(f'Class{i:2d}' for i in range(len(cm)))}")
    print("Actual  " + "-" * (8 * len(cm)))
    for i, row in enumerate(cm):
        print(f"Class{i:2d}  {' '.join(f'{val:7d}' for val in row)}")
    print()
    
    # Class distribution
    print("="*80)
    print("📊 CLASS DISTRIBUTION")
    print("="*80 + "\n")
    unique, counts = np.unique(y_true_classes, return_counts=True)
    print("True labels:")
    for cls, count in zip(unique, counts):
        print(f"  Class {cls} ({config.CLASS_NAMES[cls]:12s}): {count} samples")
    
    print("\nPredicted labels:")
    unique_pred, counts_pred = np.unique(y_pred_classes, return_counts=True)
    for cls, count in zip(unique_pred, counts_pred):
        print(f"  Class {cls} ({config.CLASS_NAMES[cls]:12s}): {count} samples")
    
    print("\n" + "="*80)
    print("✅ EVALUATION COMPLETE!")
    print("="*80 + "\n")
    
    # Save report
    report_path = os.path.join(config.OUTPUTS_DIR, 'evaluation_report.txt')
    with open(report_path, 'w') as f:
        f.write("MODEL EVALUATION REPORT\n")
        f.write("="*80 + "\n\n")
        f.write(f"Accuracy: {accuracy:.4f}\n")
        f.write(f"F1-Score (Macro): {f1_macro:.4f}\n")
        f.write(f"F1-Score (Weighted): {f1_weighted:.4f}\n\n")
        f.write("F1-Score Per Class:\n")
        for i, (class_name, f1) in enumerate(zip(config.CLASS_NAMES, f1_per_class)):
            f.write(f"  Class {i} ({class_name}): {f1:.4f}\n")
        f.write("\n" + report)
        f.write("\n\nConfusion Matrix:\n")
        f.write(str(cm))
    
    print(f"💾 Report saved to {report_path}")
    
    return {
        'accuracy': accuracy,
        'f1_macro': f1_macro,
        'f1_weighted': f1_weighted,
        'f1_per_class': f1_per_class.tolist(),
        'confusion_matrix': cm.tolist()
    }


if __name__ == '__main__':
    evaluate_model()
