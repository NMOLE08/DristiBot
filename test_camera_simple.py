"""
Simple test to check if the issue is with webcam or OpenCV window handling
This minimal version will help isolate the problem
"""
import cv2
import time

print("Testing webcam and window...")
print("This should show a simple webcam feed without MediaPipe.")
print("If this freezes, the problem is with your webcam or OpenCV installation.")
print("If this works, the problem is with MediaPipe processing.")

cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("ERROR: Cannot open webcam!")
    exit()

print("Webcam opened successfully")
print("Press 'q' to quit")

# Set camera properties for better performance
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
cap.set(cv2.CAP_PROP_FPS, 30)

cv2.namedWindow('Simple Test', cv2.WINDOW_NORMAL)

frame_count = 0
start_time = time.time()

while True:
    ret, frame = cap.read()
    
    if not ret:
        print("ERROR: Failed to read frame")
        break
    
    frame_count += 1
    elapsed = time.time() - start_time
    
    if elapsed > 0:
        fps = frame_count / elapsed
        cv2.putText(frame, f"FPS: {fps:.1f}", (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    
    cv2.putText(frame, "If you can see this, camera works!", (10, 70),
               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
    
    cv2.imshow('Simple Test', frame)
    
    key = cv2.waitKey(1) & 0xFF
    if key == ord('q'):
        print("\nQuitting...")
        break
    
    # Print status every 30 frames
    if frame_count % 30 == 0:
        print(f"Frame {frame_count}, FPS: {fps:.1f}")

cap.release()
cv2.destroyAllWindows()
print("Test completed successfully!")
