# Off-Screen Detection Feature Guide

## What It Does

Detects when you're **looking away from the computer screen** and shows visual warnings.

## Detection Methods

### 1. Extreme Angles
- **Pitch > 25°** - Looking too far up/down
- **Yaw > 30°** - Looking too far left/right

### 2. Out of Bounds
- Gaze point outside screen with 150px margin
- Detects looking left/right/above/below screen

## Visual Indicators

### Webcam Window

**Looking at screen:**
- Green text: "Looking at screen" (bottom)

**Looking away:**
- Red banner at top
- Large text: "LOOKING AWAY FROM SCREEN"
- Reason displayed (e.g., "Looking left/right of screen")

### Gaze Visualization (press 'v')

**Looking at screen:**
- Green cursor with blue glow

**Looking away:**
- Red cursor with dark red glow
- Red warning box at bottom
- "⚠ LOOKING AWAY" message
- Specific reason shown

## How to Test

1. **Run tracker** (calibrated)
   ```bash
   python eye_tracker_new.py
   ```

2. **Look at different places:**
   - Look at screen → Green indicators
   - Look far left → Red warning
   - Look far right → Red warning
   - Look up/down → Red warning
   - Look away completely → Red warning

3. **Check gaze viz** (press 'v')
   - Cursor changes from green to red
   - Warning appears at bottom

## Use Cases

- **Attention monitoring** - Track when user is distracted
- **Engagement detection** - Know when user focuses on screen
- **Data logging** - Record on-screen vs off-screen time
- **Accessibility** - Alert users looking away during important moments

## Thresholds

Can adjust in `is_looking_at_screen()` method:
```python
abs(pitch) > 25  # Vertical angle limit
abs(yaw) > 30    # Horizontal angle limit
margin = 150     # Pixels outside screen boundary
```

## Integration Ideas

- Log off-screen events with timestamps
- Trigger alerts after prolonged off-screen time
- Pause video/content when looking away
- Track focus patterns for productivity
