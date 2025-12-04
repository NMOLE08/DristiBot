# Off-Screen Alert System

## What It Does
Monitors your gaze and triggers an alert when you look away from the screen for more than 20 seconds.

## Requirements
- Must have calibrated the main tracker first (`python eye_tracker_new.py` and press 'c')
- Calibration file `calibration_simple.json` must exist

## Usage

```bash
python off_screen_alert.py
```

## Features

### Alert System
- **Threshold**: 20 seconds off-screen
- **Alert**: Console message + log entry
- **Reset**: Timer resets when you look back at screen

### Visual Feedback

**When on-screen:**
- Green banner: "ON-SCREEN"

**When off-screen:**
- Red banner: "OFF-SCREEN: X.Xs"
- Countdown to alert: "Alert in: X.Xs"
- When triggered: "!!! ALERT TRIGGERED !!!"

### Statistics Display
- Current alert count
- Percentage of time off-screen

## Log File

All events are logged to `off_screen_alerts.log`:
```
Session started: 2025-12-05 01:30:00
Alert threshold: 20 seconds
[01:30:15] Off-screen event: 5.2s
[01:31:10] ALERT #1: Off-screen for 23.4s
[01:32:05] Off-screen event: 8.1s
```

## Session Statistics

When you quit (press 'q'), you'll see:
```
SESSION STATISTICS
Session duration: 180.0 seconds (3.0 minutes)
On-screen time:   145.0 seconds
Off-screen time:  35.0 seconds (19.4%)
Total alerts:     2
```

## Use Cases
- **Focus monitoring** - Track attention during work/study
- **Break reminders** - Alert when taking too many breaks
- **Productivity tracking** - Measure screen engagement
- **Compliance monitoring** - Ensure operator attentiveness

## Customization

### Change Alert Threshold
Edit line in code:
```python
alert_system = OffScreenAlertSystem(alert_threshold_seconds=30)  # 30 seconds
```

### Add Sound Alert
Uncomment in `trigger_alert()`:
```python
import winsound
winsound.Beep(1000, 500)  # 1000 Hz for 500ms
```

## Controls
- **'q'** - Quit and show statistics

## Notes
- Runs in background - minimal window
- Processes every other frame for efficiency
- Logs all off-screen events automatically
- Session stats saved on exit
