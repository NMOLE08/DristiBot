"""
REST API Server for Emotion Detection
Designed for ADHD learning support - detects user emotional state and triggers interventions
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
import threading
import time
from datetime import datetime, timedelta
import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))
import config

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend access

# Import emotion service
from emotion_service import EmotionDetectionService

# Global service instance
emotion_service = None
service_thread = None


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'emotion-detection',
        'timestamp': datetime.now().isoformat()
    })


@app.route('/api/emotion/current', methods=['GET'])
def get_current_emotion():
    """
    Get current emotion state
    
    Returns:
        {
            "emotion": "frustration",  # or "boredom", "confusion", "engagement"
            "level": "high",            # very_low, low, high, very_high
            "confidence": 0.87,
            "all_probabilities": {
                "very_low": 0.05,
                "low": 0.08,
                "high": 0.87,
                "very_high": 0.00
            },
            "should_intervene": true,   # Based on cooldown period
            "cooldown_remaining": 0,    # Seconds until next intervention allowed
            "timestamp": "2025-12-04T20:53:52"
        }
    """
    if not emotion_service or not emotion_service.is_running:
        return jsonify({
            'error': 'Emotion detection service not running',
            'status': 'inactive'
        }), 503
    
    state = emotion_service.get_current_state()
    return jsonify(state)


@app.route('/api/emotion/history', methods=['GET'])
def get_emotion_history():
    """
    Get emotion detection history
    
    Query params:
        limit: Number of recent entries (default: 10, max: 100)
    
    Returns:
        {
            "history": [
                {
                    "emotion": "frustration",
                    "level": "high",
                    "confidence": 0.87,
                    "timestamp": "2025-12-04T20:53:52"
                },
                ...
            ],
            "count": 10
        }
    """
    if not emotion_service:
        return jsonify({'error': 'Service not initialized'}), 503
    
    limit = min(int(request.args.get('limit', 10)), 100)
    history = emotion_service.get_history(limit)
    
    return jsonify({
        'history': history,
        'count': len(history)
    })


@app.route('/api/emotion/stats', methods=['GET'])
def get_statistics():
    """
    Get emotion statistics for current session
    
    Returns:
        {
            "session_duration": 1200,  # seconds
            "total_detections": 240,
            "interventions_triggered": 5,
            "emotion_distribution": {
                "boredom": {"count": 45, "percentage": 18.75},
                "confusion": {"count": 30, "percentage": 12.5},
                "engagement": {"count": 150, "percentage": 62.5},
                "frustration": {"count": 15, "percentage": 6.25}
            },
            "average_confidence": 0.78,
            "timestamp": "2025-12-04T20:53:52"
        }
    """
    if not emotion_service:
        return jsonify({'error': 'Service not initialized'}), 503
    
    stats = emotion_service.get_statistics()
    return jsonify(stats)


@app.route('/api/emotion/start', methods=['POST'])
def start_detection():
    """Start emotion detection service"""
    global emotion_service, service_thread
    
    if emotion_service and emotion_service.is_running:
        return jsonify({
            'message': 'Service already running',
            'status': 'running'
        })
    
    try:
        # Get camera ID from request (default: 0)
        camera_id = request.json.get('camera_id', 0) if request.json else 0
        
        # Initialize service
        emotion_service = EmotionDetectionService(
            camera_id=camera_id,
            detection_interval=5,      # 5 seconds
            cooldown_period=180        # 3 minutes
        )
        
        # Start in background thread
        service_thread = threading.Thread(target=emotion_service.run, daemon=True)
        service_thread.start()
        
        return jsonify({
            'message': 'Emotion detection service started',
            'status': 'running',
            'config': {
                'camera_id': camera_id,
                'detection_interval': 5,
                'cooldown_period': 180
            }
        })
        
    except Exception as e:
        return jsonify({
            'error': f'Failed to start service: {str(e)}',
            'status': 'failed'
        }), 500


@app.route('/api/emotion/stop', methods=['POST'])
def stop_detection():
    """Stop emotion detection service"""
    global emotion_service
    
    if not emotion_service:
        return jsonify({
            'message': 'Service not running',
            'status': 'stopped'
        })
    
    try:
        emotion_service.stop()
        return jsonify({
            'message': 'Emotion detection service stopped',
            'status': 'stopped'
        })
    except Exception as e:
        return jsonify({
            'error': f'Failed to stop service: {str(e)}'
        }), 500


@app.route('/api/emotion/intervene', methods=['POST'])
def manual_intervention():
    """
    Mark that an intervention was shown (resets cooldown)
    Frontend calls this after showing a pop-up
    """
    if not emotion_service:
        return jsonify({'error': 'Service not initialized'}), 503
    
    emotion_service.mark_intervention()
    
    return jsonify({
        'message': 'Intervention marked, cooldown reset',
        'cooldown_until': emotion_service.last_intervention + timedelta(seconds=180)
    })


@app.route('/api/config', methods=['GET'])
def get_config():
    """Get current configuration"""
    return jsonify({
        'detection_interval': 5,
        'cooldown_period': 180,
        'model_path': str(Path(config.MODELS_DIR) / 'best_model.h5'),
        'num_classes': config.NUM_CLASSES,
        'class_names': config.CLASS_NAMES,
        'sequence_length': config.SEQUENCE_LENGTH
    })


def main():
    """Run the API server"""
    print("="*60)
    print("Emotion Detection API Server")
    print("For ADHD Learning Support System")
    print("="*60)
    print("\nEndpoints:")
    print("  GET  /api/health              - Health check")
    print("  GET  /api/emotion/current     - Get current emotion")
    print("  GET  /api/emotion/history     - Get emotion history")
    print("  GET  /api/emotion/stats       - Get session statistics")
    print("  POST /api/emotion/start       - Start detection")
    print("  POST /api/emotion/stop        - Stop detection")
    print("  POST /api/emotion/intervene   - Mark intervention")
    print("  GET  /api/config              - Get configuration")
    print("\nStarting server on http://localhost:5000")
    print("="*60)
    
    # Run Flask app
    app.run(host='0.0.0.0', port=5000, debug=False)


if __name__ == '__main__':
    main()
