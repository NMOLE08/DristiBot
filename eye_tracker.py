"""
3D Eye-Tracking System with MediaPipe Face Mesh
Implements iris-based gaze tracking with calibration and screen mapping
"""

import cv2
import mediapipe as mp
import numpy as np
import json
import os
import time
import sys
from typing import Optional, Tuple, List, Dict

# MediaPipe Face Mesh landmark indices
# Iris landmarks (with refine_landmarks=True)
LEFT_IRIS = [468, 469, 470, 471, 472]
RIGHT_IRIS = [473, 474, 475, 476, 477]

# Eye corner landmarks
LEFT_EYE_CORNERS = [33, 133]  # [outer, inner]
RIGHT_EYE_CORNERS = [362, 263]  # [inner, outer]


class GazeTracker:
    """Main class for 3D gaze tracking with calibration"""
    
    def __init__(self):
        # Initialize MediaPipe Face Mesh with optimized settings
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            max_num_faces=1,
            refine_landmarks=True,  # CRITICAL: Enables iris landmarks (MUST keep for gaze tracking)
            min_detection_confidence=0.3,  # Lowered from 0.5 for better performance
            min_tracking_confidence=0.3,   # Lowered from 0.5 for smoother tracking
            static_image_mode=False         # Use video mode for better performance
        )
        
        # Get screen dimensions
        self.screen_width = 1366  # Detected screen resolution
        self.screen_height = 768  # Detected screen resolution
        
        # Calibration data
        self.calibration_data = []
        self.calibration_model = None
        self.is_calibrated = False
        self.calibration_file = "calibration_data.json"
        
        # Smoothing filter (exponential moving average)
        self.smoothing_factor = 0.3
        self.prev_gaze_point = None
        
        # FPS tracking
        self.fps = 0
        self.prev_time = 0
        
        # Load existing calibration if available
        self.load_calibration()
    
    def extract_3d_coordinates(self, landmarks, indices: List[int], 
                              img_width: int, img_height: int) -> np.ndarray:
        """
        Extract 3D coordinates for specified landmark indices
        
        Args:
            landmarks: MediaPipe face landmarks
            indices: List of landmark indices to extract
            img_width: Image width for denormalization
            img_height: Image height for denormalization
            
        Returns:
            numpy array of shape (n, 3) with 3D coordinates
        """
        coords = []
        for idx in indices:
            landmark = landmarks.landmark[idx]
            # Convert normalized coordinates to pixel coordinates
            # MediaPipe provides (x, y, z) where z is depth relative to nose
            x = landmark.x * img_width
            y = landmark.y * img_height
            z = landmark.z * img_width  # Use width as reference for z
            coords.append([x, y, z])
        return np.array(coords)
    
    def calculate_gaze_angles(self, landmarks, img_width: int, img_height: int) -> Dict:
        """
        Calculate gaze pitch and yaw angles for both eyes
        
        Args:
            landmarks: MediaPipe face landmarks
            img_width: Image width
            img_height: Image height
            
        Returns:
            Dictionary with left and right eye angles
        """
        results = {}
        
        # Process left eye
        left_iris_coords = self.extract_3d_coordinates(landmarks, LEFT_IRIS, img_width, img_height)
        left_corners = self.extract_3d_coordinates(landmarks, LEFT_EYE_CORNERS, img_width, img_height)
        
        # Calculate iris center (average of 5 iris points)
        left_iris_center = np.mean(left_iris_coords, axis=0)
        
        # Calculate eye reference point (midpoint between corners)
        left_eye_ref = np.mean(left_corners, axis=0)
        
        # Gaze vector: from reference point to iris center
        left_gaze_vector = left_iris_center - left_eye_ref
        
        # Calculate angles
        left_pitch, left_yaw = self.vector_to_angles(left_gaze_vector)
        results['left'] = {'pitch': left_pitch, 'yaw': left_yaw}
        
        # Process right eye
        right_iris_coords = self.extract_3d_coordinates(landmarks, RIGHT_IRIS, img_width, img_height)
        right_corners = self.extract_3d_coordinates(landmarks, RIGHT_EYE_CORNERS, img_width, img_height)
        
        right_iris_center = np.mean(right_iris_coords, axis=0)
        right_eye_ref = np.mean(right_corners, axis=0)
        right_gaze_vector = right_iris_center - right_eye_ref
        
        right_pitch, right_yaw = self.vector_to_angles(right_gaze_vector)
        results['right'] = {'pitch': right_pitch, 'yaw': right_yaw}
        
        # Average angles from both eyes
        avg_pitch = (left_pitch + right_pitch) / 2
        avg_yaw = (left_yaw + right_yaw) / 2
        results['average'] = {'pitch': avg_pitch, 'yaw': avg_yaw}
        
        return results
    
    def vector_to_angles(self, vector: np.ndarray) -> Tuple[float, float]:
        """
        Convert 3D gaze vector to pitch and yaw angles
        
        Args:
            vector: 3D gaze vector [x, y, z]
            
        Returns:
            Tuple of (pitch, yaw) in degrees
        """
        # Normalize vector
        magnitude = np.linalg.norm(vector)
        if magnitude == 0:
            return 0.0, 0.0
        
        normalized = vector / magnitude
        
        # Pitch: vertical angle (up/down)
        # arcsin of y component
        pitch = np.arcsin(normalized[1])
        pitch_deg = np.degrees(pitch)
        
        # Yaw: horizontal angle (left/right)
        # arctan2 of x and z components
        yaw = np.arctan2(normalized[0], normalized[2])
        yaw_deg = np.degrees(yaw)
        
        return pitch_deg, yaw_deg
    
    def map_to_screen(self, pitch: float, yaw: float) -> Optional[Tuple[int, int]]:
        """
        Map gaze angles to screen coordinates using calibration
        
        Args:
            pitch: Pitch angle in degrees
            yaw: Yaw angle in degrees
            
        Returns:
            Tuple of (x, y) screen coordinates or None if not calibrated
        """
        if not self.is_calibrated or self.calibration_model is None:
            return None
        
        # Use polynomial regression model
        # Model trained during calibration: (pitch, yaw) -> (x, y)
        features = np.array([[pitch, yaw, pitch**2, yaw**2, pitch*yaw]])
        
        x = np.dot(features, self.calibration_model['x_coeffs'])
        y = np.dot(features, self.calibration_model['y_coeffs'])
        
        # Clamp to screen bounds
        x = np.clip(x, 0, self.screen_width - 1)
        y = np.clip(y, 0, self.screen_height - 1)
        
        # Apply smoothing filter
        if self.prev_gaze_point is not None:
            x = self.smoothing_factor * x + (1 - self.smoothing_factor) * self.prev_gaze_point[0]
            y = self.smoothing_factor * y + (1 - self.smoothing_factor) * self.prev_gaze_point[1]
        
        self.prev_gaze_point = (x, y)
        
        return (int(x), int(y))
    
    def start_calibration(self):
        """Initialize calibration process"""
        self.calibration_data = []
        self.is_calibrated = False
        print("\n=== CALIBRATION MODE ===")
        print("Look at each point as it appears and keep your eyes steady.")
        print("Press SPACE to record each point, or ESC to cancel.\n")
    
    def collect_calibration_point(self, screen_x: int, screen_y: int, 
                                   pitch: float, yaw: float):
        """
        Collect a calibration data point
        
        Args:
            screen_x: Known screen x coordinate
            screen_y: Known screen y coordinate
            pitch: Measured pitch angle
            yaw: Measured yaw angle
        """
        self.calibration_data.append({
            'screen_x': screen_x,
            'screen_y': screen_y,
            'pitch': pitch,
            'yaw': yaw
        })
        print(f"Calibration point {len(self.calibration_data)}/9 recorded: ({screen_x}, {screen_y})")
    
    def compute_calibration_model(self):
        """
        Compute polynomial regression model from calibration data
        Uses 2nd order polynomial: f(pitch, yaw) = a0 + a1*pitch + a2*yaw + a3*pitch^2 + a4*yaw^2 + a5*pitch*yaw
        """
        if len(self.calibration_data) < 9:
            print("ERROR: Need at least 9 calibration points!")
            return False
        
        # Prepare training data
        X = []  # Features: [1, pitch, yaw, pitch^2, yaw^2, pitch*yaw]
        y_screen_x = []
        y_screen_y = []
        
        for point in self.calibration_data:
            pitch = point['pitch']
            yaw = point['yaw']
            X.append([1, pitch, yaw, pitch**2, yaw**2, pitch*yaw])
            y_screen_x.append(point['screen_x'])
            y_screen_y.append(point['screen_y'])
        
        X = np.array(X)
        y_screen_x = np.array(y_screen_x)
        y_screen_y = np.array(y_screen_y)
        
        # Solve least squares: X * coeffs = y
        x_coeffs = np.linalg.lstsq(X, y_screen_x, rcond=None)[0]
        y_coeffs = np.linalg.lstsq(X, y_screen_y, rcond=None)[0]
        
        self.calibration_model = {
            'x_coeffs': x_coeffs.tolist(),
            'y_coeffs': y_coeffs.tolist()
        }
        
        self.is_calibrated = True
        print("\n[SUCCESS] Calibration complete!")
        self.save_calibration()
        return True
    
    def save_calibration(self):
        """Save calibration model to JSON file"""
        if self.calibration_model is None:
            return
        
        data = {
            'calibration_model': self.calibration_model,
            'screen_width': self.screen_width,
            'screen_height': self.screen_height,
            'timestamp': time.time()
        }
        
        with open(self.calibration_file, 'w') as f:
            json.dump(data, f, indent=2)
        print(f"Calibration saved to {self.calibration_file}")
    
    def load_calibration(self):
        """Load calibration model from JSON file"""
        if not os.path.exists(self.calibration_file):
            return
        
        try:
            with open(self.calibration_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            self.calibration_model = data['calibration_model']
            self.is_calibrated = True
            print(f"[OK] Loaded calibration from {self.calibration_file}")
        except Exception as e:
            print(f"Failed to load calibration: {e}")
    
    def update_fps(self):
        """Calculate and update FPS"""
        current_time = time.time()
        if self.prev_time > 0:
            self.fps = 1 / (current_time - self.prev_time)
        self.prev_time = current_time
    
    def draw_landmarks(self, image, landmarks, img_width: int, img_height: int):
        """Draw iris landmarks on the image for debugging"""
        # Draw left iris
        left_iris_coords = self.extract_3d_coordinates(landmarks, LEFT_IRIS, img_width, img_height)
        for coord in left_iris_coords:
            cv2.circle(image, (int(coord[0]), int(coord[1])), 2, (0, 255, 0), -1)
        
        # Draw right iris
        right_iris_coords = self.extract_3d_coordinates(landmarks, RIGHT_IRIS, img_width, img_height)
        for coord in right_iris_coords:
            cv2.circle(image, (int(coord[0]), int(coord[1])), 2, (0, 255, 0), -1)
        
        # Draw eye corners
        left_corners = self.extract_3d_coordinates(landmarks, LEFT_EYE_CORNERS, img_width, img_height)
        for coord in left_corners:
            cv2.circle(image, (int(coord[0]), int(coord[1])), 3, (255, 0, 0), -1)
        
        right_corners = self.extract_3d_coordinates(landmarks, RIGHT_EYE_CORNERS, img_width, img_height)
        for coord in right_corners:
            cv2.circle(image, (int(coord[0]), int(coord[1])), 3, (255, 0, 0), -1)


class GazeVisualizationWindow:
    """Fullscreen window to visualize gaze position"""
    
    def __init__(self, screen_width: int, screen_height: int):
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.window_name = 'Gaze Visualization'
        self.visible = False  # START DISABLED to prevent freeze
        
    def draw_gaze_cursor(self, gaze_point: Optional[Tuple[int, int]], is_calibrated: bool) -> np.ndarray:
        """Draw gaze cursor on fullscreen display"""
        # Create semi-transparent dark background
        display = np.zeros((self.screen_height, self.screen_width, 3), dtype=np.uint8)
        display[:] = (20, 20, 20)  # Dark gray background
        
        if gaze_point and is_calibrated:
            x, y = gaze_point
            
            # Draw outer glow circle
            cv2.circle(display, (x, y), 40, (0, 100, 255), 2)
            cv2.circle(display, (x, y), 35, (0, 150, 255), 1)
            
            # Draw main cursor circle (bright green)
            cv2.circle(display, (x, y), 25, (0, 255, 0), 3)
            cv2.circle(display, (x, y), 15, (0, 255, 100), -1)
            
            # Draw center dot
            cv2.circle(display, (x, y), 5, (255, 255, 255), -1)
            
            # Draw crosshair
            cv2.line(display, (x - 30, y), (x - 10, y), (0, 255, 0), 2)
            cv2.line(display, (x + 10, y), (x + 30, y), (0, 255, 0), 2)
            cv2.line(display, (x, y - 30), (x, y - 10), (0, 255, 0), 2)
            cv2.line(display, (x, y + 10), (x, y + 30), (0, 255, 0), 2)
            
            # Add coordinates text
            cv2.putText(display, f"Gaze: ({x}, {y})", (x + 50, y - 20),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        else:
            # Not calibrated message
            text = "System not calibrated" if not is_calibrated else "No face detected"
            text_size = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 1.5, 3)[0]
            text_x = (self.screen_width - text_size[0]) // 2
            text_y = self.screen_height // 2
            cv2.putText(display, text, (text_x, text_y),
                       cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 100, 255), 3)
            
            if not is_calibrated:
                hint = "Press 'c' to calibrate"
                hint_size = cv2.getTextSize(hint, cv2.FONT_HERSHEY_SIMPLEX, 1, 2)[0]
                hint_x = (self.screen_width - hint_size[0]) // 2
                cv2.putText(display, hint, (hint_x, text_y + 60),
                           cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 200, 255), 2)
        
        # Add status text in corner
        status = "CALIBRATED" if is_calibrated else "NOT CALIBRATED"
        color = (0, 255, 0) if is_calibrated else (0, 100, 255)
        cv2.putText(display, f"Status: {status}", (20, 40),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
        
        # Add controls help
        cv2.putText(display, "Controls: 'v' Toggle | 'c' Calibrate | 'q' Quit", 
                   (20, self.screen_height - 20),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (150, 150, 150), 2)
        
        return display
    
    def show(self, gaze_point: Optional[Tuple[int, int]], is_calibrated: bool):
        """Display the gaze visualization window"""
        if self.visible:
            # Ensure window is created
            cv2.namedWindow(self.window_name, cv2.WINDOW_NORMAL)
            display = self.draw_gaze_cursor(gaze_point, is_calibrated)
            cv2.imshow(self.window_name, display)
    
    def toggle_visibility(self):
        """Toggle window visibility"""
        self.visible = not self.visible
        if not self.visible:
            cv2.destroyWindow(self.window_name)


class CalibrationUI:
    """UI for displaying calibration points"""
    
    def __init__(self, screen_width: int, screen_height: int):
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.current_point = 0
        self.calibration_points = self.generate_calibration_grid()
        self.countdown = 0
        self.countdown_active = False
    
    def generate_calibration_grid(self) -> List[Tuple[int, int]]:
        """Generate 9-point calibration grid"""
        margin = 100  # Margin from screen edges
        points = []
        
        # Grid positions
        x_positions = [margin, self.screen_width // 2, self.screen_width - margin]
        y_positions = [margin, self.screen_height // 2, self.screen_height - margin]
        
        # Create 9 points in order: top-left to bottom-right
        for y in y_positions:
            for x in x_positions:
                points.append((x, y))
        
        return points
    
    def get_current_point(self) -> Optional[Tuple[int, int]]:
        """Get current calibration point coordinates"""
        if self.current_point >= len(self.calibration_points):
            return None
        return self.calibration_points[self.current_point]
    
    def next_point(self):
        """Move to next calibration point"""
        self.current_point += 1
        self.countdown = 0
        self.countdown_active = False
    
    def start_countdown(self, duration: int = 3):
        """Start countdown timer"""
        self.countdown = duration
        self.countdown_active = True
    
    def update_countdown(self, delta_time: float) -> bool:
        """Update countdown, returns True when countdown reaches 0"""
        if self.countdown_active and self.countdown > 0:
            self.countdown -= delta_time
            if self.countdown <= 0:
                self.countdown = 0
                self.countdown_active = False
                return True
        return False
    
    def is_complete(self) -> bool:
        """Check if calibration is complete"""
        return self.current_point >= len(self.calibration_points)
    
    def draw_calibration_target(self, image: np.ndarray, point: Tuple[int, int]):
        """Draw calibration target at specified point"""
        # Create full screen calibration display
        calibration_screen = np.zeros((self.screen_height, self.screen_width, 3), dtype=np.uint8)
        
        x, y = point
        
        # Draw target circle
        cv2.circle(calibration_screen, (x, y), 30, (0, 0, 255), 2)
        cv2.circle(calibration_screen, (x, y), 15, (0, 0, 255), -1)
        cv2.circle(calibration_screen, (x, y), 5, (255, 255, 255), -1)
        
        # Draw crosshair
        cv2.line(calibration_screen, (x - 40, y), (x + 40, y), (0, 0, 255), 1)
        cv2.line(calibration_screen, (x, y - 40), (x, y + 40), (0, 0, 255), 1)
        
        # Add instruction text
        text = f"Look at the target - Point {self.current_point + 1}/9"
        cv2.putText(calibration_screen, text, (self.screen_width // 2 - 200, 50),
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        
        # Show countdown if active
        if self.countdown_active and self.countdown > 0:
            countdown_text = f"Starting in {int(self.countdown) + 1}..."
            countdown_size = cv2.getTextSize(countdown_text, cv2.FONT_HERSHEY_SIMPLEX, 2, 4)[0]
            countdown_x = (self.screen_width - countdown_size[0]) // 2
            cv2.putText(calibration_screen, countdown_text, (countdown_x, self.screen_height // 2 + 100),
                       cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 255, 255), 4)
        elif not self.countdown_active and self.countdown == 0:
            # Show "hold steady" message during collection
            instruction = "Hold steady..."
            instr_size = cv2.getTextSize(instruction, cv2.FONT_HERSHEY_SIMPLEX, 1.5, 3)[0]
            instr_x = (self.screen_width - instr_size[0]) // 2
            cv2.putText(calibration_screen, instruction, (instr_x, self.screen_height // 2 + 100),
                       cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 0), 3)
        
        return calibration_screen


def main():
    """Main execution loop"""
    try:
        print("\n=== 3D Eye-Tracking System ===")
        print("Initializing tracker...")
        
        # Initialize tracker
        tracker = GazeTracker()
        print("[OK] Tracker initialized")
        
        # Initialize webcam with performance settings
        print("Opening webcam...")
        cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)  # DirectShow on Windows for better performance
        if not cap.isOpened():
            print("ERROR: Cannot open webcam!")
            print("Please check:")
            print("  1. Is your webcam connected?")
            print("  2. Is another application using the webcam?")
            print("  3. Do you have webcam permissions enabled?")
            input("\nPress Enter to exit...")
            return
        
        # Set camera properties for better performance
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        cap.set(cv2.CAP_PROP_FPS, 30)
        cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # Reduce buffer to minimize lag
        
        print("[OK] Webcam opened successfully")
        
        # Give webcam time to initialize
        time.sleep(0.5)
        
        # Pre-create windows with explicit properties
        print("Creating display windows...")
        cv2.namedWindow('Eye Tracking', cv2.WINDOW_NORMAL)
        cv2.setWindowProperty('Eye Tracking', cv2.WND_PROP_TOPMOST, 1)
        print("[OK] Windows created")
        
        # Initialize gaze visualization window
        gaze_viz = GazeVisualizationWindow(tracker.screen_width, tracker.screen_height)
        process_every_n_frames = 2  # Process every other frame
        # Calibration UI
        calibration_ui = None
        in_calibration = False
        collecting_samples = False
        calibration_samples = []
        countdown_start_time = 0
        calibration_window_created = False
        
        # Performance optimization: process every N frames
        frame_count = 0
        process_every_n_frames = 1  # Process MediaPipe every frame initially
        
        print("\nControls:")
        print("  'c' - Start calibration")
        print("  'v' - Toggle gaze visualization (currently OFF to prevent freeze)")
        print("  'q' - Quit")
        print(f"Calibration status: {'[OK] Calibrated' if tracker.is_calibrated else '[X] Not calibrated'}")
        
        # Auto-prompt for calibration if not calibrated
        if not tracker.is_calibrated:
            print("\n" + "="*50)
            print("CALIBRATION REQUIRED")
            print("="*50)
            print("The system needs to be calibrated before it can track your gaze.")
            print("This will take about 1 minute.")
            print("\nPress 'c' to start calibration now, or 'q' to quit.")
            print("="*50 + "\n")
        
        print("\nStarting main loop...\n")
        
        while True:
            frame_count += 1
            
            ret, frame = cap.read()
            if not ret:
                print("ERROR: Failed to read from webcam")
                break
            
            # Flip frame horizontally for mirror view
            frame = cv2.flip(frame, 1)
            img_height, img_width = frame.shape[:2]
            
            # Process with MediaPipe (skip frames for performance)
            results = None
            if frame_count % process_every_n_frames == 0:
                # Convert to RGB for MediaPipe
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                # Process with MediaPipe
                results = tracker.face_mesh.process(rgb_frame)
            
            if results.multi_face_landmarks:
                landmarks = results.multi_face_landmarks[0]
                
                # === GAZE CALCULATION (Suspect #1) ===
                gaze_data = None
                avg_pitch = 0
                avg_yaw = 0
                if DEBUG_ENABLE_GAZE_CALC:
                    try:
                        # Calculate gaze angles
                        gaze_data = tracker.calculate_gaze_angles(landmarks, img_width, img_height)
                        avg_pitch = gaze_data['average']['pitch']
                        avg_yaw = gaze_data['average']['yaw']
                    except Exception as e:
                        print(f"\nGAZE CALC ERROR: {e}")
                        gaze_data = None
                
                # === DRAW LANDMARKS (Suspect #2) ===
                if DEBUG_ENABLE_DRAW_LANDMARKS and gaze_data:
                    try:
                        tracker.draw_landmarks(frame, landmarks, img_width, img_height)
                    except Exception as e:
                        print(f"\nDRAW ERROR: {e}")
                
                # === TEXT OVERLAY (Suspect #3) ===
                if DEBUG_ENABLE_TEXT_OVERLAY and gaze_data:
                    info_y = 30
                    cv2.putText(frame, f"Left Eye - Pitch: {gaze_data['left']['pitch']:.2f}deg, Yaw: {gaze_data['left']['yaw']:.2f}deg",
                               (10, info_y), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
                    info_y += 25
                    cv2.putText(frame, f"Right Eye - Pitch: {gaze_data['right']['pitch']:.2f}deg, Yaw: {gaze_data['right']['yaw']:.2f}deg",
                               (10, info_y), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
                    info_y += 25
                else:
                    info_y = 30
                
                # === CONSOLE OUTPUT (Suspect #4) ===
                if DEBUG_ENABLE_CONSOLE_OUTPUT and gaze_data:
                    console_output = f"Left Eye - Pitch: {gaze_data['left']['pitch']:6.2f}°, Yaw: {gaze_data['left']['yaw']:6.2f}° | " \
                                    f"Right Eye - Pitch: {gaze_data['right']['pitch']:6.2f}°, Yaw: {gaze_data['right']['yaw']:6.2f}°"
                else:
                    console_output = "Face detected (debug output disabled)"
                
                # === SCREEN MAPPING (Suspect #5) ===
                gaze_point = None
                if tracker.is_calibrated and DEBUG_ENABLE_SCREEN_MAPPING and gaze_data:
                    try:
                        gaze_point = tracker.map_to_screen(avg_pitch, avg_yaw)
                        if gaze_point and DEBUG_ENABLE_TEXT_OVERLAY:
                            cv2.putText(frame, f"Gaze Point: ({gaze_point[0]}, {gaze_point[1]})",
                                       (10, info_y), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)
                        if gaze_point and DEBUG_ENABLE_CONSOLE_OUTPUT:
                            console_output += f" | Gaze Point: ({gaze_point[0]:4d}, {gaze_point[1]:4d})"
                    except Exception as e:
                        print(f"\nMAP ERROR: {e}")
                
                # Print with carriage return to overwrite same line and flush immediately
                if DEBUG_ENABLE_CONSOLE_OUTPUT:
                    print(f"\r{console_output}", end='', flush=True)
                
                # Show gaze visualization (only when not in calibration AND enabled)
                if not in_calibration and gaze_viz.visible:
                    gaze_viz.show(gaze_point, tracker.is_calibrated)
                
                # Calibration mode
                if in_calibration and calibration_ui:
                    current_target = calibration_ui.get_current_point()
                    
                    if current_target is not None:
                        # Update countdown
                        if calibration_ui.countdown_active:
                            current_time = time.time()
                            if countdown_start_time > 0:
                                delta_time = current_time - countdown_start_time
                                countdown_start_time = current_time
                                
                                if calibration_ui.update_countdown(delta_time):
                                    # Countdown finished, start collecting
                                    collecting_samples = True
                                    calibration_samples = []
                                    print("Collecting samples... keep your eyes steady!")
                        
                        # Collect samples for current point
                        if collecting_samples and not calibration_ui.countdown_active:
                            calibration_samples.append({'pitch': avg_pitch, 'yaw': avg_yaw})
                            
                            # After 60 samples (~2 seconds at 30fps)
                            if len(calibration_samples) >= 60:
                                # Average the samples
                                avg_sample_pitch = np.mean([s['pitch'] for s in calibration_samples])
                                avg_sample_yaw = np.mean([s['yaw'] for s in calibration_samples])
                                
                                # Record calibration point
                                tracker.collect_calibration_point(
                                    current_target[0], current_target[1],
                                    avg_sample_pitch, avg_sample_yaw
                                )
                                
                                # Move to next point
                                calibration_ui.next_point()
                                collecting_samples = False
                                calibration_samples = []
                                
                                # Auto-start countdown for next point if available
                                if not calibration_ui.is_complete():
                                    calibration_ui.start_countdown(3)
                                    countdown_start_time = time.time()
                        
                        # Show calibration target
                        if not calibration_ui.is_complete():
                            calibration_display = calibration_ui.draw_calibration_target(frame, current_target)
                            cv2.imshow('Calibration', calibration_display)
                    else:
                        # Calibration complete
                        print("\n")  # New line after calibration
                        tracker.compute_calibration_model()
                        in_calibration = False
                        calibration_window_created = False
                        cv2.destroyWindow('Calibration')
                
                sys.stdout.flush()  # Ensure output is flushed
            else:
                # No face detected, still show gaze viz with message if enabled
                if not in_calibration and gaze_viz.visible:
                    gaze_viz.show(None, tracker.is_calibrated)
            
            # Update FPS
            tracker.update_fps()
            cv2.putText(frame, f"FPS: {tracker.fps:.1f}", (img_width - 120, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            
            # Display
            cv2.imshow('Eye Tracking', frame)
            
            # Handle keyboard input (increase wait time for better responsiveness)
            key = cv2.waitKey(10) & 0xFF  # 10ms instead of 1ms for better event processing
            
            if key == ord('q'):
                break
            elif key == ord('c') and not in_calibration:
                # Start calibration
                print("\n")  # New line before calibration starts
                tracker.start_calibration()
                calibration_ui = CalibrationUI(tracker.screen_width, tracker.screen_height)
                in_calibration = True
                collecting_samples = False
                calibration_samples = []
                # Create calibration window once
                cv2.namedWindow('Calibration', cv2.WINDOW_NORMAL)
                calibration_window_created = True
                # Auto-start countdown for first point
                calibration_ui.start_countdown(3)
                countdown_start_time = time.time()
            elif key == ord('v'):
                # Toggle gaze visualization
                gaze_viz.toggle_visibility()
                status = "ON" if gaze_viz.visible else "OFF"
                print(f"\nGaze visualization: {status}")
    
        # Cleanup
        cap.release()
        cv2.destroyAllWindows()
        print("\nEye-tracking system closed.")
        
    except Exception as e:
        print("\n" + "="*60)
        print("ERROR: An unexpected error occurred!")
        print("="*60)
        print(f"Error type: {type(e).__name__}")
        print(f"Error message: {str(e)}")
        print("\nFull error details:")
        import traceback
        traceback.print_exc()
        print("="*60)
        
        # Keep window open to show error
        print("\nPress Enter to exit...")
        input()
        
        # Try to cleanup if possible
        try:
            if 'cap' in locals():
                cap.release()
            cv2.destroyAllWindows()
        except:
            pass


if __name__ == "__main__":
    main()
