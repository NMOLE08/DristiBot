"""
Minimal Eye Tracker - Diagnostic Version
This version progressively enables features to find the exact cause of freeze
"""
import cv2
import mediapipe as mp
import numpy as np
import time

print("=== MINIMAL EYE TRACKER - DIAGNOSTIC MODE ===")
print("This version will help isolate the freeze cause")
print("Press 'q' to quit\n")

# Initialize MediaPipe
print("Initializing MediaPipe...")
mp_face_mesh = mp.solutions.face_mesh
face_mesh = mp_face_mesh.FaceMesh(
    max_num_faces=1,
    refine_landmarks=True,
    min_detection_confidence=0.3,
    min_tracking_confidence=0.3
)
print("[OK] MediaPipe initialized\n")

# Initialize webcam
print("Opening webcam...")
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
if not cap.isOpened():
    print("ERROR: Cannot open webcam!")
    exit()

cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
print("[OK] Webcam opened\n")

# Create window
cv2.namedWindow('Minimal Test', cv2.WINDOW_NORMAL)

# Diagnostic flags - enable one at a time
ENABLE_FACE_DETECTION = True      # Step 1: Basic face detection
ENABLE_GAZE_CALCULATION = False   # Step 2: Calculate gaze angles
ENABLE_LANDMARK_DRAWING = False   # Step 3: Draw landmarks
ENABLE_CONSOLE_OUTPUT = False     # Step 4: Console printing

print("Current configuration:")
print(f"  Face Detection: {'ON' if ENABLE_FACE_DETECTION else 'OFF'}")
print(f"  Gaze Calculation: {'ON' if ENABLE_GAZE_CALCULATION else 'OFF'}")
print(f"  Landmark Drawing: {'ON' if ENABLE_LANDMARK_DRAWING else 'OFF'}")
print(f"  Console Output: {'ON' if ENABLE_CONSOLE_OUTPUT else 'OFF'}")
print("\nStarting...\n")

frame_count = 0
start_time = time.time()

try:
    while True:
        frame_count += 1
        
        # Read frame
        ret, frame = cap.read()
        if not ret:
            print("ERROR: Failed to read frame")
            break
        
        frame = cv2.flip(frame, 1)
        img_height, img_width = frame.shape[:2]
        
        # Status display
        status_text = f"Frame: {frame_count}"
        cv2.putText(frame, status_text, (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        if ENABLE_FACE_DETECTION and (frame_count % 2 == 0):
            # Convert to RGB
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # CRITICAL: This is where it might freeze - let's time it
            detection_start = time.time()
            results = face_mesh.process(rgb_frame)
            detection_time = (time.time() - detection_start) * 1000
            
            if results.multi_face_landmarks:
                cv2.putText(frame, "FACE DETECTED", (10, 60),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                
                landmarks = results.multi_face_landmarks[0]
                
                # Test gaze calculation
                if ENABLE_GAZE_CALCULATION:
                    try:
                        # Extract iris landmarks
                        LEFT_IRIS = [468, 469, 470, 471, 472]
                        coords = []
                        for idx in LEFT_IRIS:
                            lm = landmarks.landmark[idx]
                            coords.append([lm.x * img_width, lm.y * img_height, lm.z * img_width])
                        iris_center = np.mean(coords, axis=0)
                        
                        cv2.putText(frame, f"Iris: ({iris_center[0]:.0f}, {iris_center[1]:.0f})", 
                                   (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 1)
                    except Exception as e:
                        cv2.putText(frame, f"Gaze Error: {str(e)[:30]}", 
                                   (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1)
                
                # Test landmark drawing
                if ENABLE_LANDMARK_DRAWING:
                    try:
                        for idx in [468, 469, 470, 471, 472]:
                            lm = landmarks.landmark[idx]
                            x, y = int(lm.x * img_width), int(lm.y * img_height)
                            cv2.circle(frame, (x, y), 2, (0, 255, 0), -1)
                    except Exception as e:
                        print(f"Drawing error: {e}")
                
                if ENABLE_CONSOLE_OUTPUT:
                    print(f"\rFrame {frame_count} - Detection: {detection_time:.1f}ms", end='', flush=True)
            else:
                cv2.putText(frame, "No face", (10, 60),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 100, 255), 2)
        
        # Calculate FPS
        elapsed = time.time() - start_time
        if elapsed > 0:
            fps = frame_count / elapsed
            cv2.putText(frame, f"FPS: {fps:.1f}", (img_width - 120, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        # Display - THIS MIGHT BE THE ISSUE
        try:
            cv2.imshow('Minimal Test', frame)
        except Exception as e:
            print(f"\nERROR in cv2.imshow: {e}")
            break
        
        # Process events - CRITICAL
        key = cv2.waitKey(10) & 0xFF
        if key == ord('q'):
            print("\nQuitting...")
            break
        
        # Progress indicator
        if frame_count % 30 == 0:
            print(f"\n[OK] Processed {frame_count} frames, FPS: {fps:.1f}")

except Exception as e:
    print(f"\n\n!!! EXCEPTION OCCURRED !!!")
    print(f"Error type: {type(e).__name__}")
    print(f"Error message: {str(e)}")
    import traceback
    traceback.print_exc()

finally:
    cap.release()
    cv2.destroyAllWindows()
    print("\nTest completed")
