# Gaze Visualization Feature

## What It Does
Shows a **real-time cursor** on a screen representation indicating exactly where you're looking.

## How to Use

1. **Start the tracker:**
   ```bash
   python eye_tracker_new.py
   ```

2. **Make sure you're calibrated** (press 'c' if not)

3. **Press 'v' to toggle gaze visualization**

A second window will appear showing:
- Dark canvas representing your screen (1366x768)
- Grid lines for reference (100px spacing)
- **Green glowing cursor** at your gaze point
- Crosshair for precision
- Coordinates displayed

## Testing Accuracy

With visualization open:
1. **Look at different corners** of your screen
2. **Watch the cursor move** on the visualization window
3. **Verify it matches** where you're actually looking

The cursor should:
- ✅ Move to top-left when you look top-left
- ✅ Move to center when you look at center
- ✅ Follow your gaze smoothly

## Controls
- **'v'** - Toggle visualization ON/OFF
- **'c'** - Recalibrate (if accuracy is off)
- **'q'** - Quit

## Tips
- Keep the visualization window visible while using other apps
- If cursor seems off, recalibrate
- Gaze cursor updates every 2 frames for performance
