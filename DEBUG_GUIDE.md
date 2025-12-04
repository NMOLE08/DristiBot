# Quick Debug Guide

## Current Status
- Minimal version: ✅ Works
- Main eye_tracker.py: ❌ Freezes when face detected

## Debug Flags Added (Lines 550-554)

All features are **DISABLED by default**. Enable ONE at a time to find the culprit:

```python
DEBUG_ENABLE_GAZE_CALC = False      # Line 550
DEBUG_ENABLE_DRAW_LANDMARKS = False  # Line 551  
DEBUG_ENABLE_SCREEN_MAPPING = False  # Line 552
DEBUG_ENABLE_CONSOLE_OUTPUT = False  # Line 553
DEBUG_ENABLE_TEXT_OVERLAY = False    # Line 554
```

## Testing Steps

### Step 1: Test with all disabled (NOW)
```bash
python eye_tracker.py
```
**Expected**: Should detect face WITHOUT freezing (no data shown)

### Step 2: Enable features ONE AT A TIME

If Step 1 works, enable first feature:
```python
DEBUG_ENABLE_TEXT_OVERLAY = True  # Line 554
```
Run again. If freezes → TEXT OVERLAY is the problem.

If still works, enable next:
```python
DEBUG_ENABLE_GAZE_CALC = True  # Line 550
```
Run again. If freezes → GAZE CALCULATION is the problem.

Continue this way to isolate exact feature causing freeze.

## Quick Test Now

Run with ALL flags FALSE:
```bash
python eye_tracker.py
```

Should show face detection WITHOUT any gaze data. If this works, we know the freeze is in one of the disabled features.
