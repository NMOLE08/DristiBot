# 3D Eye-Tracking System (DristiBot)

Real-time eye-tracking system using MediaPipe Face Mesh for iris detection, 3D gaze vector calculation, and calibrated screen coordinate mapping with ADHD learning integration.

## ✨ Features

### Eye Tracking Core
- ✅ **MediaPipe Face Mesh Integration**: Refined iris landmark tracking (points 468-477)
- ✅ **3D Gaze Mathematics**: Calculates pitch/yaw angles from iris positions
- ✅ **9-Point Calibration**: Maps gaze angles to screen coordinates
- ✅ **Screen Coordinate Mapping**: Polynomial regression for accurate tracking
- ✅ **Gaze Visualization**: Real-time cursor showing where you're looking
- ✅ **Off-Screen Detection**: Detects when user looks away from screen

### ADHD Learning Integration
- 🎯 **Smart Refocus Alerts**: Popup appears after 20 seconds of looking away
- 🔄 **Real-Time Monitoring**: Server-Sent Events (SSE) for instant alerts
- 🎨 **Seamless Integration**: Matches ADHD page design with blue theme
- 📊 **Background Processing**: Non-intrusive alert system

---

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Calibrate Eye Tracker (First Time Only)
```bash
python eye_tracker_new.py
```
- Press `c` to calibrate (9-point grid)
- Press `q` to quit after calibration

### 3. Run ADHD Integration
```bash
python start_eye_tracking_adhd.py
```

### 4. Open ADHD Learning Page
Open in your browser (not Live Server):
```
file:///d:/eye-tracking/Frontend/Html/ADHD.html
```

---

## How It Works

### System Architecture

```
┌─────────────────────┐
│  Eye Tracker        │
│  (off_screen_alert) │
└──────────┬──────────┘
           │ Detects 20+ sec off-screen
           ↓
┌─────────────────────┐
│  Flask Backend      │
│  (alert_backend)    │
└──────────┬──────────┘
           │ Server-Sent Events (SSE)
           ↓
┌─────────────────────┐
│  ADHD Frontend      │
│  (Browser)          │
└─────────────────────┘
     Shows refocus popup
```

### What Happens
1. **Eye tracker** monitors your gaze continuously
2. **When you look away >20 seconds**, alert triggers
3. **Flask backend** receives alert via HTTP POST
4. **Browser** receives alert via Server-Sent Events
5. **Refocus popup** appears with motivational message
6. **Popup auto-dismisses** after 5 seconds

---

## File Structure

```
d:/eye-tracking/
├── Frontend/
│   ├── Html/
│   │   └── ADHD.html          # Learning page with eye tracking
│   ├── Css/
│   │   └── ADHD.css           # Styles (includes refocus popup)
│   ├── JS/
│   │   └── ADHD.js            # Logic (includes SSE listener)
│   └── assests/               # Images, audio files
│
├── Eye Tracker Core Files
│   ├── eye_tracker_new.py     # Main eye tracker (stable version)
│   ├── eye_tracker.py         # Original (legacy - has issues)
│   └── eye_tracker_minimal.py # Minimal test version
│
├── ADHD Integration Files
│   ├── start_eye_tracking_adhd.py  # Launcher (starts all)
│   ├── alert_backend.py            # Flask SSE server
│   └── off_screen_alert.py         # Alert detector
│
├── Documentation
│   ├── README.md                   # This file
│   ├── INTEGRATION_GUIDE.md        # Integration setup
│   ├── GAZE_VIZ_GUIDE.md          # Gaze visualization
│   ├── OFF_SCREEN_DETECTION.md    # Off-screen detection
│   └── OFF_SCREEN_ALERT_GUIDE.md  # Alert system guide
│
├── Configuration
│   ├── requirements.txt            # Python dependencies
│   ├── calibration_simple.json     # Calibration data
│   └── off_screen_alerts.log       # Alert history
```

---

## Controls

### Eye Tracker (`eye_tracker_new.py`)
- `c` - Start calibration (9-point grid)
- `v` - Toggle gaze visualization window
- `q` - Quit

### ADHD Integration (`start_eye_tracking_adhd.py`)
- **Ctrl+C** - Stop all processes
- Runs automatically in background

---

## Requirements

- **Python**: 3.8+
- **Webcam**: Built-in or external
- **Browser**: Chrome, Firefox, Edge (not IE)
- **Dependencies**: See `requirements.txt`
  - mediapipe>=0.10.0
  - opencv-python>=4.8.0
  - numpy>=1.24.0
  - flask>=2.3.0
  - flask-cors>=4.0.0
  - requests>=2.31.0

---

## Troubleshooting

### Page Keeps Refreshing
- **Don't use Live Server** extension
- Use `file://` URL directly, not `http://localhost:5500/`
- Open: `file:///d:/eye-tracking/Frontend/Html/ADHD.html`

### Eye Tracker Not Connecting
- Check if calibration exists: `calibration_simple.json`
- Run `python eye_tracker_new.py` and press `c` to calibrate first
- Restart `python start_eye_tracking_adhd.py`

### Popup Not Appearing
1. Check browser console (F12) for errors
2. Check "✓ Connected to eye tracker alert system" message
3. Ensure you look away for full 5+ seconds
4. Check terminal - eye tracker should be running

### "Cannot open webcam" Error
- Close other apps using webcam (Zoom, Teams, etc.)
- Check webcam permissions
- Try different camera index in code

---

## Configuration

### Change Alert Threshold (Default: 5 seconds)
Edit `off_screen_alert.py` line 245:
```python
alert_system = OffScreenAlertSystem(alert_threshold_seconds=5)  # Change to desired seconds
```

### Change Popup Duration (Default: 15 seconds)
Edit `Frontend/JS/ADHD.js` line 669:
```javascript
setTimeout(() => {
    hideRefocusPopup();
}, 15000);  // Change to desired milliseconds (15000 = 15 seconds)
```

### Customize Popup Message
Edit `Frontend/Html/ADHD.html` line 50:
```html
<p class="refocus-message">
    Your custom message here!
</p>
```

---

## Technical Details

### Eye Tracking Algorithm
1. **Face Detection**: MediaPipe Face Mesh detects face and iris landmarks
2. **Iris Tracking**: Extracts iris center points (468-477)
3. **Gaze Calculation**: Computes pitch/yaw from iris position relative to eye corners
4. **Calibration**: 9-point calibration creates polynomial mapping model
5. **Screen Mapping**: Maps gaze angles to screen coordinates (x, y)

### Off-Screen Detection Logic
- **Priority 1**: Gaze point location (most accurate when calibrated)
- **Priority 2**: Head angle (pitch/yaw) as fallback
- **Thresholds**: 
  - Margin: 250px outside screen bounds
  - Pitch: >40° (up/down)
  - Yaw: >50° (left/right)

---

## Development

### Project History
- **v1.0**: Original `eye_tracker.py` - had freezing issues
- **v2.0**: Rebuilt as `eye_tracker_new.py` - stable, clean architecture
- **v2.1**: Added gaze visualization feature
- **v2.2**: Added off-screen detection
- **v3.0**: ADHD learning integration with Flask backend

### Contributors
- Eye tracking core development
- ADHD frontend integration
- Flask SSE backend

---

## License

This project is for educational purposes.

---

## Support

For issues or questions:
1. Check the documentation in the `*.md` files
2. Review the integration guide: `INTEGRATION_GUIDE.md`
3. Check browser console for errors (F12)
4. Check terminal output for Python errors

---

## Acknowledgments

- **MediaPipe**: Google's ML solution for face mesh detection
- **OpenCV**: Computer vision library
- **Flask**: Lightweight web framework for backend
