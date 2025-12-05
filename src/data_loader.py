"""
Data preprocessing and loading for DAiSEE dataset
Handles video frame extraction, face detection, normalization, and class balancing
"""

import os
import sys
import cv2
import numpy as np
import pandas as pd
from pathlib import Path
from tqdm import tqdm
from mtcnn import MTCNN
from sklearn.utils.class_weight import compute_class_weight
from sklearn.model_selection import train_test_split
import h5py

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))
import config


class DAiSEEPreprocessor:
    """Preprocess DAiSEE dataset videos"""
    
    def __init__(self):
        self.raw_data_dir = config.RAW_DATA_DIR
        self.processed_data_dir = config.PROCESSED_DATA_DIR
        self.frame_width = config.FRAME_WIDTH
        self.frame_height = config.FRAME_HEIGHT
        self.sequence_length = config.SEQUENCE_LENGTH
        self.frame_rate = config.FRAME_RATE
        
        # Initialize face detector
        print("🔧 Initializing MTCNN face detector...")
        self.face_detector = MTCNN()
        
    def extract_frames_from_video(self, video_path, max_frames=None):
        """
        Extract frames from video file
        
        Args:
            video_path: Path to video file
            max_frames: Maximum number of frames to extract
            
        Returns:
            List of frames (numpy arrays)
        """
        frames = []
        cap = cv2.VideoCapture(video_path)
        
        if not cap.isOpened():
            print(f"❌ Cannot open video: {video_path}")
            return frames
        
        fps = cap.get(cv2.CAP_PROP_FPS)
        frame_interval = int(fps / self.frame_rate) if fps > 0 else 1
        
        frame_count = 0
        extracted_count = 0
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Extract every nth frame based on desired frame rate
            if frame_count % frame_interval == 0:
                frames.append(frame)
                extracted_count += 1
                
                if max_frames and extracted_count >= max_frames:
                    break
            
            frame_count += 1
        
        cap.release()
        return frames
    
    def detect_and_crop_face(self, frame, margin=20):
        """
        Detect face in frame and crop it
        
        Args:
            frame: Input frame (BGR)
            margin: Margin around detected face
            
        Returns:
            Cropped face image or None
        """
        # Convert BGR to RGB for MTCNN
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Detect faces
        detections = self.face_detector.detect_faces(rgb_frame)
        
        if not detections:
            # Fallback to OpenCV Haar Cascade if MTCNN fails
            return self._fallback_face_detection(frame, margin)
        
        # Get the largest face
        detection = max(detections, key=lambda x: x['box'][2] * x['box'][3])
        x, y, w, h = detection['box']
        
        # Add margin
        x = max(0, x - margin)
        y = max(0, y - margin)
        w = w + 2 * margin
        h = h + 2 * margin
        
        # Crop face
        face = frame[y:y+h, x:x+w]
        
        # Resize to target size
        face = cv2.resize(face, (self.frame_width, self.frame_height))
        
        return face
    
    def _fallback_face_detection(self, frame, margin=20):
        """Fallback to OpenCV Haar Cascade for face detection"""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Load Haar Cascade
        face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)
        
        if len(faces) == 0:
            # No face detected - resize entire frame
            return cv2.resize(frame, (self.frame_width, self.frame_height))
        
        # Get largest face
        x, y, w, h = max(faces, key=lambda f: f[2] * f[3])
        
        # Add margin
        x = max(0, x - margin)
        y = max(0, y - margin)
        w = w + 2 * margin
        h = h + 2 * margin
        
        # Crop and resize
        face = frame[y:y+h, x:x+w]
        face = cv2.resize(face, (self.frame_width, self.frame_height))
        
        return face
    
    def normalize_frame(self, frame):
        """
        Normalize pixel values to [0, 1]
        
        Args:
            frame: Input frame
            
        Returns:
            Normalized frame
        """
        return frame.astype(np.float32) / 255.0
    
    def create_sequences(self, frames):
        """
        Create sequences of fixed length from frames
        
        Args:
            frames: List of frames
            
        Returns:
            List of sequences
        """
        sequences = []
        
        if len(frames) < self.sequence_length:
            # Pad with repeated frames if not enough
            while len(frames) < self.sequence_length:
                frames.append(frames[-1])
        
        # Create non-overlapping sequences
        for i in range(0, len(frames) - self.sequence_length + 1, self.sequence_length):
            sequence = frames[i:i + self.sequence_length]
            sequences.append(sequence)
        
        return sequences
    
    def process_video(self, video_path, label):
        """
        Complete preprocessing pipeline for a video
        
        Args:
            video_path: Path to video file
            label: Ground truth label
            
        Returns:
            List of (sequence, label) tuples
        """
        # Extract frames
        frames = self.extract_frames_from_video(video_path)
        
        if not frames:
            return []
        
        # Detect and crop faces
        processed_frames = []
        for frame in frames:
            face = self.detect_and_crop_face(frame)
            if face is not None:
                normalized_face = self.normalize_frame(face)
                processed_frames.append(normalized_face)
        
        if not processed_frames:
            return []
        
        # Create sequences
        sequences = self.create_sequences(processed_frames)
        
        # Return with labels
        return [(seq, label) for seq in sequences]
    
    def load_labels_from_csv(self, csv_path):
        """
        Load labels from CSV file - extract dominant emotion
        DAiSEE has 4 emotions: Boredom, Confusion, Engagement, Frustration
        
        Args:
            csv_path: Path to labels CSV
            
        Returns:
            Dictionary mapping video name to dominant emotion label (0-3)
        """
        if not os.path.exists(csv_path):
            print(f"⚠️ Labels file not found: {csv_path}")
            return {}
        
        df = pd.read_csv(csv_path)
        label_dict = {}
        
        emotion_columns = ['Boredom', 'Confusion', 'Engagement', 'Frustration']
        
        for _, row in df.iterrows():
            # Get video ID (try different possible column names)
            video_id = row.get('ClipID', row.get('VideoID', row.get('video_name', '')))
            
            # Get all emotion scores (0-3 for each emotion)
            emotion_scores = [
                row.get('Boredom', 0),
                row.get('Confusion', 0), 
                row.get('Engagement', 0),
                row.get('Frustration', 0)
            ]
            
            # Find dominant emotion (highest score)
            dominant_emotion_idx = np.argmax(emotion_scores)
            label_dict[str(video_id)] = int(dominant_emotion_idx)
        
        return label_dict
    
    def process_dataset(self, split='Train'):
        """
        Process entire dataset split
        
        Args:
            split: 'Train', 'Validation', or 'Test'
            
        Returns:
            X (sequences), y (labels)
        """
        print(f"\n📊 Processing {split} dataset...")
        
        # Paths - DAiSEE has DataSet and Labels subdirectories
        split_dir = os.path.join(self.raw_data_dir, 'DataSet', split)
        labels_csv = os.path.join(self.raw_data_dir, 'Labels', f'{split}Labels.csv')
        
        if not os.path.exists(split_dir):
            print(f"❌ Split directory not found: {split_dir}")
            return None, None
        
        # Load labels
        label_dict = self.load_labels_from_csv(labels_csv)
        
        # Get all video files
        video_files = []
        for ext in ['*.avi', '*.mp4', '*.AVI', '*.MP4']:
            video_files.extend(Path(split_dir).rglob(ext))
        
        print(f"Found {len(video_files)} videos")
        
        X, y = [], []
        
        # Process each video
        for video_path in tqdm(video_files, desc=f"Processing {split}"):
            video_name = video_path.stem
            
            # Get label
            label = label_dict.get(video_name, 0)  # Default to 0 if not found
            
            # Process video
            sequences = self.process_video(str(video_path), label)
            
            for seq, lbl in sequences:
                X.append(seq)
                y.append(lbl)
        
        X = np.array(X)
        y = np.array(y)
        
        print(f"✓ Processed {len(X)} sequences with shape {X.shape}")
        
        return X, y
    
    def compute_class_weights(self, y):
        """
        Compute class weights for imbalanced dataset
        
        Args:
            y: Labels array
            
        Returns:
            Dictionary of class weights
        """
        classes = np.unique(y)
        weights = compute_class_weight('balanced', classes=classes, y=y)
        class_weights = dict(zip(classes, weights))
        
        print(f"\n⚖️ Class weights: {class_weights}")
        
        return class_weights
    
    def save_processed_data(self, X, y, split):
        """Save processed data to disk"""
        output_path = os.path.join(self.processed_data_dir, f'{split}.npz')
        np.savez_compressed(output_path, X=X, y=y)
        print(f"✓ Saved to {output_path}")
    
    def load_processed_data(self, split):
        """Load processed data from disk (supports .h5, .npz)"""
        # Try HDF5 first
        h5_path = os.path.join(self.processed_data_dir, f'{split}.h5')
        if os.path.exists(h5_path):
            print(f"📂 Loading from {h5_path}...")
            with h5py.File(h5_path, 'r') as f:
                X = f['X'][:]
                y = f['y'][:]
            return X, y
        
        # Fallback to npz
        npz_path = os.path.join(self.processed_data_dir, f'{split}.npz')
        if os.path.exists(npz_path):
            print(f"📂 Loading from {npz_path}...")
            data = np.load(npz_path)
            return data['X'], data['y']
        
        print(f"❌ Processed data not found: {h5_path} or {npz_path}")
        return None, None


def main():
    """Main preprocessing pipeline"""
    preprocessor = DAiSEEPreprocessor()
    
    # Process all splits
    for split in ['Train', 'Validation', 'Test']:
        X, y = preprocessor.process_dataset(split)
        
        if X is not None:
            preprocessor.save_processed_data(X, y, split)
            
            if split == 'Train':
                # Compute class weights for training data
                class_weights = preprocessor.compute_class_weights(y)
                
                # Save class weights
                weights_path = os.path.join(config.PROCESSED_DATA_DIR, 'class_weights.pkl')
                with open(weights_path, 'wb') as f:
                    pickle.dump(class_weights, f)
    
    print("\n✅ Preprocessing completed!")


if __name__ == '__main__':
    main()
