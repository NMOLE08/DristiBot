"""
Flask Backend Bridge for Eye Tracking Alerts
Receives alerts from off_screen_alert.py and sends them to browser via SSE
"""
from flask import Flask, Response, request, jsonify
from flask_cors import CORS
import json
import time
from queue import Queue
from threading import Lock

app = Flask(__name__)
CORS(app)  # Enable CORS for local development

# Queue to store alerts for SSE
alert_queue = Queue()
clients = []
clients_lock = Lock()

@app.route('/events')
def events():
    """Server-Sent Events endpoint for browser to listen to"""
    def event_stream():
        """Generate SSE stream"""
        q = Queue()
        with clients_lock:
            clients.append(q)
        
        try:
            # Send initial connection confirmation
            yield f"data: {json.dumps({'type': 'connected', 'message': 'Alert system connected'})}\n\n"
            
            while True:
                # Wait for alerts
                alert = q.get()
                
                if alert is None:  # Shutdown signal
                    break
                
                # Send alert to client
                yield f"data: {json.dumps(alert)}\n\n"
        
        finally:
            with clients_lock:
                clients.remove(q)
    
    return Response(event_stream(), mimetype='text/event-stream')


@app.route('/alert', methods=['POST'])
def receive_alert():
    """Receive alert from off_screen_alert.py"""
    try:
        data = request.get_json()
        
        alert_type = data.get('type', 'off_screen')
        duration = data.get('duration', 0)
        timestamp = data.get('timestamp', time.time())
        
        # Create alert message
        alert = {
            'type': alert_type,
            'duration': duration,
            'timestamp': timestamp,
            'message': 'User looked away from screen'
        }
        
        print(f"[ALERT] {alert_type} - Duration: {duration:.1f}s")
        
        # Broadcast to all connected clients
        with clients_lock:
            for client_queue in clients:
                client_queue.put(alert)
        
        return jsonify({'success': True, 'message': 'Alert broadcast to clients'})
    
    except Exception as e:
        print(f"Error receiving alert: {e}")
        return jsonify({'success': False, 'error': str(e)}), 400


@app.route('/health')
def health():
    """Health check endpoint"""
    with clients_lock:
        client_count = len(clients)
    
    return jsonify({
        'status': 'running',
        'connected_clients': client_count
    })


@app.route('/')
def index():
    """Simple info page"""
    return """
    <h1>Eye Tracking Alert Backend</h1>
    <p>Server is running!</p>
    <ul>
        <li><strong>SSE Endpoint:</strong> <code>GET /events</code></li>
        <li><strong>Alert Endpoint:</strong> <code>POST /alert</code></li>
        <li><strong>Health Check:</strong> <code>GET /health</code></li>
    </ul>
    <p>Connected clients: <span id="clients">Loading...</span></p>
    <script>
        fetch('/health')
            .then(r => r.json())
            .then(data => {
                document.getElementById('clients').textContent = data.connected_clients;
            });
    </script>
    """


def run_server(host='localhost', port=5000):
    """Run Flask server"""
    print("="*60)
    print("Eye Tracking Alert Backend")
    print("="*60)
    print(f"Server running on http://{host}:{port}")
    print(f"SSE endpoint: http://{host}:{port}/events")
    print(f"Alert endpoint: http://{host}:{port}/alert")
    print("="*60)
    
    app.run(host=host, port=port, debug=False, threaded=True)


if __name__ == '__main__':
    run_server()
