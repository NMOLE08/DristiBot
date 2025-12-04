"""
Off-Screen Alert System
Monitors eye tracking and triggers alert when user looks away for >20 seconds
"""
import cv2
import mediapipe as mp
import numpy as np
import json
import time
import os
from datetime import datetime

# Import the tracker class
import sys
sys.path.append(os.path.dirname(__file__))
import requests

# Iris and eye landmark indices
LEFT_IRIS = [468, 469, 470, 471, 472]
RIGHT_IRIS = [473, 474, 475, 476, 477]
LEFT_EYE_CORNERS = [33, 133]
RIGHT_EYE_CORNERS = [362, 263]


class SimpleGazeTracker:
    """Simplified gaze tracker for alert system"""
    
    def __init__(self):
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.3,
            min_tracking_confidence=0.3
        )
        
        self.screen_width = 1366
        self.screen_height = 768
        self.calibration_model = None
        self.is_calibrated = False
        self.calibration_file = "calibration_simple.json"
        self.load_calibration()
    
    def extract_landmarks(self, landmarks, indices, img_width, img_height):
        coords = []
        for idx in indices:
            lm = landmarks.landmark[idx]
            coords.append([lm.x * img_width, lm.y * img_height, lm.z * img_width])
        return np.array(coords)
    
    def calculate_gaze_angles(self, landmarks, img_width, img_height):
        left_iris = self.extract_landmarks(landmarks, LEFT_IRIS, img_width, img_height)
        left_corners = self.extract_landmarks(landmarks, LEFT_EYE_CORNERS, img_width, img_height)
        left_iris_center = np.mean(left_iris, axis=0)
        left_eye_ref = np.mean(left_corners, axis=0)
        left_gaze = left_iris_center - left_eye_ref
        
        right_iris = self.extract_landmarks(landmarks, RIGHT_IRIS, img_width, img_height)
        right_corners = self.extract_landmarks(landmarks, RIGHT_EYE_CORNERS, img_width, img_height)
        right_iris_center = np.mean(right_iris, axis=0)
        right_eye_ref = np.mean(right_corners, axis=0)
        right_gaze = right_iris_center - right_eye_ref
        
        avg_gaze = (left_gaze + right_gaze) / 2
        magnitude = np.linalg.norm(avg_gaze)
        if magnitude == 0:
            return 0.0, 0.0
        
        normalized = avg_gaze / magnitude
        pitch = np.degrees(np.arcsin(normalized[1]))
        yaw = np.degrees(np.arctan2(normalized[0], normalized[2]))
        
        return pitch, yaw
    
    def map_to_screen(self, pitch, yaw):
        if not self.is_calibrated or self.calibration_model is None:
            return None
        
        features = np.array([[1, pitch, yaw, pitch**2, yaw**2, pitch*yaw]])
        x = np.dot(features, self.calibration_model['x_coeffs'])
        y = np.dot(features, self.calibration_model['y_coeffs'])
        
        return int(x), int(y)
    
    def is_looking_at_screen(self, pitch, yaw, gaze_point=None):
        if gaze_point:
            x, y = gaze_point
            margin = 250
            
            if -margin <= x <= self.screen_width + margin and -margin <= y <= self.screen_height + margin:
                return True, "On-screen"
            
            if x < -margin or x > self.screen_width + margin:
                return False, "Looking left/right of screen"
            if y < -margin or y > self.screen_height + margin:
                return False, "Looking above/below screen"
        
        if abs(pitch) > 40 or abs(yaw) > 50:
            return False, "Looking away (extreme angle)"
        
        return True, "On-screen"
    
    def load_calibration(self):
        if not os.path.exists(self.calibration_file):
            return False
        
        try:
            with open(self.calibration_file, 'r') as f:
                data = json.load(f)
            self.calibration_model = data['calibration_model']
            self.is_calibrated = True
            print(f"OK - Loaded calibration from {self.calibration_file}")
            return True
        except Exception as e:
            print(f"Failed to load calibration: {e}")
            return False


class OffScreenAlertSystem:
    """Tracks off-screen time and triggers alerts"""
    
    def __init__(self, alert_threshold_seconds=20):
        self.alert_threshold = alert_threshold_seconds
        self.off_screen_start_time = None
        self.total_off_screen_time = 0
        self.alert_triggered = False
        self.alert_count = 0
        self.session_start = datetime.now()
        
        # Log file
        self.log_file = "off_screen_alerts.log"
        self.init_log()
    
    def init_log(self):
        """Initialize log file"""
        with open(self.log_file, 'a') as f:
            f.write(f"\n{'='*60}\n")
            f.write(f"Session started: {self.session_start.strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Alert threshold: {self.alert_threshold} seconds\n")
            f.write(f"{'='*60}\n")
    
    def update(self, is_on_screen):
        """Update state based on current on-screen status"""
        current_time = time.time()
        
        if not is_on_screen:
            # User is off-screen
            if self.off_screen_start_time is None:
                # Just started looking away
                self.off_screen_start_time = current_time
                self.alert_triggered = False
            
            # Calculate how long they've been off-screen
            off_screen_duration = current_time - self.off_screen_start_time
            
            # Check if threshold exceeded and alert not yet triggered
            if off_screen_duration >= self.alert_threshold and not self.alert_triggered:
                self.trigger_alert(off_screen_duration)
                self.alert_triggered = True
            
            return off_screen_duration
        
        else:
            # User is back on screen
            if self.off_screen_start_time is not None:
                # Was off-screen, now back
                duration = current_time - self.off_screen_start_time
                self.total_off_screen_time += duration
                self.log_off_screen_event(duration)
                
                # Reset
                self.off_screen_start_time = None
                self.alert_triggered = False
            
            return 0
    
    def trigger_alert(self, duration):
        """Trigger alert when threshold exceeded"""
        self.alert_count += 1
        timestamp = datetime.now().strftime('%H:%M:%S')
        
        print(f"\n{'!'*60}")
        print(f"⚠️  ALERT #{self.alert_count}: User off-screen for {duration:.1f} seconds!")
        print(f"   Time: {timestamp}")
        print(f"{'!'*60}\n")
        
        # Log alert
        with open(self.log_file, 'a') as f:
            f.write(f"[{timestamp}] ALERT #{self.alert_count}: Off-screen for {duration:.1f}s\n")
        
        # Send alert to Flask backend for ADHD frontend
        try:
            response = requests.post(
                'http://localhost:5000/alert',
                json={
                    'type': 'off_screen',
                    'duration': duration,
                    'timestamp': datetime.now().isoformat(),
                    'alert_count': self.alert_count
                },
                timeout=1
            )
            if response.status_code == 200:
                print(f"✓ Alert sent to ADHD frontend")
        except requests.exceptions.RequestException as e:
            # Backend not running or unavailable - not critical
            pass
    
    def log_off_screen_event(self, duration):
        """Log when user returns to screen"""
        timestamp = datetime.now().strftime('%H:%M:%S')
        with open(self.log_file, 'a') as f:
            f.write(f"[{timestamp}] Off-screen event: {duration:.1f}s\n")
    
    def get_stats(self):
        """Get session statistics"""
        session_duration = (datetime.now() - self.session_start).total_seconds()
        on_screen_time = session_duration - self.total_off_screen_time
        
        return {
            'session_duration': session_duration,
            'total_off_screen': self.total_off_screen_time,
            'total_on_screen': on_screen_time,
            'off_screen_percent': (self.total_off_screen_time / session_duration * 100) if session_duration > 0 else 0,
            'alert_count': self.alert_count
        }


def main():
    """Main loop with alert system"""
    print("=== Off-Screen Alert System ===")
    print("Initializing...")
    
    # Initialize tracker
    tracker = SimpleGazeTracker()
    
    if not tracker.is_calibrated:
        print("\n⚠️  WARNING: System not calibrated!")
        print("Please run 'python eye_tracker_new.py' and calibrate first (press 'c')")
        print("Then run this script again.\n")
        input("Press Enter to exit...")
        return
    
    # Initialize alert system
    alert_system = OffScreenAlertSystem(alert_threshold_seconds=20)
    
    # Initialize webcam
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    if not cap.isOpened():
        print("ERROR: Cannot open webcam")
        return
    
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
    
    print("✓ Ready!")
    print(f"\nAlert threshold: 20 seconds")
    print(f"Log file: {alert_system.log_file}")
    print("\nControls:")
    print("  'q' - Quit and show stats")
    print("  No window - runs in background\n")
    
    cv2.namedWindow('Off-Screen Monitor', cv2.WINDOW_NORMAL)
    frame_count = 0
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame = cv2.flip(frame, 1)
            img_h, img_w = frame.shape[:2]
            frame_count += 1
            
            # Process every other frame
            gaze_point = None
            is_on_screen = True
            off_screen_time = 0
            
            if frame_count % 2 == 0:
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                results = tracker.face_mesh.process(rgb_frame)
                
                if results.multi_face_landmarks:
                    landmarks = results.multi_face_landmarks[0]
                    pitch, yaw = tracker.calculate_gaze_angles(landmarks, img_w, img_h)
                    
                    if tracker.is_calibrated:
                        gaze_point = tracker.map_to_screen(pitch, yaw)
                        if gaze_point:
                            is_on_screen, reason = tracker.is_looking_at_screen(pitch, yaw, gaze_point)
                    else:
                        is_on_screen, reason = tracker.is_looking_at_screen(pitch, yaw)
                    
                    # Update alert system
                    off_screen_time = alert_system.update(is_on_screen)
            
            # Visual feedback
            if not is_on_screen and off_screen_time > 0:
                # Red warning
                cv2.rectangle(frame, (0, 0), (img_w, 100), (0, 0, 150), -1)
                cv2.putText(frame, f"OFF-SCREEN: {off_screen_time:.1f}s", (20, 40),
                           cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 255), 3)
                
                # Countdown to alert
                time_to_alert = alert_system.alert_threshold - off_screen_time
                if time_to_alert > 0 and not alert_system.alert_triggered:
                    cv2.putText(frame, f"Alert in: {time_to_alert:.1f}s", (20, 80),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 150, 255), 2)
                elif alert_system.alert_triggered:
                    cv2.putText(frame, "!!! ALERT TRIGGERED !!!", (20, 80),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
            else:
                # Green - on screen
                cv2.rectangle(frame, (0, 0), (img_w, 60), (0, 100, 0), -1)
                cv2.putText(frame, "ON-SCREEN", (20, 40),
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            
            # Session stats
            stats = alert_system.get_stats()
            cv2.putText(frame, f"Alerts: {stats['alert_count']}", (img_w - 200, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            cv2.putText(frame, f"Off-screen: {stats['off_screen_percent']:.1f}%", (img_w - 200, 60),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            cv2.imshow('Off-Screen Monitor', frame)
            
            key = cv2.waitKey(10) & 0xFF
            if key == ord('q'):
                break
    
    except KeyboardInterrupt:
        print("\nStopped by user")
    finally:
        # Show final stats
        stats = alert_system.get_stats()
        print("\n" + "="*60)
        print("SESSION STATISTICS")
        print("="*60)
        print(f"Session duration: {stats['session_duration']:.1f} seconds ({stats['session_duration']/60:.1f} minutes)")
        print(f"On-screen time:   {stats['total_on_screen']:.1f} seconds")
        print(f"Off-screen time:  {stats['total_off_screen']:.1f} seconds ({stats['off_screen_percent']:.1f}%)")
        print(f"Total alerts:     {stats['alert_count']}")
        print(f"\nLog saved to: {alert_system.log_file}")
        print("="*60)
        
        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
