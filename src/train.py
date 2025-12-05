"""
Training script for emotion detection model
Detects 4 emotions: Boredom, Confusion, Engagement, Frustration
Includes callbacks, custom metrics, and class balancing
"""

import os
import sys
import pickle
from pathlib import Path
import numpy as np
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.losses import CategoricalCrossentropy
import tensorflow as tf
from tensorflow.keras.callbacks import (
    EarlyStopping,
    ModelCheckpoint,
    ReduceLROnPlateau,
    TensorBoard,
    CSVLogger
)
from sklearn.metrics import f1_score, classification_report, confusion_matrix
from sklearn.preprocessing import label_binarize
# import matplotlib.pyplot as plt
# import seaborn as sns

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))
import config
from src.model import create_model
from src.data_loader import DAiSEEPreprocessor


class FocalLoss(keras.losses.Loss):
    """Focal Loss for handling class imbalance"""
    def __init__(self, alpha=0.25, gamma=2.0):
        super().__init__()
        self.alpha = alpha
        self.gamma = gamma
    
    def call(self, y_true, y_pred):
        # Clip predictions to prevent log(0)
        y_pred = tf.clip_by_value(y_pred, 1e-7, 1 - 1e-7)
        
        # Calculate cross entropy
        cross_entropy = -y_true * tf.math.log(y_pred)
        
        # Calculate focal loss
        weight = self.alpha * tf.pow(1 - y_pred, self.gamma)
        focal_loss = weight * cross_entropy
        
        return tf.reduce_mean(tf.reduce_sum(focal_loss, axis=1))


class F1ScoreCallback(keras.callbacks.Callback):
    """Focal Loss for handling class imbalance"""
    def __init__(self, alpha=0.25, gamma=2.0):
        super().__init__()
        self.alpha = alpha
        self.gamma = gamma
    
    def call(self, y_true, y_pred):
        # Clip predictions to prevent log(0)
        y_pred = tf.clip_by_value(y_pred, 1e-7, 1 - 1e-7)
        
        # Calculate cross entropy
        cross_entropy = -y_true * tf.math.log(y_pred)
        
        # Calculate focal loss
        weight = self.alpha * tf.pow(1 - y_pred, self.gamma)
        focal_loss = weight * cross_entropy
        
        return tf.reduce_mean(tf.reduce_sum(focal_loss, axis=1))


class F1ScoreCallback(keras.callbacks.Callback):
    """Custom callback to compute F1-Score (Macro) at the end of each epoch"""
    
    def __init__(self, validation_data, num_classes):
        super().__init__()
        self.validation_data = validation_data
        self.num_classes = num_classes
        self.f1_scores = []
    
    def on_epoch_end(self, epoch, logs=None):
        """Compute F1-Score after each epoch"""
        X_val, y_val = self.validation_data
        
        # Predict
        y_pred = self.model.predict(X_val, verbose=0)
        y_pred_classes = np.argmax(y_pred, axis=1)
        y_true_classes = np.argmax(y_val, axis=1)
        
        # Compute F1-Score (Macro)
        f1_macro = f1_score(y_true_classes, y_pred_classes, average='macro')
        
        self.f1_scores.append(f1_macro)
        
        # Print with color
        print(f"\n{'='*70}")
        print(f"📊 Epoch {epoch + 1} - F1-Score (Macro): {f1_macro:.4f}")
        print(f"{'='*70}\n")
        
        # Log to TensorBoard
        logs['f1_macro'] = f1_macro


class EmotionDetectionTrainer:
    """Trainer class for emotion detection model (4 emotions)"""
    
    def __init__(self):
        self.model = None
        self.history = None
        self.class_weights = None
        
    def load_data(self):
        """Load preprocessed data"""
        print("📁 Loading preprocessed data...")
        
        preprocessor = DAiSEEPreprocessor()
        
        # Load training data
        X_train, y_train = preprocessor.load_processed_data('Train')
        X_val, y_val = preprocessor.load_processed_data('Validation')
        
        # Try to load test data, but don't fail if memory error occurs
        try:
            X_test, y_test = preprocessor.load_processed_data('Test')
        except (MemoryError, Exception) as e:
            print(f"⚠️ Skipping test data due to memory constraints: {e}")
            X_test, y_test = None, None
        
        if X_train is None:
            print("❌ Training data not found. Please run preprocessing first.")
            sys.exit(1)
        
        print(f"✓ Train: {X_train.shape}, Val: {X_val.shape if X_val is not None else 'None'}, Test: {X_test.shape if X_test is not None else 'Skipped (memory)'}")
        
        # Convert labels to categorical
        y_train_cat = keras.utils.to_categorical(y_train, config.NUM_CLASSES)
        y_val_cat = keras.utils.to_categorical(y_val, config.NUM_CLASSES) if y_val is not None else None
        y_test_cat = keras.utils.to_categorical(y_test, config.NUM_CLASSES) if y_test is not None else None
        
        # Load class weights
        weights_path = os.path.join(config.PROCESSED_DATA_DIR, 'class_weights.pkl')
        if os.path.exists(weights_path):
            with open(weights_path, 'rb') as f:
                self.class_weights = pickle.load(f)
            print(f"✓ Loaded class weights: {self.class_weights}")
        
        return (X_train, y_train_cat), (X_val, y_val_cat), (X_test, y_test_cat)
    
    def create_callbacks(self, validation_data):
        """Create training callbacks"""
        callbacks = []
        
        # Model checkpoint - save best model
        checkpoint_path = os.path.join(config.MODELS_DIR, 'best_model.h5')
        checkpoint = ModelCheckpoint(
            checkpoint_path,
            monitor='val_loss',
            save_best_only=True,
            save_weights_only=False,
            mode='min',
            verbose=1
        )
        callbacks.append(checkpoint)
        
        # Early stopping
        early_stop = EarlyStopping(
            monitor='val_loss',
            patience=config.PATIENCE,
            restore_best_weights=True,
            verbose=1
        )
        callbacks.append(early_stop)
        
        # Reduce learning rate on plateau
        reduce_lr = ReduceLROnPlateau(
            monitor='val_loss',
            factor=0.3,  # More aggressive LR reduction
            patience=5,
            min_lr=1e-7,
            verbose=1
        )
        callbacks.append(reduce_lr)
        
        # TensorBoard
        tensorboard_dir = os.path.join(config.LOGS_DIR, 'tensorboard')
        os.makedirs(tensorboard_dir, exist_ok=True)
        tensorboard = TensorBoard(
            log_dir=tensorboard_dir,
            histogram_freq=1,
            write_graph=True
        )
        callbacks.append(tensorboard)
        
        # CSV Logger
        csv_path = os.path.join(config.LOGS_DIR, 'training_log.csv')
        csv_logger = CSVLogger(csv_path, append=True)
        callbacks.append(csv_logger)
        
        # F1-Score callback
        f1_callback = F1ScoreCallback(validation_data, config.NUM_CLASSES)
        callbacks.append(f1_callback)
        
        return callbacks, f1_callback
    
    def compile_model(self, model):
        """Compile model with optimizer and Focal Loss"""
        optimizer = Adam(learning_rate=config.LEARNING_RATE)
        loss = FocalLoss(alpha=0.25, gamma=2.0)  # Focal loss for class imbalance
        
        model.compile(
            optimizer=optimizer,
            loss=loss,
            metrics=['accuracy', 'categorical_crossentropy']
        )
        
        print("✓ Model compiled with Focal Loss")
        
        return model
    
    def train(self, use_gru=False):
        """Main training loop"""
        print("\n" + "="*80)
        print("🚀 STARTING TRAINING")
        print("="*80 + "\n")
        
        # Load data
        (X_train, y_train), (X_val, y_val), (X_test, y_test) = self.load_data()
        
        # Create model
        self.model = create_model(use_gru=use_gru)
        self.model = self.compile_model(self.model)
        
        # Print summary
        self.model.summary()
        
        # Create callbacks
        validation_data = (X_val, y_val) if X_val is not None else None
        callbacks_list, f1_callback = self.create_callbacks(validation_data)
        
        # Train
        print("\n🏋️ Training model...\n")
        
        self.history = self.model.fit(
            X_train,
            y_train,
            batch_size=config.BATCH_SIZE,
            epochs=config.EPOCHS,
            validation_data=validation_data,
            callbacks=callbacks_list,
            class_weight=self.class_weights,
            verbose=1
        )
        
        # Save final model
        final_model_path = os.path.join(config.MODELS_DIR, 'final_model.h5')
        self.model.save(final_model_path)
        print(f"\n✓ Final model saved to {final_model_path}")
        
        # Plot training history
        self.plot_training_history(f1_callback.f1_scores)
        
        # Evaluate on test set if available
        if X_test is not None:
            self.evaluate(X_test, y_test)
        
        print("\n✅ Training completed!")
    
    def plot_training_history(self, f1_scores):
        """Plot training history"""
        print("\n⚠️ Skipping plots (matplotlib unavailable)")
        return
        # fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        
        # Loss
        axes[0, 0].plot(self.history.history['loss'], label='Train Loss')
        if 'val_loss' in self.history.history:
            axes[0, 0].plot(self.history.history['val_loss'], label='Val Loss')
        axes[0, 0].set_xlabel('Epoch')
        axes[0, 0].set_ylabel('Loss')
        axes[0, 0].set_title('Training & Validation Loss')
        axes[0, 0].legend()
        axes[0, 0].grid(True)
        
        # Accuracy
        axes[0, 1].plot(self.history.history['accuracy'], label='Train Accuracy')
        if 'val_accuracy' in self.history.history:
            axes[0, 1].plot(self.history.history['val_accuracy'], label='Val Accuracy')
        axes[0, 1].set_xlabel('Epoch')
        axes[0, 1].set_ylabel('Accuracy')
        axes[0, 1].set_title('Training & Validation Accuracy')
        axes[0, 1].legend()
        axes[0, 1].grid(True)
        
        # F1-Score
        axes[1, 0].plot(f1_scores, label='F1-Score (Macro)', color='green')
        axes[1, 0].set_xlabel('Epoch')
        axes[1, 0].set_ylabel('F1-Score')
        axes[1, 0].set_title('F1-Score (Macro) per Epoch')
        axes[1, 0].legend()
        axes[1, 0].grid(True)
        
        # Learning rate
        if 'lr' in self.history.history:
            axes[1, 1].plot(self.history.history['lr'], label='Learning Rate', color='orange')
            axes[1, 1].set_xlabel('Epoch')
            axes[1, 1].set_ylabel('Learning Rate')
            axes[1, 1].set_title('Learning Rate Schedule')
            axes[1, 1].set_yscale('log')
            axes[1, 1].legend()
            axes[1, 1].grid(True)
        
        plt.tight_layout()
        
        plot_path = os.path.join(config.OUTPUTS_DIR, 'training_history.png')
        plt.savefig(plot_path, dpi=150)
        print(f"✓ Training history plot saved to {plot_path}")
        plt.close()
    
    def evaluate(self, X_test, y_test):
        """Evaluate model on test set"""
        print("\n" + "="*80)
        print("📊 EVALUATING ON TEST SET")
        print("="*80 + "\n")
        
        # Predict
        y_pred = self.model.predict(X_test)
        y_pred_classes = np.argmax(y_pred, axis=1)
        y_true_classes = np.argmax(y_test, axis=1)
        
        # Classification report
        print("\nClassification Report:")
        print("="*80)
        report = classification_report(
            y_true_classes,
            y_pred_classes,
            target_names=config.CLASS_NAMES,
            digits=4
        )
        print(report)
        
        # Save report
        report_path = os.path.join(config.OUTPUTS_DIR, 'classification_report.txt')
        with open(report_path, 'w') as f:
            f.write(report)
        
        # Confusion matrix
        cm = confusion_matrix(y_true_classes, y_pred_classes)
        print("\n📊 Confusion Matrix:")
        print(cm)
        
        # plt.figure(figsize=(10, 8))
        # sns.heatmap(
        #     cm,
        #     annot=True,
        #     fmt='d',
        #     cmap='Blues',
        #     xticklabels=config.CLASS_NAMES,
        #     yticklabels=config.CLASS_NAMES
        # )
        # plt.xlabel('Predicted')
        # plt.ylabel('True')
        # plt.title('Confusion Matrix - Test Set')
        
        # cm_path = os.path.join(config.OUTPUTS_DIR, 'confusion_matrix.png')
        # plt.savefig(cm_path, dpi=150, bbox_inches='tight')
        # print(f"\n✓ Confusion matrix saved to {cm_path}")
        # plt.close()
        
        # F1-Score
        f1_macro = f1_score(y_true_classes, y_pred_classes, average='macro')
        f1_weighted = f1_score(y_true_classes, y_pred_classes, average='weighted')
        
        print(f"\n📊 Test Set Metrics:")
        print(f"   F1-Score (Macro): {f1_macro:.4f}")
        print(f"   F1-Score (Weighted): {f1_weighted:.4f}")


def main():
    """Main function"""
    trainer = EmotionDetectionTrainer()
    
    # Train with LSTM (default)
    trainer.train(use_gru=False)
    
    # Optionally train with GRU
    # trainer.train(use_gru=True)


if __name__ == '__main__':
    main()
