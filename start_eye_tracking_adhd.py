"""
Unified Launcher for Eye Tracking + ADHD Integration
Runs Flask backend and eye tracker alert system together
"""
import multiprocessing
import sys
import time
import os

def run_flask_backend():
    """Run Flask backend server"""
    print("[LAUNCHER] Starting Flask backend...")
    try:
        from alert_backend import run_server
        run_server()
    except Exception as e:
        print(f"[LAUNCHER] Flask backend error: {e}")
        sys.exit(1)


def run_eye_tracker():
    """Run eye tracker alert system"""
    print("[LAUNCHER] Starting eye tracker alert system...")
    time.sleep(2)  # Give Flask time to start
    
    try:
        # Import and run the main function from off_screen_alert
        import off_screen_alert
        off_screen_alert.main()
    except Exception as e:
        print(f"[LAUNCHER] Eye tracker error: {e}")
        sys.exit(1)


def main():
    """Main launcher"""
    print("="*70)
    print(" Eye Tracking + ADHD Integration Launcher")
    print("="*70)
    print()
    print("This will start:")
    print("  1. Flask backend (http://localhost:5000)")
    print("  2. Eye tracker off-screen alert system")
    print()
    print("Then open: d:/eye-tracking/ADHD/ADHD.html in your browser")
    print()
    print("="*70)
    print()
    
    # Check if calibration exists
    if not os.path.exists('calibration_simple.json'):
        print("⚠️  WARNING: Calibration file not found!")
        print("Please run 'python eye_tracker_new.py' and calibrate first (press 'c')")
        print()
        response = input("Continue anyway? (y/n): ")
        if response.lower() != 'y':
            print("Exiting...")
            return
        print()
    
    # Create processes
    flask_process = multiprocessing.Process(target=run_flask_backend, name="FlaskBackend")
    tracker_process = multiprocessing.Process(target=run_eye_tracker, name="EyeTracker")
    
    try:
        # Start processes
        flask_process.start()
        tracker_process.start()
        
        print("[LAUNCHER] All systems started!")
        print("[LAUNCHER] Press Ctrl+C to stop all processes")
        print()
        
        # Wait for processes
        flask_process.join()
        tracker_process.join()
    
    except KeyboardInterrupt:
        print("\n[LAUNCHER] Shutting down...")
        
        # Terminate processes
        if flask_process.is_alive():
            flask_process.terminate()
            flask_process.join(timeout=2)
        
        if tracker_process.is_alive():
            tracker_process.terminate()
            tracker_process.join(timeout=2)
        
        print("[LAUNCHER] Shutdown complete")
    
    except Exception as e:
        print(f"[LAUNCHER] Error: {e}")
        
        # Clean up
        if flask_process.is_alive():
            flask_process.terminate()
        if tracker_process.is_alive():
            tracker_process.terminate()


if __name__ == "__main__":
    # Required for Windows multiprocessing
    multiprocessing.freeze_support()
    main()
