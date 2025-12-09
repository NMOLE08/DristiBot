
import sys
import os

# Add current directory to sys.path
sys.path.append(os.getcwd())

try:
    from app.services.tts_service import tts_service
    print("SUCCESS: tts_service imported")
except ImportError as e:
    print(f"FAILURE: {e}")
except Exception as e:
    print(f"FAILURE (Other): {e}")
