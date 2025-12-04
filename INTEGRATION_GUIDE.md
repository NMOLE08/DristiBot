# Eye Tracker + ADHD Integration Guide

## Quick Start

### 1. Install Dependencies

```bash
cd d:/eye-tracking
pip install flask flask-cors requests
```

### 2. Calibrate (First Time Only)

```bash
python eye_tracker_new.py
```

Press `c` to calibrate, then press `q` to exit.

### 3. Start Integrated System

```bash
python start_eye_tracking_adhd.py
```

This starts:
- Flask backend (http://localhost:5000)
- Eye tracker alert system

### 4. Open ADHD Page

Open in your browser:
```
file:///d:/eye-tracking/ADHD/ADHD.html
```

---

## How It Works

1. **Eye tracker** monitors your gaze
2. **When you look away for >20 seconds**, alert triggers
3. **Flask backend** receives alert via HTTP
4. **Browser** receives alert via Server-Sent Events
5. **Popup appears** with motivational message
6. **Popup auto-dismisses** after 5 seconds

---

## What You'll See

### Browser Console
```
✓ Connected to eye tracker alert system
Eye tracker backend: Alert system connected
Refocus alert received: off-screen for 23.4s
```

### Popup Message
> **Let's take a deep breath, reset our posture, and attack this problem fresh.**

- Blue theme matching ADHD design
- Smooth fade-in animation
- Auto-dismisses after 5 seconds
- Won't block learning

---

## Testing

1. **Start the system** (see Quick Start above)
2. **Open ADHD page** in browser
3. **Look at screen** for a few seconds
4. **Look away** (left/right/up/down)
5. **Keep looking away for 25 seconds**
6. **Popup should appear** around 20-second mark

---

## Troubleshooting

### "Calibration file not found"
```bash
python eye_tracker_new.py  # Press 'c' to calibrate
```

### "Eye tracker backend not available"
- This is normal if Flask backend isn't running
- Start with `python start_eye_tracking_adhd.py`
- Check Flask is running on port 5000

### Popup doesn't appear
1. Check browser console for errors
2. Verify Flask backend is running
3. Look away for full 20+ seconds
4. Check `off_screen_alerts.log` for alerts

### Port 5000 already in use
- Kill other Flask processes
- Or change port in `alert_backend.py` line 99

---

## Files Created

- `alert_backend.py` - Flask server for SSE
- `start_eye_tracking_adhd.py` - Unified launcher
- `off_screen_alert.py` - Modified with HTTP alerts
- `ADHD/ADHD.css` - Added refocus popup styles
- `ADHD/ADHD.html` - Added refocus popup markup
- `ADHD/ADHD.js` - Added SSE listener

---

## Optional: Run Components Separately

### Flask Backend Only
```bash
python alert_backend.py
```

### Eye Tracker Only
```bash
python off_screen_alert.py
```

---

## Stopping the System

Press **Ctrl+C** in the terminal where `start_eye_tracking_adhd.py` is running.

This will stop both Flask backend and eye tracker.

---

## Notes

- System works alongside existing ADHD features
- Popup won't interrupt lessons (auto-dismisses)
- No data is saved (alerts are ephemeral)
- Can disable by not running launcher
- Frontend works normally without backend
