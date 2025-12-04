# Off-Screen Detection - Threshold Adjustment

## Problem
User reported false positives - system detecting "looking away" even when looking at screen.

## Root Cause
Detection thresholds were too strict:
- **Old pitch**: 25° (too sensitive)
- **Old yaw**: 30° (too sensitive)
- **Old margin**: 150px (too small)

## Solution Applied

### New Thresholds (Relaxed)
```python
abs(pitch) > 35   # Was 25° - increased by 40%
abs(yaw) > 45     # Was 30° - increased by 50%
margin = 250      # Was 150px - increased by 67%
```

### Why These Values
- **Pitch 35°**: Natural range when looking at different screen heights
- **Yaw 45°**: Natural range when looking at screen edges/corners
- **Margin 250px**: Generous buffer for gaze calibration noise

## Testing
The system should now:
- ✅ **Not trigger** when looking anywhere on screen
- ✅ **Not trigger** when looking near screen edges
- ✅ **Only trigger** when genuinely looking away (far left/right/up/down)

## If Still Too Sensitive
Further increases possible:
- Pitch: can go up to 40-45°
- Yaw: can go up to 50-55°
- Margin: can go up to 300-350px
