"""
Configuration file for Context-Aware Frustration Detection System
"""

import os

# Project Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, 'data')
RAW_DATA_DIR = os.path.join(DATA_DIR, 'raw', 'DAiSEE', 'DAiSEE')  # Point to actual DAiSEE data
PROCESSED_DATA_DIR = os.path.join(DATA_DIR, 'processed')
MODELS_DIR = os.path.join(BASE_DIR, 'models')
LOGS_DIR = os.path.join(BASE_DIR, 'logs')
OUTPUTS_DIR = os.path.join(BASE_DIR, 'outputs')

# Dataset Configuration
DATASET_NAME = 'DAiSEE'
KAGGLE_DATASET = 'prithwirajsust/daisee-dataset'  # Example - update with actual dataset
NUM_CLASSES = 4  # 4 emotions: Boredom, Confusion, Engagement, Frustration
CLASS_NAMES = ['Boredom', 'Confusion', 'Engagement', 'Frustration']

# Video Processing
FRAME_WIDTH = 224
FRAME_HEIGHT = 224
SEQUENCE_LENGTH = 15  # Number of frames per sequence (must match trained model)
FRAME_RATE = 5  # Extract 5 frames per second
BATCH_SIZE = 8

# Model Configuration
BACKBONE = 'MobileNetV2'
LSTM_UNITS = 64
DROPOUT_RATE = 0.5
LEARNING_RATE = 1e-4

# Training Configuration
EPOCHS = 100
PATIENCE = 15  # For early stopping
VALIDATION_SPLIT = 0.2
TEST_SPLIT = 0.1

# Callbacks
REDUCE_LR_PATIENCE = 5
REDUCE_LR_FACTOR = 0.5
MIN_LR = 1e-7

# Inference
CONFIDENCE_THRESHOLD = 0.6
WEBCAM_BUFFER_SIZE = 15

# Create directories if they don't exist
for directory in [DATA_DIR, RAW_DATA_DIR, PROCESSED_DATA_DIR, 
                  MODELS_DIR, LOGS_DIR, OUTPUTS_DIR]:
    os.makedirs(directory, exist_ok=True)
