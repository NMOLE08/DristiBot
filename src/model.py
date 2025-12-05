"""
Spatiotemporal model architecture for emotion detection
Detects 4 emotions: Boredom, Confusion, Engagement, Frustration
Uses TimeDistributed CNN + LSTM/GRU
"""

import sys
from pathlib import Path
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers, models
from tensorflow.keras.applications import MobileNetV2

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))
import config


class EmotionDetectionModel:
    """Build spatiotemporal model for emotion detection (4 emotions)"""
    
    def __init__(
        self,
        sequence_length=config.SEQUENCE_LENGTH,
        frame_height=config.FRAME_HEIGHT,
        frame_width=config.FRAME_WIDTH,
        num_classes=config.NUM_CLASSES,
        lstm_units=config.LSTM_UNITS,
        dropout_rate=config.DROPOUT_RATE,
        backbone=config.BACKBONE
    ):
        self.sequence_length = sequence_length
        self.frame_height = frame_height
        self.frame_width = frame_width
        self.num_classes = num_classes
        self.lstm_units = lstm_units
        self.dropout_rate = dropout_rate
        self.backbone = backbone
        
    def build_cnn_backbone(self):
        """
        Build CNN backbone for feature extraction
        Uses pretrained MobileNetV2 without top layer
        
        Returns:
            CNN model
        """
        # Load pretrained MobileNetV2
        base_model = MobileNetV2(
            input_shape=(self.frame_height, self.frame_width, 3),
            include_top=False,
            weights='imagenet',
            pooling='avg'  # Global average pooling
        )
        
        # Freeze base model initially
        base_model.trainable = False
        
        # Build feature extractor
        inputs = layers.Input(shape=(self.frame_height, self.frame_width, 3))
        x = base_model(inputs)
        x = layers.Dense(512, activation='relu')(x)
        x = layers.Dropout(self.dropout_rate)(x)
        
        model = models.Model(inputs=inputs, outputs=x, name='CNN_Backbone')
        
        return model
    
    def build_lstm_model(self, cnn_backbone):
        """
        Build complete spatiotemporal model
        TimeDistributed CNN + LSTM + Dense classification head
        
        Args:
            cnn_backbone: CNN model for feature extraction
            
        Returns:
            Complete model
        """
        # Input layer for sequence of frames
        inputs = layers.Input(
            shape=(self.sequence_length, self.frame_height, self.frame_width, 3),
            name='input_sequence'
        )
        
        # TimeDistributed CNN for feature extraction from each frame
        x = layers.TimeDistributed(cnn_backbone, name='timedistributed_cnn')(inputs)
        
        # Recurrent layers
        x = layers.LSTM(
            self.lstm_units,
            return_sequences=True,
            dropout=self.dropout_rate,
            recurrent_dropout=0.2,
            name='lstm_1'
        )(x)
        
        x = layers.LSTM(
            self.lstm_units // 2,
            return_sequences=False,
            dropout=self.dropout_rate,
            recurrent_dropout=0.2,
            name='lstm_2'
        )(x)
        
        # Dense layers
        x = layers.Dense(128, activation='relu', name='dense_1')(x)
        x = layers.Dropout(self.dropout_rate)(x)
        x = layers.Dense(64, activation='relu', name='dense_2')(x)
        x = layers.Dropout(self.dropout_rate / 2)(x)
        
        # Output layer - 4 classes with softmax
        outputs = layers.Dense(
            self.num_classes,
            activation='softmax',
            name='output'
        )(x)
        
        # Create model
        model = models.Model(inputs=inputs, outputs=outputs, name='EmotionDetector')
        
        return model
    
    def build_gru_model(self, cnn_backbone):
        """
        Alternative: Build model with GRU instead of LSTM
        Generally faster than LSTM with similar performance
        
        Args:
            cnn_backbone: CNN model for feature extraction
            
        Returns:
            Complete model
        """
        inputs = layers.Input(
            shape=(self.sequence_length, self.frame_height, self.frame_width, 3),
            name='input_sequence'
        )
        
        # TimeDistributed CNN
        x = layers.TimeDistributed(cnn_backbone, name='timedistributed_cnn')(inputs)
        
        # GRU layers
        x = layers.GRU(
            self.lstm_units,
            return_sequences=True,
            dropout=self.dropout_rate,
            recurrent_dropout=0.2,
            name='gru_1'
        )(x)
        
        x = layers.GRU(
            self.lstm_units // 2,
            return_sequences=False,
            dropout=self.dropout_rate,
            recurrent_dropout=0.2,
            name='gru_2'
        )(x)
        
        # Dense layers
        x = layers.Dense(128, activation='relu', name='dense_1')(x)
        x = layers.Dropout(self.dropout_rate)(x)
        x = layers.Dense(64, activation='relu', name='dense_2')(x)
        x = layers.Dropout(self.dropout_rate / 2)(x)
        
        # Output
        outputs = layers.Dense(
            self.num_classes,
            activation='softmax',
            name='output'
        )(x)
        
        model = models.Model(inputs=inputs, outputs=outputs, name='EmotionDetector_GRU')
        
        return model
    
    def build(self, use_gru=False):
        """
        Build complete model
        
        Args:
            use_gru: If True, use GRU instead of LSTM
            
        Returns:
            Compiled model
        """
        print("🏗️ Building model...")
        
        # Build CNN backbone
        cnn_backbone = self.build_cnn_backbone()
        
        # Build complete model
        if use_gru:
            model = self.build_gru_model(cnn_backbone)
        else:
            model = self.build_lstm_model(cnn_backbone)
        
        print(f"✓ Model built successfully!")
        print(f"Total parameters: {model.count_params():,}")
        
        return model
    
    def unfreeze_backbone(self, model, num_layers=20):
        """
        Unfreeze last N layers of CNN backbone for fine-tuning
        
        Args:
            model: Complete model
            num_layers: Number of layers to unfreeze
        """
        # Get the TimeDistributed layer
        td_layer = model.get_layer('timedistributed_cnn')
        cnn_backbone = td_layer.layer
        
        # Unfreeze last N layers
        for layer in cnn_backbone.layers[-num_layers:]:
            layer.trainable = True
        
        print(f"✓ Unfroze last {num_layers} layers of CNN backbone")


def create_model(use_gru=False):
    """
    Convenience function to create model
    
    Args:
        use_gru: Use GRU instead of LSTM
        
    Returns:
        Model instance
    """
    builder = EmotionDetectionModel()
    model = builder.build(use_gru=use_gru)
    return model


def print_model_summary():
    """Print model architecture summary"""
    model = create_model()
    print("\n" + "=" * 80)
    print("MODEL SUMMARY")
    print("=" * 80)
    model.summary()
    
    # Save model architecture plot
    try:
        plot_path = os.path.join(config.OUTPUTS_DIR, 'model_architecture.png')
        keras.utils.plot_model(
            model,
            to_file=plot_path,
            show_shapes=True,
            show_layer_names=True,
            rankdir='TB',
            dpi=96
        )
        print(f"\n✓ Model architecture saved to {plot_path}")
    except Exception as e:
        print(f"⚠️ Could not save model plot: {e}")


if __name__ == '__main__':
    import os
    print_model_summary()
