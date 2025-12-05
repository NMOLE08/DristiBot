# Context-Aware Frustration Detection System

A real-time frustration detection system using **spatiotemporal deep learning** (CNN + LSTM/GRU) to analyze video clips and detect frustration levels from the DAiSEE dataset.

![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)
![TensorFlow](https://img.shields.io/badge/TensorFlow-2.x-orange.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

## 🎯 Features

- **Spatiotemporal Architecture**: TimeDistributed MobileNetV2 CNN + LSTM for sequence modeling
- **Face Detection**: MTCNN and OpenCV Haar Cascade for robust face detection
- **Real-time Inference**: Live webcam detection with visual overlays
- **Class Balancing**: Automatic class weight computation for imbalanced datasets
- **Comprehensive Training**: Callbacks for early stopping, learning rate reduction, and model checkpointing
- **Custom Metrics**: F1-Score (Macro) computed at the end of each epoch
- **Rich Visualization**: Training history plots, confusion matrices, and confidence bars

## 📁 Project Structure

```
emotions/
├── src/
│   ├── download_data.py      # Dataset downloader (Kaggle API)
│   ├── data_loader.py         # Preprocessing & data loading
│   ├── model.py               # Model architecture
│   ├── train.py               # Training script
│   └── live_inference.py      # Real-time webcam inference
├── data/
│   ├── raw/                   # Raw DAiSEE videos
│   └── processed/             # Preprocessed sequences (.npz)
├── models/                    # Saved models (.h5)
├── logs/                      # Training logs & TensorBoard
├── outputs/                   # Plots & visualizations
├── config.py                  # Configuration & hyperparameters
├── requirements.txt           # Dependencies
└── README.md                  # This file
```

## 🚀 Quick Start

### 1. Installation

```bash
# Clone or navigate to the project directory
cd e:\emotions

# Create virtual environment (recommended)
python -m venv venv
venv\Scripts\activate  # On Windows
# source venv/bin/activate  # On Linux/Mac

# Install dependencies
pip install -r requirements.txt
```

### 2. Download Dataset

#### Option A: Using Kaggle API (Recommended)

```bash
# Setup Kaggle credentials first:
# 1. Go to https://www.kaggle.com/account
# 2. Create API token and download kaggle.json
# 3. Place it in: C:\Users\<User>\.kaggle\kaggle.json

# Run download script
python src/download_data.py
```

#### Option B: Manual Download

1. Download DAiSEE dataset manually
2. Extract to `data/raw/` directory
3. Ensure structure: `data/raw/Train/`, `data/raw/Validation/`, `data/raw/Test/`

### 3. Preprocess Data

```bash
# Extract frames, detect faces, and create sequences
python src/data_loader.py
```

This will:
- Extract frames at 5 FPS from videos
- Detect and crop faces using MTCNN
- Normalize pixel values to [0, 1]
- Create sequences of 15 frames
- Compute class weights for balancing
- Save processed data to `data/processed/`

**⏱️ Note**: Preprocessing may take several hours depending on dataset size.

### 4. Train Model

```bash
# Train with LSTM (default)
python src/train.py
```

Training features:
- **Optimizer**: Adam (lr=1e-4)
- **Loss**: Categorical Crossentropy
- **Callbacks**: EarlyStopping, ModelCheckpoint, ReduceLROnPlateau
- **Metrics**: Accuracy, F1-Score (Macro)
- **Class Balancing**: Weighted loss based on class distribution

**Models saved**:
- `models/best_model.h5` - Best validation loss
- `models/final_model.h5` - Final epoch

**Outputs**:
- `outputs/training_history.png` - Loss, accuracy, F1-score plots
- `outputs/confusion_matrix.png` - Test set confusion matrix
- `logs/training_log.csv` - Epoch-by-epoch metrics
- `logs/tensorboard/` - TensorBoard logs

### 5. Run Live Inference

```bash
# Real-time webcam detection
python src/live_inference.py
```

**Controls**:
- **'q'** - Quit
- **'r'** - Reset frame buffer

**Display**:
- Green bounding box around detected face
- Predicted frustration level label
- Real-time confidence bars for all classes
- Frame buffer status

## 🏗️ Model Architecture

```
Input: (15, 224, 224, 3) - 15 frames of 224x224 RGB images

↓ TimeDistributed(MobileNetV2) - Feature extraction per frame
↓ LSTM(64) - Temporal modeling
↓ LSTM(32) - Deeper temporal features
↓ Dense(128, relu) + Dropout
↓ Dense(64, relu) + Dropout
↓ Dense(4, softmax) - 4 frustration levels

Output: [Very Low, Low, High, Very High]
```

**Key Components**:
- **CNN Backbone**: MobileNetV2 (pretrained on ImageNet)
- **Temporal Model**: 2-layer LSTM (or GRU alternative)
- **Regularization**: Dropout (0.5) + L2 regularization

## ⚙️ Configuration

Edit `config.py` to modify hyperparameters:

```python
# Video Processing
SEQUENCE_LENGTH = 15        # Frames per sequence
FRAME_RATE = 5             # Frames per second to extract
FRAME_WIDTH = 224          # Frame width
FRAME_HEIGHT = 224         # Frame height

# Model
LSTM_UNITS = 64            # LSTM hidden units
DROPOUT_RATE = 0.5         # Dropout rate
LEARNING_RATE = 1e-4       # Initial learning rate

# Training
EPOCHS = 50                # Maximum epochs
BATCH_SIZE = 8             # Batch size
PATIENCE = 10              # Early stopping patience
```

## 📊 Dataset Information

**DAiSEE**: Dataset for Affective States in E-learning Environments

- **Classes**: 4 engagement/frustration levels (Very Low, Low, High, Very High)
- **Videos**: ~9,000 video clips
- **Subjects**: 112 unique students
- **Duration**: 10-second clips
- **Splits**: Train / Validation / Test

**Citation**:
```bibtex
@inproceedings{gupta2016daisee,
  title={DAiSEE: Towards user engagement recognition in the wild},
  author={Gupta, Abhay and others},
  booktitle={arXiv preprint arXiv:1609.01885},
  year={2016}
}
```

## 🛠️ Troubleshooting

### MTCNN Installation Issues
```bash
pip install mtcnn --no-cache-dir
```

### CUDA/GPU Issues
```bash
# Verify GPU availability
python -c "import tensorflow as tf; print(tf.config.list_physical_devices('GPU'))"

# For CPU-only installation
pip install tensorflow-cpu==2.13.0
```

### Memory Issues
- Reduce `BATCH_SIZE` in config.py
- Reduce `SEQUENCE_LENGTH` (e.g., from 15 to 10)
- Use GRU instead of LSTM (faster, less memory)

## 📈 Expected Results

**Typical Performance** (may vary):
- **Accuracy**: 60-75%
- **F1-Score (Macro)**: 0.55-0.70
- **Training Time**: 2-4 hours (GPU) / 10-20 hours (CPU)
- **Inference Speed**: 10-15 FPS (webcam)

## 🔬 Advanced Usage

### Use GRU Instead of LSTM
In `train.py`, modify:
```python
trainer.train(use_gru=True)  # Faster training
```

### Fine-tune CNN Backbone
In `model.py`:
```python
builder.unfreeze_backbone(model, num_layers=20)
```

### View Model Architecture
```bash
python src/model.py
```

### Monitor Training with TensorBoard
```bash
tensorboard --logdir=logs/tensorboard
# Open http://localhost:6006
```

## 📝 License

This project is licensed under the MIT License.

## 🙏 Acknowledgments

- **DAiSEE Dataset** authors
- **TensorFlow** and **Keras** teams
- **MTCNN** by Zhang et al.
- **MobileNetV2** by Sandler et al.

## 📧 Contact

For issues or questions, please open an issue on the project repository.

---

**Built with ❤️ using TensorFlow & Keras**
