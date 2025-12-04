# Page Refresh Debug Guide

## Problem
Page is refreshing every 5 seconds unexpectedly.

## Step 1: Check Browser Console

1. Open the ADHD page in browser
2. Press `F12` to open Developer Tools
3. Go to **Console** tab
4. Look for errors or messages

**What to look for:**
- "EventSource failed" or "Connection closed"
- "Failed to fetch"
- Any red error messages
- Messages appearing every 5 seconds

## Step 2: Check Network Tab

1. In Developer Tools, go to **Network** tab
2. Reload the page once
3. Watch for activity every 5 seconds

**What to look for:**
- Requests to `/events` or `localhost:5000`
- Requests with status `failed` or `pending`
- Repeated requests every 5 seconds

## Step 3: Common Causes

### Cause 1: Live Server Auto-Refresh
**Symptoms**: Page refreshes when you save files

**Solution**: Disable Live Server or use regular file opening
```
Instead of: http://127.0.0.1:5500/Frontend/Html/ADHD.html
Use: file:///d:/eye-tracking/Frontend/Html/ADHD.html
```

### Cause 2: EventSource Reconnection
**Symptoms**: Console shows "Eye tracker backend not available" every 5 seconds

**Solution**: The backend isn't running. Start it:
```bash
python start_eye_tracking_adhd.py
```

Or disable eye tracking temporarily (see Step 4).

### Cause 3: Missing Assets
**Symptoms**: Console shows 404 errors for images/css

**Solution**: Check all paths are correct:
- CSS: `../Css/ADHD.css` ✓
- JS: `../JS/ADHD.js` ✓
- Images: `../assests/` ✓

### Cause 4: JavaScript Error Loop
**Symptoms**: Same error repeats in console

**Solution**: Check console for specific error, fix the code

## Step 4: Temporary Disable Eye Tracking

To test if eye tracking SSE is causing issues:

**Open:** `Frontend/JS/ADHD.js`

**Find** (around line 690):
```javascript
// Initialize eye tracker alerts when page loads
document.addEventListener('DOMContentLoaded', () => {
    initEyeTrackerAlerts();
});
```

**Change to:**
```javascript
// Initialize eye tracker alerts when page loads
//document.addEventListener('DOMContentLoaded', () => {
//    initEyeTrackerAlerts();
//});
console.log('Eye tracking disabled for testing');
```

Save and reload page. If refreshing stops, the issue is with SSE connection.

## Step 5: Check EventSource Behavior

The EventSource connection attempts to reconnect when backend is unavailable.

**Current code** (line 645-649 in ADHD.js):
```javascript
eventSource.onerror = (error) => {
    console.log('Eye tracker backend not available');
    eventSource.close();  // This should stop reconnections
};
```

If browser is auto-reconnecting despite close(), we need to add more defensive code.

## Solution: Fix EventSource Reconnection

If the issue is EventSource reconnecting, I can update the code to be more defensive about connection failures.

## What to Report

Tell me what you see:
1. **Console messages** (copy/paste or screenshot)
2. **Network activity** (any failed requests?)
3. **When it happens** (exactly every 5 sec? Random?)
4. **What refreshes** (entire page? just content? popup?)

This will help identify the exact cause.
