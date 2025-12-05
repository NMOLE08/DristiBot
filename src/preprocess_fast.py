"""
Fast data preprocessing script for DAiSEE dataset - without face detection
Processes videos quickly by resizing frames directly
"""

import os
import sys
from pathlib import Path
import numpy as np
import cv2
import pandas as pd
import h5py
from tqdm import tqdm
from sklearn.utils.class_weight import compute_class_weight

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))
import config


def extract_and_resize_frames(video_path, target_size=(224, 224), max_frames=30):
    """Extract frames and resize them"""
    frames = []
    cap = cv2.VideoCapture(video_path)
    
    if not cap.isOpened():
        return frames
    
    fps = cap.get(cv2.CAP_PROP_FPS)
    frame_interval = max(int(fps / 5), 1) if fps > 0 else 1
    
    frame_count = 0
    extracted_count = 0
    
    while extracted_count < max_frames:
        ret, frame = cap.read()
        if not ret:
            break
        
        if frame_count % frame_interval == 0:
            # Resize frame
            resized = cv2.resize(frame, target_size)
            # Normalize to [0, 1]
            normalized = resized.astype(np.float32) / 255.0
            frames.append(normalized)
            extracted_count += 1
        
        frame_count += 1
    
    cap.release()
    
    # Pad if not enough frames
    while len(frames) < config.SEQUENCE_LENGTH:
        if frames:
            frames.append(frames[-1])
        else:
            break
    
    return frames


def load_labels(labels_csv):
    """Load labels from CSV"""
    if not os.path.exists(labels_csv):
        return {}
    
    df = pd.read_csv(labels_csv)
    label_dict = {}
    
    for _, row in df.iterrows():
        clip_id = str(row['ClipID']).replace('.avi', '')
        # Use Frustration column (note: there's a trailing space in the CSV)
        label = int(row['Frustration '])
        label_dict[clip_id] = label
    
    return label_dict


def process_split(split, max_videos=100):
    """Process a data split"""
    print(f"\n{'='*70}")
    print(f"📊 Processing {split} split...")
    print(f"{'='*70}\n")
    
    split_dir = os.path.join(config.RAW_DATA_DIR, 'DataSet', split)
    labels_csv = os.path.join(config.RAW_DATA_DIR, 'Labels', f'{split}Labels.csv')
    
    if not os.path.exists(split_dir):
        print(f"❌ Split directory not found: {split_dir}")
        return None, None
    
    # Load labels
    label_dict = load_labels(labels_csv)
    print(f"📋 Loaded {len(label_dict)} labels")
    
    # Get video files
    video_files = list(Path(split_dir).rglob('*.avi'))[:max_videos]
    print(f"🎥 Processing {len(video_files)} videos")
    
    X, y = [], []
    
    for video_path in tqdm(video_files, desc=f"{split}"):
        video_name = video_path.stem
        
        # Get label
        label = label_dict.get(video_name, 0)
        
        try:
            # Extract frames
            frames = extract_and_resize_frames(str(video_path))
            
            if len(frames) >= config.SEQUENCE_LENGTH:
                # Take only sequence_length frames
                sequence = frames[:config.SEQUENCE_LENGTH]
                X.append(sequence)
                y.append(label)
        except Exception as e:
            continue
    
    if len(X) == 0:
        return None, None
    
    X = np.array(X)
    y = np.array(y)
    
    print(f"\n✓ Generated {len(X)} sequences")
    print(f"  Shape: {X.shape}")
    print(f"  Labels: {np.bincount(y)}")
    
    return X, y


def main():
    """Main preprocessing"""
    print("="*70)
    print("🚀 DAiSEE Fast Preprocessing (No Face Detection)")
    print("="*70)
    
    # Process splits
    for split, max_vids in [('Train', 200), ('Validation', 100), ('Test', 100)]:
        X, y = process_split(split, max_videos=max_vids)
        
        if X is not None:
            # Save as HDF5 for efficient large array storage
            output_path = os.path.join(config.PROCESSED_DATA_DIR, f'{split}.h5')
            print(f"💾 Saving to {output_path}...")
            with h5py.File(output_path, 'w') as f:
                f.create_dataset('X', data=X, compression='gzip', compression_opts=1)
                f.create_dataset('y', data=y)
            print(f"✓ Saved successfully\n")
            
            # Compute class weights for training
            if split == 'Train':
                classes = np.unique(y)
                weights = compute_class_weight('balanced', classes=classes, y=y)
                class_weights = dict(zip(classes, weights))
                print(f"⚖️ Class weights: {class_weights}")
                
                weights_path = os.path.join(config.PROCESSED_DATA_DIR, 'class_weights.npy')
                np.save(weights_path, class_weights)
                print(f"💾 Saved class weights\n")
    
    print("="*70)
    print("✅ Preprocessing completed!")
    print("="*70)


if __name__ == '__main__':
    main()
