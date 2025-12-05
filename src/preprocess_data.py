"""
Quick data preprocessing script for DAiSEE dataset
Processes a subset of videos for training demonstration
"""

import os
import sys
from pathlib import Path
import numpy as np
import pickle
from tqdm import tqdm

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))
import config
from src.data_loader import DAiSEEPreprocessor


def preprocess_subset(max_videos_per_split=50):
    """
    Preprocess a subset of videos for quick training demonstration
    
    Args:
        max_videos_per_split: Maximum videos to process per split
    """
    print("="*70)
    print("🚀 DAiSEE Dataset Preprocessing - Quick Mode")
    print("="*70)
    
    preprocessor = DAiSEEPreprocessor()
    
    # Process each split
    for split in ['Train', 'Validation', 'Test']:
        print(f"\n{'='*70}")
        print(f"📊 Processing {split} split...")
        print(f"{'='*70}\n")
        
        # Paths
        split_dir = os.path.join(config.RAW_DATA_DIR, 'DataSet', split)
        labels_csv = os.path.join(config.RAW_DATA_DIR, 'Labels', f'{split}Labels.csv')
        
        if not os.path.exists(split_dir):
            print(f"❌ Split directory not found: {split_dir}")
            continue
        
        # Load labels
        label_dict = preprocessor.load_labels_from_csv(labels_csv)
        print(f"📋 Loaded {len(label_dict)} labels from CSV")
        
        # Get all video files
        video_files = list(Path(split_dir).rglob('*.avi'))[:max_videos_per_split]
        print(f"🎥 Processing {len(video_files)} videos (subset)")
        
        X, y = [], []
        
        # Process each video
        for video_path in tqdm(video_files, desc=f"Processing {split}"):
            video_name = video_path.stem
            
            # Get label for Frustration (index 3 in CSV)
            label = label_dict.get(video_name, 0)
            
            # Process video (extract frames, detect faces, create sequences)
            try:
                sequences = preprocessor.process_video(str(video_path), label)
                
                for seq, lbl in sequences:
                    X.append(seq)
                    y.append(lbl)
            except Exception as e:
                print(f"\n⚠️ Error processing {video_name}: {str(e)}")
                continue
        
        if len(X) == 0:
            print(f"❌ No sequences generated for {split}")
            continue
        
        X = np.array(X)
        y = np.array(y)
        
        print(f"\n✓ Generated {len(X)} sequences")
        print(f"  Shape: {X.shape}")
        print(f"  Labels shape: {y.shape}")
        print(f"  Label distribution: {np.bincount(y)}")
        
        # Save processed data
        output_path = os.path.join(config.PROCESSED_DATA_DIR, f'{split}.npz')
        np.savez_compressed(output_path, X=X, y=y)
        print(f"💾 Saved to {output_path}")
        
        # Compute class weights for training data
        if split == 'Train':
            class_weights = preprocessor.compute_class_weights(y)
            weights_path = os.path.join(config.PROCESSED_DATA_DIR, 'class_weights.pkl')
            with open(weights_path, 'wb') as f:
                pickle.dump(class_weights, f)
            print(f"💾 Saved class weights to {weights_path}")
    
    print("\n" + "="*70)
    print("✅ Preprocessing completed successfully!")
    print("="*70)


if __name__ == '__main__':
    # Process subset for demonstration (50 videos per split)
    preprocess_subset(max_videos_per_split=50)
