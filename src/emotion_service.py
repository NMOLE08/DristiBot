"""
Emotion Detection Background Service
Handles webcam capture, face detection, emotion inference, and cooldown logic
"""

import cv2
import numpy as np
from collections import deque
from datetime import datetime, timedelta
import threading
import time
from tensorflow import keras
from mtcnn import MTCNN
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))
import config


class EmotionDetectionService:
    """Background service for continuous emotion detection"""
    
    def __init__(self, camera_id=0, detection_interval=5, cooldown_period=180):
        """
        Initialize emotion detection service
        
        Args:
            camera_id: Webcam device ID
            detection_interval: Seconds between detections
            cooldown_period: Seconds to wait before next intervention
        """
        self.camera_id = camera_id
        self.detection_interval = detection_interval
        self.cooldown_period = cooldown_period
        
        # Load model
        model_path = Path(config.MODELS_DIR) / 'best_model.h5'
        if not model_path.exists():
            raise FileNotFoundError(f"Model not found at {model_path}")
        
        print(f"Loading model from {model_path}...")
        self.model = keras.models.load_model(str(model_path))
        print("Model loaded successfully")
        
        # Initialize face detector
        print("Initializing face detector...")
        self.face_detector = MTCNN()
        print("Face detector ready")
        
        # Frame buffer
        self.frame_buffer = deque(maxlen=config.SEQUENCE_LENGTH)
        
        # State tracking
        self.current_emotion = None
        self.current_level = None
        self.current_confidence = 0.0
        self.current_probabilities = {}
        self.last_detection_time = None
        self.last_intervention = datetime.min
        
        # History and statistics
        self.detection_history = deque(maxlen=1000)
        self.session_start = datetime.now()
        self.intervention_count = 0
        
        # Control flags
        self.is_running = False
        self.stop_requested = False
        
        # Emotion mapping
        self.emotions = ['Boredom', 'Confusion', 'Engagement', 'Frustration']
        self.levels = ['Very Low', 'Low', 'High', 'Very High']
        
        # Intervention thresholds (high/very_high for negative emotions)
        self.intervention_emotions = ['Boredom', 'Confusion', 'Frustration']
    
    def detect_and_crop_face(self, frame):
        """Detect and crop face from frame"""
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        detections = self.face_detector.detect_faces(rgb_frame)
        
        if not detections:
            # Fallback: use entire frame
            return cv2.resize(frame, (config.FRAME_WIDTH, config.FRAME_HEIGHT))
        
        # Get largest face
        detection = max(detections, key=lambda x: x['box'][2] * x['box'][3])
        x, y, w, h = detection['box']
        
        # Ensure valid coordinates
        x, y = max(0, x), max(0, y)
        w = min(w, frame.shape[1] - x)
        h = min(h, frame.shape[0] - y)
        
        # Crop and resize
        face = frame[y:y+h, x:x+w]
        return cv2.resize(face, (config.FRAME_WIDTH, config.FRAME_HEIGHT))
    
    def preprocess_frame(self, frame):
        """Normalize frame for model input"""
        return frame.astype(np.float32) / 255.0
    
    def predict_emotion(self):
        """Make emotion prediction on current buffer"""
        if len(self.frame_buffer) < config.SEQUENCE_LENGTH:
            return None
        
        # Prepare sequence
        sequence = np.array(list(self.frame_buffer))
        sequence = np.expand_dims(sequence, axis=0)
        
        # Predict
        predictions = self.model.predict(sequence, verbose=0)[0]
        
        # Get predicted class and confidence
        predicted_idx = np.argmax(predictions)
        confidence = float(predictions[predicted_idx])
        
        # Map to emotion and level
        # Assuming model outputs 4 classes representing levels for ONE emotion
        # Adjust this based on your actual model output
        level = self.levels[predicted_idx]
        
        # For now, we'll need to determine which emotion from context
        # This is a placeholder - adjust based on your actual labels
        emotion = self.get_primary_emotion(predictions)
        
        # Create probabilities dict
        probabilities = {
            level_name.lower().replace(' ', '_'): float(prob)
            for level_name, prob in zip(self.levels, predictions)
        }
        
        return {
            'emotion': emotion,
            'level': level,
            'confidence': confidence,
            'probabilities': probabilities
        }
    
    def get_primary_emotion(self, predictions):
        """
        Determine primary emotion from predictions
        This is a placeholder - adjust based on your actual model structure
        """
        # If your model predicts levels for frustration only:
        return 'Frustration'
        
        # If your model has separate outputs for each emotion,
        # you'll need to modify this logic
    
    def should_intervene(self, emotion, level):
        """Check if intervention should be triggered"""
        # Check cooldown
        time_since_intervention = datetime.now() - self.last_intervention
        if time_since_intervention < timedelta(seconds=self.cooldown_period):
            return False
        
        # Check if emotion warrants intervention
        if emotion not in self.intervention_emotions:
            return False
        
        # Check if level is high enough
        if level not in ['High', 'Very High']:
            return False
        
        return True
    
    def get_current_state(self):
        """Get current emotion state"""
        if not self.current_emotion:
            return {
                'status': 'no_detection',
                'message': 'No emotion detected yet'
            }
        
        # Calculate cooldown remaining
        time_since_intervention = datetime.now() - self.last_intervention
        cooldown_remaining = max(0, self.cooldown_period - time_since_intervention.total_seconds())
        
        return {
            'emotion': self.current_emotion.lower(),
            'level': self.current_level.lower().replace(' ', '_'),
            'confidence': round(self.current_confidence, 3),
            'all_probabilities': self.current_probabilities,
            'should_intervene': self.should_intervene(self.current_emotion, self.current_level),
            'cooldown_remaining': int(cooldown_remaining),
            'last_detection': self.last_detection_time.isoformat() if self.last_detection_time else None,
            'timestamp': datetime.now().isoformat()
        }
    
    def get_history(self, limit=10):
        """Get recent detection history"""
        return list(self.detection_history)[-limit:]
    
    def get_statistics(self):
        """Get session statistics"""
        session_duration = (datetime.now() - self.session_start).total_seconds()
        
        # Calculate emotion distribution
        emotion_counts = {}
        for entry in self.detection_history:
            emotion = entry['emotion']
            emotion_counts[emotion] = emotion_counts.get(emotion, 0) + 1
        
        total_detections = len(self.detection_history)
        emotion_distribution = {}
        
        for emotion in self.emotions:
            count = emotion_counts.get(emotion.lower(), 0)
            percentage = (count / total_detections * 100) if total_detections > 0 else 0
            emotion_distribution[emotion.lower()] = {
                'count': count,
                'percentage': round(percentage, 2)
            }
        
        # Average confidence
        avg_confidence = np.mean([e['confidence'] for e in self.detection_history]) if self.detection_history else 0
        
        return {
            'session_duration': int(session_duration),
            'total_detections': total_detections,
            'interventions_triggered': self.intervention_count,
            'emotion_distribution': emotion_distribution,
            'average_confidence': round(avg_confidence, 3),
            'timestamp': datetime.now().isoformat()
        }
    
    def mark_intervention(self):
        """Mark that an intervention was shown"""
        self.last_intervention = datetime.now()
        self.intervention_count += 1
    
    def run(self):
        """Main detection loop"""
        print(f"Starting emotion detection (Camera {self.camera_id})...")
        print(f"Detection interval: {self.detection_interval}s")
        print(f"Cooldown period: {self.cooldown_period}s")
        
        # Open webcam
        cap = cv2.VideoCapture(self.camera_id)
        if not cap.isOpened():
            print("ERROR: Cannot open webcam")
            return
        
        self.is_running = True
        last_detection = time.time()
        
        try:
            while not self.stop_requested:
                ret, frame = cap.read()
                if not ret:
                    print("ERROR: Cannot read frame")
                    break
                
                # Detect and process face
                face = self.detect_and_crop_face(frame)
                face_preprocessed = self.preprocess_frame(face)
                
                # Add to buffer
                self.frame_buffer.append(face_preprocessed)
                
                # Check if it's time to make a prediction
                current_time = time.time()
                if current_time - last_detection >= self.detection_interval:
                    # Make prediction
                    result = self.predict_emotion()
                    
                    if result:
                        # Update current state
                        self.current_emotion = result['emotion']
                        self.current_level = result['level']
                        self.current_confidence = result['confidence']
                        self.current_probabilities = result['probabilities']
                        self.last_detection_time = datetime.now()
                        
                        # Add to history
                        history_entry = {
                            'emotion': self.current_emotion.lower(),
                            'level': self.current_level.lower().replace(' ', '_'),
                            'confidence': round(self.current_confidence, 3),
                            'timestamp': self.last_detection_time.isoformat()
                        }
                        self.detection_history.append(history_entry)
                        
                        print(f"[{self.last_detection_time.strftime('%H:%M:%S')}] "
                              f"{self.current_emotion}: {self.current_level} "
                              f"(conf: {self.current_confidence:.2f})")
                        
                        # Check for intervention
                        if self.should_intervene(self.current_emotion, self.current_level):
                            print(f">>> INTERVENTION RECOMMENDED: {self.current_emotion} - {self.current_level}")
                    
                    last_detection = current_time
                
                # Small delay to prevent CPU overuse
                time.sleep(0.1)
        
        except KeyboardInterrupt:
            print("\nStopping detection...")
        
        finally:
            cap.release()
            self.is_running = False
            print("Detection stopped")
    
    def stop(self):
        """Stop the detection service"""
        self.stop_requested = True
