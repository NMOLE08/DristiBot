# REST API Documentation
## Emotion Detection API for ADHD Learning Support

### Base URL
```
http://localhost:5000/api
```

---

## Endpoints

### 1. Health Check
**GET** `/health`

Check if the API server is running.

**Response:**
```json
{
  "status": "healthy",
  "service": "emotion-detection",
  "timestamp": "2025-12-04T20:53:52"
}
```

---

### 2. Start Detection
**POST** `/emotion/start`

Start the background emotion detection service.

**Request Body (optional):**
```json
{
  "camera_id": 0
}
```

**Response:**
```json
{
  "message": "Emotion detection service started",
  "status": "running",
  "config": {
    "camera_id": 0,
    "detection_interval": 5,
    "cooldown_period": 180
  }
}
```

---

### 3. Get Current Emotion
**GET** `/emotion/current`

Get the user's current emotional state.

**Response:**
```json
{
  "emotion": "frustration",
  "level": "high",
  "confidence": 0.87,
  "all_probabilities": {
    "very_low": 0.05,
    "low": 0.08,
    "high": 0.87,
    "very_high": 0.00
  },
  "should_intervene": true,
  "cooldown_remaining": 0,
  "last_detection": "2025-12-04T20:53:52",
  "timestamp": "2025-12-04T20:53:52"
}
```

**Fields:**
- `emotion`: One of "boredom", "confusion", "engagement", "frustration"
- `level`: One of "very_low", "low", "high", "very_high"
- `confidence`: Model confidence (0-1)
- `should_intervene`: Boolean - whether to show pop-up (respects cooldown)
- `cooldown_remaining`: Seconds until next intervention allowed

---

### 4. Get Emotion History
**GET** `/emotion/history?limit=10`

Get recent emotion detection history.

**Query Parameters:**
- `limit` (optional): Number of entries (default: 10, max: 100)

**Response:**
```json
{
  "history": [
    {
      "emotion": "engagement",
      "level": "high",
      "confidence": 0.92,
      "timestamp": "2025-12-04T20:53:47"
    },
    {
      "emotion": "frustration",
      "level": "low",
      "confidence": 0.76,
      "timestamp": "2025-12-04T20:53:42"
    }
  ],
  "count": 2
}
```

---

### 5. Get Statistics
**GET** `/emotion/stats`

Get session statistics.

**Response:**
```json
{
  "session_duration": 1200,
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
```

---

### 6. Mark Inter vention
**POST** `/emotion/intervene`

Call this after showing a pop-up to reset the cooldown period.

**Response:**
```json
{
  "message": "Intervention marked, cooldown reset",
  "cooldown_until": "2025-12-04T21:56:52"
}
```

**Important:** Call this endpoint after displaying a pop-up to the user to prevent showing too many interventions.

---

### 7. Stop Detection
**POST** `/emotion/stop`

Stop the background emotion detection service.

**Response:**
```json
{
  "message": "Emotion detection service stopped",
  "status": "stopped"
}
```

---

### 8. Get Configuration
**GET** `/config`

Get current system configuration.

**Response:**
```json
{
  "detection_interval": 5,
  "cooldown_period": 180,
  "model_path": "E:\\emotions\\models\\best_model.h5",
  "num_classes": 4,
  "class_names": ["Very Low", "Low", "High", "Very High"],
  "sequence_length": 15
}
```

---

## Frontend Integration Examples

### JavaScript (Vanilla)

```javascript
// Start detection when page loads
async function startEmotionDetection() {
  const response = await fetch('http://localhost:5000/api/emotion/start', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'}
  });
  const data = await response.json();
  console.log('Detection started:', data);
}

// Poll every 5 seconds
setInterval(async () => {
  const response = await fetch('http://localhost:5000/api/emotion/current');
  const data = await response.json();
  
  if (data.should_intervene) {
    showComfortPopup(data.emotion, data.level);
    
    // Mark intervention
    await fetch('http://localhost:5000/api/emotion/intervene', {
      method: 'POST'
    });
  }
}, 5000);

function showComfortPopup(emotion, level) {
  // Your AI model generates personalized message based on emotion
  alert(`Detected ${emotion} (${level}). Let's make this more interesting!`);
}
```

### React Hook

```javascript
import { useState, useEffect } from 'react';

function useEmotionDetection() {
  const [emotionState, setEmotionState] = useState(null);
  
  useEffect(() => {
    // Start detection
    fetch('http://localhost:5000/api/emotion/start', { method: 'POST' });
    
    // Poll every 5 seconds
    const interval = setInterval(async () => {
      const res = await fetch('http://localhost:5000/api/emotion/current');
      const data = await res.json();
      setEmotionState(data);
      
      if (data.should_intervene) {
        // Trigger your AI comfort system
        handleIntervention(data);
      }
    }, 5000);
    
    return () => clearInterval(interval);
  }, []);
  
  const handleIntervention = async (data) => {
    // Show pop-up with AI-generated message
    // Then mark intervention
    await fetch('http://localhost:5000/api/emotion/intervene', {
      method: 'POST'
    });
  };
  
  return emotionState;
}
```

---

## Running the Server

```bash
# Terminal 1: Start the API server
python src/api_server.py

# The server will run on http://localhost:5000
```

---

## Testing

```bash
# Test health
curl http://localhost:5000/api/health

# Start detection
curl -X POST http://localhost:5000/api/emotion/start

# Get current emotion
curl http://localhost:5000/api/emotion/current

# Get statistics
curl http://localhost:5000/api/emotion/stats
```

---

## Notes

- **5-second detection**: Emotion is detected every 5 seconds
- **3-minute cooldown**: After showing a pop-up, wait 3 minutes before next intervention
- **Immediate response**: `should_intervene` flag tells you right away if you should show pop-up
- **All emotions**: Detects boredom, confusion, engagement, and frustration
- **Intervention triggers**: Only negative emotions (boredom, confusion, frustration) at high/very-high levels trigger interventions
