"""
Real-time frustration detection using webcam
Displays predictions with bounding boxes and confidence bars
"""

import os
import sys
from pathlib import Path
import cv2
import numpy as np
from collections import deque
import tensorflow as tf
from tensorflow import keras
from mtcnn import MTCNN

sys.path.append(str(Path(__file__).parent.parent))
import config


class LiveFrustrationDetector:
    """Real-time frustration detection from webcam"""
    
    def __init__(self, model_path):
        print("🔧 Initializing Live Frustration Detector...")
        print(f"📦 Loading model from {model_path}...")
        self.model = keras.models.load_model(model_path)
        print("✓ Model loaded successfully")
        
        print("🔧 Initializing face detector...")
        self.face_detector = MTCNN()
        print("✓ Face detector ready")
        
        self.sequence_length = config.SEQUENCE_LENGTH
        self.frame_width = config.FRAME_WIDTH
        self.frame_height = config.FRAME_HEIGHT
        self.num_classes = config.NUM_CLASSES
        self.class_names = config.CLASS_NAMES
        self.confidence_threshold = config.CONFIDENCE_THRESHOLD
        self.frame_buffer = deque(maxlen=self.sequence_length)
        
        self.colors = [(255, 0, 0), (0, 255, 255), (0, 165, 255), (0, 0, 255)]
        
    def detect_face(self, frame):
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        detections = self.face_detector.detect_faces(rgb_frame)
        
        if not detections:
            return self._fallback_detect_face(frame)
        
        detection = max(detections, key=lambda x: x['box'][2] * x['box'][3])
        x, y, w, h = detection['box']
        x, y = max(0, x), max(0, y)
        w, h = min(w, frame.shape[1] - x), min(h, frame.shape[0] - y)
        
        face = frame[y:y+h, x:x+w]
        face_resized = cv2.resize(face, (self.frame_width, self.frame_height))
        
        return face_resized, (x, y, w, h)
    
    def _fallback_detect_face(self, frame):
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)
        
        if len(faces) == 0:
            resized = cv2.resize(frame, (self.frame_width, self.frame_height))
            return resized, (0, 0, frame.shape[1], frame.shape[0])
        
        x, y, w, h = max(faces, key=lambda f: f[2] * f[3])
        face = frame[y:y+h, x:x+w]
        face_resized = cv2.resize(face, (self.frame_width, self.frame_height))
        
        return face_resized, (x, y, w, h)
    
    def preprocess_frame(self, frame):
        return frame.astype(np.float32) / 255.0
    
    def predict(self):
        if len(self.frame_buffer) < self.sequence_length:
            return None, None
        
        sequence = np.array(list(self.frame_buffer))
        sequence = np.expand_dims(sequence, axis=0)
        predictions = self.model.predict(sequence, verbose=0)[0]
        predicted_class = np.argmax(predictions)
        
        return predicted_class, predictions
    
    def draw_overlay(self, frame, bbox, predicted_class, confidences):
        x, y, w, h = bbox
        
        if predicted_class is not None:
            color = self.colors[predicted_class]
            cv2.rectangle(frame, (x, y), (x + w, y + h), color, 3)
            
            label = f"{self.class_names[predicted_class]}"
            label_size, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.8, 2)
            cv2.rectangle(frame, (x, y - 35), (x + label_size[0] + 10, y), color, -1)
            cv2.putText(frame, label, (x + 5, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        
        if confidences is not None:
            self.draw_confidence_bars(frame, confidences)
        
        buffer_status = f"Buffer: {len(self.frame_buffer)}/{self.sequence_length}"
        cv2.putText(frame, buffer_status, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        return frame
    
    def draw_confidence_bars(self, frame, confidences):
        bar_width = 200
        bar_height = 20
        bar_x = frame.shape[1] - bar_width - 20
        bar_y_start = 50
        
        cv2.putText(frame, "Frustration Level", (bar_x, bar_y_start - 10), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        for i, (class_name, confidence) in enumerate(zip(self.class_names, confidences)):
            bar_y = bar_y_start + i * (bar_height + 10)
            cv2.rectangle(frame, (bar_x, bar_y), (bar_x + bar_width, bar_y + bar_height), (50, 50, 50), -1)
            
            conf_width = int(bar_width * confidence)
            cv2.rectangle(frame, (bar_x, bar_y), (bar_x + conf_width, bar_y + bar_height), self.colors[i], -1)
            cv2.rectangle(frame, (bar_x, bar_y), (bar_x + bar_width, bar_y + bar_height), (255, 255, 255), 2)
            
            label = f"{class_name}: {confidence*100:.1f}%"
            cv2.putText(frame, label, (bar_x - 150, bar_y + 15), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    
    def run(self, camera_id=0):
        print(f"\n🎥 Starting webcam (ID: {camera_id})...")
        print("Press 'q' to quit, 'r' to reset buffer\n")
        
        cap = cv2.VideoCapture(camera_id)
        if not cap.isOpened():
            print("❌ Cannot open webcam!")
            return
        
        print("✓ Webcam started. Running inference...")
        frame_count = 0
        
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    print("❌ Cannot read frame")
                    break
                
                face, bbox = self.detect_face(frame)
                face_preprocessed = self.preprocess_frame(face)
                self.frame_buffer.append(face_preprocessed)
                
                predicted_class, confidences = None, None
                if frame_count % 5 == 0:
                    predicted_class, confidences = self.predict()
                
                frame = self.draw_overlay(frame, bbox, predicted_class, confidences)
                cv2.imshow('Frustration Detection', frame)
                
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    break
                elif key == ord('r'):
                    self.frame_buffer.clear()
                    print("🔄 Buffer reset")
                
                frame_count += 1
                
        except KeyboardInterrupt:
            print("\n⚠️ Interrupted by user")
        finally:
            cap.release()
            cv2.destroyAllWindows()
            print("\n✓ Webcam closed")


def main():
    model_path = os.path.join(config.MODELS_DIR, 'best_model.h5')
    
    if not os.path.exists(model_path):
        print(f"❌ Model not found at {model_path}")
        print("Please train the model first using train.py")
        sys.exit(1)
    
    detector = LiveFrustrationDetector(model_path)
    detector.run(camera_id=0)


if __name__ == '__main__':
    main()
