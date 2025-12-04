"""
Clean Eye Tracker - Built from scratch
Features: MediaPipe face detection, iris-based gaze tracking, calibration, screen mapping
Performance-optimized, single window, reliable
"""
import cv2
import mediapipe as mp
import numpy as np
import json
import time
import os

# Iris and eye landmark indices
LEFT_IRIS = [468, 469, 470, 471, 472]
RIGHT_IRIS = [473, 474, 475, 476, 477]
LEFT_EYE_CORNERS = [33, 133]
RIGHT_EYE_CORNERS = [362, 263]


class SimpleGazeTracker:
    """Streamlined gaze tracker with calibration"""
    
    def __init__(self):
        # MediaPipe setup
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.3,
            min_tracking_confidence=0.3
        )
        
        # Screen dimensions
        self.screen_width = 1366
        self.screen_height = 768
        
        # Calibration
        self.calibration_model = None
        self.is_calibrated = False
        self.calibration_file = "calibration_simple.json"
        self.load_calibration()
        
    def extract_landmarks(self, landmarks, indices, img_width, img_height):
        """Extract 3D coordinates for landmark indices"""
        coords = []
        for idx in indices:
            lm = landmarks.landmark[idx]
            coords.append([lm.x * img_width, lm.y * img_height, lm.z * img_width])
        return np.array(coords)
    
    def calculate_gaze_angles(self, landmarks, img_width, img_height):
        """Calculate gaze pitch and yaw from iris position"""
        # Left eye
        left_iris = self.extract_landmarks(landmarks, LEFT_IRIS, img_width, img_height)
        left_corners = self.extract_landmarks(landmarks, LEFT_EYE_CORNERS, img_width, img_height)
        left_iris_center = np.mean(left_iris, axis=0)
        left_eye_ref = np.mean(left_corners, axis=0)
        left_gaze = left_iris_center - left_eye_ref
        
        # Right eye
        right_iris = self.extract_landmarks(landmarks, RIGHT_IRIS, img_width, img_height)
        right_corners = self.extract_landmarks(landmarks, RIGHT_EYE_CORNERS, img_width, img_height)
        right_iris_center = np.mean(right_iris, axis=0)
        right_eye_ref = np.mean(right_corners, axis=0)
        right_gaze = right_iris_center - right_eye_ref
        
        # Average gaze vector
        avg_gaze = (left_gaze + right_gaze) / 2
        
        # Convert to angles
        magnitude = np.linalg.norm(avg_gaze)
        if magnitude == 0:
            return 0.0, 0.0
        
        normalized = avg_gaze / magnitude
        pitch = np.degrees(np.arcsin(normalized[1]))
        yaw = np.degrees(np.arctan2(normalized[0], normalized[2]))
        
        return pitch, yaw
    
    def map_to_screen(self, pitch, yaw):
        """Map gaze angles to screen coordinates"""
        if not self.is_calibrated or self.calibration_model is None:
            return None
        
        # Polynomial features
        features = np.array([[1, pitch, yaw, pitch**2, yaw**2, pitch*yaw]])
        
        x = np.dot(features, self.calibration_model['x_coeffs'])
        y = np.dot(features, self.calibration_model['y_coeffs'])
        
        # Don't clip - allow gaze to go outside screen for off-screen detection
        # x = np.clip(x, 0, self.screen_width - 1)
        # y = np.clip(y, 0, self.screen_height - 1)
        
        return int(x), int(y)
    
    def is_looking_at_screen(self, pitch, yaw, gaze_point=None):
        """Detect if user is looking at screen or away"""
        # If calibrated and we have a gaze point, prioritize that
        if gaze_point:
            x, y = gaze_point
            margin = 250  # Allow generous margin outside screen
            
            # If gaze point is within bounds, user IS looking at screen
            # regardless of angles (angles can be misleading)
            if -margin <= x <= self.screen_width + margin and -margin <= y <= self.screen_height + margin:
                return True, "On-screen"
            
            # Gaze point is way outside screen
            if x < -margin or x > self.screen_width + margin:
                return False, "Looking left/right of screen"
            if y < -margin or y > self.screen_height + margin:
                return False, "Looking above/below screen"
        
        # No gaze point available, use angle-based detection
        # Only for extreme cases when not calibrated
        if abs(pitch) > 40 or abs(yaw) > 50:
            return False, "Looking away (extreme angle)"
        
        return True, "On-screen"
    
    def save_calibration(self, calibration_data):
        """Compute and save calibration model from collected points"""
        if len(calibration_data) < 9:
            print("ERROR: Need at least 9 calibration points")
            return False
        
        # Prepare data
        X = []
        y_x = []
        y_y = []
        
        for point in calibration_data:
            pitch, yaw = point['pitch'], point['yaw']
            X.append([1, pitch, yaw, pitch**2, yaw**2, pitch*yaw])
            y_x.append(point['screen_x'])
            y_y.append(point['screen_y'])
        
        X = np.array(X)
        y_x = np.array(y_x)
        y_y = np.array(y_y)
        
        # Least squares regression
        x_coeffs = np.linalg.lstsq(X, y_x, rcond=None)[0]
        y_coeffs = np.linalg.lstsq(X, y_y, rcond=None)[0]
        
        self.calibration_model = {
            'x_coeffs': x_coeffs.tolist(),
            'y_coeffs': y_coeffs.tolist()
        }
        
        # Save to file
        data = {
            'calibration_model': self.calibration_model,
            'screen_width': self.screen_width,
            'screen_height': self.screen_height,
            'timestamp': time.time()
        }
        
        with open(self.calibration_file, 'w') as f:
            json.dump(data, f, indent=2)
        
        self.is_calibrated = True
        print("\n✓ Calibration saved successfully!")
        return True
    
    def load_calibration(self):
        """Load existing calibration"""
        if not os.path.exists(self.calibration_file):
            return False
        
        try:
            with open(self.calibration_file, 'r') as f:
                data = json.load(f)
            
            self.calibration_model = data['calibration_model']
            self.is_calibrated = True
            print(f"✓ Loaded calibration from {self.calibration_file}")
            return True
        except Exception as e:
            print(f"Failed to load calibration: {e}")
            return False


def run_calibration(tracker, cap):
    """Run calibration process"""
    print("\n=== CALIBRATION MODE ===")
    print("Look at each point and press SPACE when ready")
    print("Press ESC to cancel\n")
    
    # 9-point grid
    margin = 100
    x_positions = [margin, tracker.screen_width // 2, tracker.screen_width - margin]
    y_positions = [margin, tracker.screen_height // 2, tracker.screen_height - margin]
    
    calibration_points = []
    for y in y_positions:
        for x in x_positions:
            calibration_points.append((x, y))
    
    calibration_data = []
    current_point = 0
    collecting = False
    samples = []
    
    while current_point < len(calibration_points):
        ret, frame = cap.read()
        if not ret:
            break
        
        frame = cv2.flip(frame, 1)
        img_h, img_w = frame.shape[:2]
        
        # Create calibration screen
        calib_screen = np.zeros((tracker.screen_height, tracker.screen_width, 3), dtype=np.uint8)
        
        # Draw target
        target_x, target_y = calibration_points[current_point]
        cv2.circle(calib_screen, (target_x, target_y), 30, (0, 0, 255), 2)
        cv2.circle(calib_screen, (target_x, target_y), 15, (0, 0, 255), -1)
        cv2.circle(calib_screen, (target_x, target_y), 5, (255, 255, 255), -1)
        
        # Instructions
        text = f"Point {current_point + 1}/9 - Look at target, press SPACE"
        cv2.putText(calib_screen, text, (tracker.screen_width // 2 - 300, 50),
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        
        if collecting:
            cv2.putText(calib_screen, "Collecting... hold steady", 
                       (tracker.screen_width // 2 - 200, tracker.screen_height - 50),
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        
        # Process face
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = tracker.face_mesh.process(rgb_frame)
        
        if results.multi_face_landmarks and collecting:
            landmarks = results.multi_face_landmarks[0]
            pitch, yaw = tracker.calculate_gaze_angles(landmarks, img_w, img_h)
            samples.append({'pitch': pitch, 'yaw': yaw})
            
            if len(samples) >= 30:  # Collect 30 samples
                avg_pitch = np.mean([s['pitch'] for s in samples])
                avg_yaw = np.mean([s['yaw'] for s in samples])
                
                calibration_data.append({
                    'screen_x': target_x,
                    'screen_y': target_y,
                    'pitch': avg_pitch,
                    'yaw': avg_yaw
                })
                
                print(f"✓ Point {current_point + 1}/9 recorded")
                current_point += 1
                collecting = False
                samples = []
        
        cv2.imshow('Calibration', calib_screen)
        
        key = cv2.waitKey(1) & 0xFF
        if key == ord(' ') and not collecting:
            collecting = True
            samples = []
        elif key == 27:  # ESC
            print("Calibration cancelled")
            cv2.destroyWindow('Calibration')
            return False
    
    # Compute calibration model
    success = tracker.save_calibration(calibration_data)
    cv2.destroyWindow('Calibration')
    return success


def main():
    """Main loop"""
    print("=== Simple Eye Tracker ===")
    print("Initializing...")
    
    # Initialize
    tracker = SimpleGazeTracker()
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    
    if not cap.isOpened():
        print("ERROR: Cannot open webcam")
        return
    
    # Camera settings
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
    
    print("✓ Ready!\n")
    print("Controls:")
    print("  'c' - Calibrate")
    print("  'v' - Toggle gaze visualization")
    print("  'q' - Quit")
    print(f"Status: {'Calibrated' if tracker.is_calibrated else 'Not calibrated'}\n")
    
    cv2.namedWindow('Eye Tracker', cv2.WINDOW_NORMAL)
    
    # Gaze visualization window (optional)
    show_gaze_viz = False
    gaze_window_created = False
    
    frame_count = 0
    last_gaze_point = None
    is_on_screen = True
    off_screen_reason = ""
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame = cv2.flip(frame, 1)
            img_h, img_w = frame.shape[:2]
            
            frame_count += 1
            
            # Process every other frame
            if frame_count % 2 == 0:
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                results = tracker.face_mesh.process(rgb_frame)
                
                if results.multi_face_landmarks:
                    landmarks = results.multi_face_landmarks[0]
                    
                    # Calculate gaze
                    pitch, yaw = tracker.calculate_gaze_angles(landmarks, img_w, img_h)
                    
                    # Display gaze angles
                    cv2.putText(frame, f"Pitch: {pitch:.1f}deg  Yaw: {yaw:.1f}deg",
                               (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                    
                    # Map to screen if calibrated
                    if tracker.is_calibrated:
                        gaze_point = tracker.map_to_screen(pitch, yaw)
                        if gaze_point:
                            last_gaze_point = gaze_point
                            
                            # Check if looking at screen
                            is_on_screen, off_screen_reason = tracker.is_looking_at_screen(pitch, yaw, gaze_point)
                            
                            cv2.putText(frame, f"Screen: ({gaze_point[0]}, {gaze_point[1]})",
                                       (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
                            
                            # Draw gaze indicator on webcam
                            cv2.circle(frame, (img_w // 2, img_h // 2), 5, (0, 255, 0), -1)
                    else:
                        # Not calibrated, check only angles
                        is_on_screen, off_screen_reason = tracker.is_looking_at_screen(pitch, yaw)
                    
                    # Draw iris points
                    for idx in LEFT_IRIS + RIGHT_IRIS:
                        lm = landmarks.landmark[idx]
                        x, y = int(lm.x * img_w), int(lm.y * img_h)
                        cv2.circle(frame, (x, y), 1, (0, 255, 0), -1)
            
            # Status display
            status = "CALIBRATED" if tracker.is_calibrated else "NOT CALIBRATED"
            color = (0, 255, 0) if tracker.is_calibrated else (0, 100, 255)
            cv2.putText(frame, status, (10, img_h - 40),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
            
            # Off-screen detection indicator
            if tracker.is_calibrated:
                if not is_on_screen:
                    # Show big warning when looking away
                    cv2.rectangle(frame, (0, 0), (img_w, 80), (0, 0, 100), -1)
                    cv2.putText(frame, "LOOKING AWAY FROM SCREEN", (10, 30),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
                    cv2.putText(frame, off_screen_reason, (10, 60),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 100, 255), 2)
                else:
                    cv2.putText(frame, "Looking at screen", (10, img_h - 10),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
            
            # Show gaze visualization if enabled
            if show_gaze_viz and tracker.is_calibrated:
                if not gaze_window_created:
                    cv2.namedWindow('Gaze Visualization', cv2.WINDOW_NORMAL)
                    gaze_window_created = True
                
                # Create visualization canvas
                viz_canvas = np.zeros((tracker.screen_height, tracker.screen_width, 3), dtype=np.uint8)
                viz_canvas[:] = (30, 30, 30)  # Dark background
                
                # Draw grid for reference
                for i in range(0, tracker.screen_width, 100):
                    cv2.line(viz_canvas, (i, 0), (i, tracker.screen_height), (50, 50, 50), 1)
                for i in range(0, tracker.screen_height, 100):
                    cv2.line(viz_canvas, (0, i), (tracker.screen_width, i), (50, 50, 50), 1)
                
                # Draw gaze cursor
                if last_gaze_point:
                    x, y = last_gaze_point
                    
                    # Only draw if within reasonable bounds (for visualization)
                    viz_margin = 500  # Don't draw if too far outside
                    if -viz_margin <= x <= tracker.screen_width + viz_margin and -viz_margin <= y <= tracker.screen_height + viz_margin:
                        # Change color based on on-screen status
                        cursor_color = (0, 255, 0) if is_on_screen else (0, 0, 255)
                        glow_color = (0, 200, 255) if is_on_screen else (0, 0, 200)
                        
                        # Outer glow
                        cv2.circle(viz_canvas, (x, y), 40, glow_color, 2)
                        cv2.circle(viz_canvas, (x, y), 30, glow_color, 2)
                        # Main cursor
                        cv2.circle(viz_canvas, (x, y), 20, cursor_color, 3)
                        cv2.circle(viz_canvas, (x, y), 10, cursor_color, -1)
                        # Center dot
                        cv2.circle(viz_canvas, (x, y), 3, (255, 255, 255), -1)
                        # Crosshair
                        cv2.line(viz_canvas, (x-25, y), (x-15, y), cursor_color, 2)
                        cv2.line(viz_canvas, (x+15, y), (x+25, y), cursor_color, 2)
                        cv2.line(viz_canvas, (x, y-25), (x, y-15), cursor_color, 2)
                        cv2.line(viz_canvas, (x, y+15), (x, y+25), cursor_color, 2)
                        # Coordinates
                        cv2.putText(viz_canvas, f"Gaze: ({x}, {y})", (x+35, y-10),
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
                        
                        # Off-screen warning on viz window
                        if not is_on_screen:
                            cv2.rectangle(viz_canvas, (0, tracker.screen_height - 100), 
                                         (500, tracker.screen_height), (0, 0, 100), -1)
                            cv2.putText(viz_canvas, "⚠ LOOKING AWAY", (20, tracker.screen_height - 60),
                                       cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 255), 3)
                            cv2.putText(viz_canvas, off_screen_reason, (20, tracker.screen_height - 20),
                                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 100, 255), 2)
                else:
                    # No gaze point
                    text = "Looking..."
                    cv2.putText(viz_canvas, text, (tracker.screen_width//2-80, tracker.screen_height//2),
                               cv2.FONT_HERSHEY_SIMPLEX, 1.5, (100, 100, 100), 2)
                
                # Status
                cv2.putText(viz_canvas, "GAZE VISUALIZATION - Press 'v' to hide",
                           (20, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (200, 200, 200), 2)
                
                cv2.imshow('Gaze Visualization', viz_canvas)
            elif gaze_window_created and not show_gaze_viz:
                cv2.destroyWindow('Gaze Visualization')
                gaze_window_created = False
            
            cv2.imshow('Eye Tracker', frame)
            
            # Handle input
            key = cv2.waitKey(10) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('c'):
                if run_calibration(tracker, cap):
                    print("\nCalibration complete! Resuming tracking...\n")
            elif key == ord('v'):
                show_gaze_viz = not show_gaze_viz
                status = "ON" if show_gaze_viz else "OFF"
                print(f"Gaze visualization: {status}")
    
    except KeyboardInterrupt:
        print("\nStopped by user")
    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
    finally:
        cap.release()
        cv2.destroyAllWindows()
        print("Closed")


if __name__ == "__main__":
    main()
