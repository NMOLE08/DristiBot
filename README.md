# 3D Eye-Tracking System (DristiBot)

Real-time eye-tracking system using MediaPipe Face Mesh for iris detection, 3D gaze vector calculation, and calibrated screen coordinate mapping.

## ✨ NEW: Clean Eye Tracker (`eye_tracker_new.py`)

We've created a **brand new, optimized implementation** that's stable, performant, and easy to use!

### Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run the new tracker
python eye_tracker_new.py
```

**Controls:**
- `c` - Calibrate (9-point grid)
- `v` - Toggle gaze visualization
- `q` - Quit

---

## Features

### Core Functionality
- ✅ **MediaPipe Face Mesh Integration**: Refined iris landmark tracking (points 468-477)
- ✅ **3D Gaze Mathematics**: Calculates pitch/yaw angles from iris positions
- ✅ **9-Point Calibration**: Maps gaze angles to screen coordinates
- ✅ **Screen Coordinate Mapping**: Polynomial regression for accurate tracking
- ✅ **Gaze Visualization**: Real-time cursor showing where you're looking
- ✅ **Off-Screen Detection**: Detects when user looks away from screen
- ✅ **Performance Optimized**: Frame skipping, efficient processing

### What's New in `eye_tracker_new.py`
- 🚀 **Stable & Reliable** - No freezing issues
- 🎯 **Simple Architecture** - Clean, maintainable code (300+ lines vs 738)
- 🪟 **Single Window Design** - No conflicting windows
- 📊 **Optional Gaze Viz** - Toggle with 'v' to see where you're looking
- 🔴 **Off-Screen Detection** - Alerts when looking away from screen
- ⚡ **Better Performance** - Optimized MediaPipe settings, frame skipping

---

## Requirements

- Python 3.8+
- Webcam (built-in or external)
- Windows/Linux/Mac

## Installation

```bash
cd eye-tracking
pip install -r requirements.txt
```

**Dependencies:**
- `mediapipe>=0.10.0` - Face mesh and iris detection
- `opencv-python>=4.8.0` - Video capture and display
- `numpy>=1.24.0` - Mathematical operations

---

## Usage Guide

### 1. First Run

```bash
python eye_tracker_new.py
```

You'll see:
- Webcam feed with iris tracking
- Status: "NOT CALIBRATED"
- Gaze angles displayed

### 2. Calibration (Required)

Press **'c'** to calibrate:

1. **9 red targets** will appear one by one
2. **Look directly at each target**
3. **Press SPACE** when focused on target
4. System collects 30 samples automatically
5. Calibration saved to `calibration_simple.json`

**Tips:**
- Sit 50-70cm from screen
- Keep head still
- Ensure good lighting
- Look at target center

### 3. Gaze Visualization

Press **'v'** to see where you're looking:

- Second window shows screen representation
- Green glowing cursor follows your gaze
- Grid lines for reference
- Coordinates displayed

**Test accuracy:**
- Look at screen corners
- Watch cursor movement
- Verify it matches your gaze

### 4. Off-Screen Detection

The system automatically detects when you look away from the screen:

**When looking at screen:**
- Green text at bottom: "Looking at screen"
- Green cursor in visualization

**When looking away:**
- Red banner at top: "LOOKING AWAY FROM SCREEN"
- Reason displayed (e.g., "Looking left/right", "extreme angle")
- Red cursor in visualization
- Gaze coordinates go outside screen bounds

**Detection method:**
- Prioritizes actual gaze position (when calibrated)
- Only triggers when gaze goes 250+ pixels outside screen
- Fallback to angle detection when not calibrated

### 5. Normal Operation

After calibration:
- Green text: Pitch/Yaw angles
- Yellow text: Screen coordinates (x, y)
- Green dots: Detected iris landmarks
- Status: "CALIBRATED" in green

---

## Files

### Main Files
- **`eye_tracker_new.py`** - New stable implementation (recommended)
- **`eye_tracker.py`** - Original version (legacy)
- `calibration_simple.json` - Calibration data for new tracker
- `requirements.txt` - Python dependencies

### Diagnostic Files
- `eye_tracker_minimal.py` - Minimal test version
- `test_camera_simple.py` - Camera diagnostic
- `DEBUG_GUIDE.md` - Debugging instructions
- `GAZE_VIZ_GUIDE.md` - Visualization guide

---

## Technical Details

### Gaze Calculation Pipeline

```
1. Face Detection (MediaPipe)
   ↓
2. Extract Iris Landmarks (5 points per eye)
   ↓
3. Calculate Iris Center (mean of 5 points)
   ↓
4. Get Eye Reference (mean of corners)
   ↓
5. Compute Gaze Vector (iris - reference)
   ↓
6. Convert to Angles (pitch/yaw)
   ↓
7. Map to Screen (if calibrated)
```

### Calibration Model

- **Type**: 2nd order polynomial regression
- **Input**: (pitch, yaw, pitch², yaw², pitch·yaw)
- **Output**: (screen_x, screen_y)
- **Training**: 9 known gaze → screen mappings
- **Storage**: JSON file for persistence

### MediaPipe Landmarks

- **Left Iris**: 468-472
- **Right Iris**: 473-477
- **Left Eye Corners**: 33 (outer), 133 (inner)
- **Right Eye Corners**: 362 (inner), 263 (outer)

### Performance Optimizations

- ✅ Frame skipping (process every 2nd frame)
- ✅ DirectShow camera backend (Windows)
- ✅ Reduced camera buffer
- ✅ Lower MediaPipe confidence thresholds (0.3)
- ✅ Minimal console output

---

## Troubleshooting

### No Face Detected
- Ensure good lighting on face
- Face camera directly
- Check webcam is working

### Poor Tracking Accuracy
- Press 'c' to recalibrate
- Maintain same distance/posture as calibration
- Check lighting conditions

### Window Freezes (Old Version)
- Use `eye_tracker_new.py` instead
- Old version has known issues

### Webcam Not Opening
- Close other apps using camera
- Try different camera index: `cv2.VideoCapture(1)`

---

## Output Examples

### Console Output
```
Pitch: 5.3deg  Yaw: -2.1deg
Screen: (768, 412)
```

### Gaze Visualization
- Dark canvas with grid
- Green glowing cursor at gaze point
- Crosshair for precision
- Real-time coordinates

---

## Architecture Comparison

| Feature | `eye_tracker.py` (old) | `eye_tracker_new.py` (new) |
|---------|----------------------|--------------------------|
| Lines of code | 738 | 300 |
| Windows | 2-3 | 1 (+1 optional viz) |
| Stability | Freezes | Stable |
| Console output | Heavy | Minimal |
| Architecture | Complex | Simple |
| Performance | Variable | Optimized |

---

## Future Enhancements

Planned features:
- [ ] Multi-monitor support
- [ ] Head pose compensation
- [ ] Blink detection
- [ ] Fixation detection
- [ ] Saccade analysis
- [ ] CSV data logging
- [ ] Multiple calibration profiles

---

## Contributing

Part of **DristiBot** project: https://github.com/NMOLE08/DristiBot

---

## Citation

This project uses:
- [MediaPipe](https://google.github.io/mediapipe/) by Google
- [OpenCV](https://opencv.org/)
- [NumPy](https://numpy.org/)

---

## License

MIT License - Feel free to use and modify for your projects.

---

## Version History

### v2.0 (Current) - `eye_tracker_new.py`
- Complete rewrite from scratch
- Fixed window freezing issues
- Simplified architecture
- Added gaze visualization
- Performance optimizations

### v1.0 - `eye_tracker.py`
- Initial implementation
- Basic eye tracking
- Calibration system
- (Known issues: window freezing)
