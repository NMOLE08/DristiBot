# URGENT: Capturing Console Errors During Continuous Reload

## Method 1: Preserve Console Logs (FASTEST)

1. **Open the problematic page** in browser
2. **Press F12** to open Developer Tools
3. **Go to Console tab**
4. **Click the gear icon** ⚙️ (top right of console)
5. **Check "Preserve log"** ✓
6. **Reload the page**
7. Errors will now stay visible even after reload
8. **Take a screenshot** or copy the errors

## Method 2: Test Minimal Page

1. **Open this file** instead:
   ```
   file:///d:/eye-tracking/Frontend/Html/test_no_reload.html
   ```

2. **If this page is stable** (no reloading):
   - Problem is in ADHD.html or ADHD.js
   - Continue with Method 3

3. **If this page ALSO reloads**:
   - You're using Live Server extension (see Method 4)
   - Or browser extension causing issues

## Method 3: Disable JavaScript Temporarily

Edit `Frontend/Html/ADHD.html`:

**Comment out the script tag (line 118):**
```html
<!-- TEMPORARILY DISABLED TO TEST -->
<!-- <script src="../JS/ADHD.js"></script> -->
```

Save and reload. If reloading stops, the issue is in ADHD.js.

## Method 4: Check Live Server

**Are you using VS Code "Live Server" extension?**

**Symptoms:**
- URL is: `http://127.0.0.1:5500/...` or `http://localhost:5500/...`
- Auto-reloads when you save files

**Solution:**
1. **Stop Live Server** (bottom right of VS Code)
2. **Open file directly:**
   ```
   file:///d:/eye-tracking/Frontend/Html/ADHD.html
   ```

## Method 5: Check Browser Extensions

1. **Open in Incognito/Private mode** (Ctrl+Shift+N)
2. If reloading stops in incognito:
   - A browser extension is causing it
   - Disable extensions one by one

## Most Likely Causes (in order)

1. ✅ **Live Server auto-reload** - Use file:// URL instead
2. ✅ **JavaScript error loop** - Preserve console logs to see
3. ✅ **Browser extension** - Test in incognito mode
4. ✅ **Missing assets** - Check console for 404 errors

## Report Back

Once you've tried these steps, tell me:
- Which method worked?
- What errors did you see (if any)?
- Is the test_no_reload.html page stable?
