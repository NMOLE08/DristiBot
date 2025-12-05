# Kaggle API Setup Instructions

## Quick Setup (5 minutes)

### Step 1: Create/Login to Kaggle Account
1. Open your web browser
2. Go to: **https://www.kaggle.com**
3. If you don't have an account, click "Register" and create one
4. If you have an account, click "Sign In"

### Step 2: Get Your API Token
1. Once logged in, go to: **https://www.kaggle.com/settings/account**
   - Or click your profile picture → "Settings" → "Account" tab
2. Scroll down to the **"API"** section
3. Click the **"Create New API Token"** button
4. A file named `kaggle.json` will download to your Downloads folder

### Step 3: Install the Kaggle Credentials

**Copy the downloaded kaggle.json file to:**

```
C:\Users\Admin\.kaggle\kaggle.json
```

**If the .kaggle folder doesn't exist, create it first:**

1. Open File Explorer
2. Navigate to `C:\Users\Admin\`
3. Right-click → New → Folder
4. Name it `.kaggle` (with the dot!)
5. Copy `kaggle.json` into this folder

### Step 4: Verify Setup

Run this command to test:
```bash
kaggle datasets list
```

If it shows a list of datasets, you're all set! ✓

## What's in kaggle.json?

The file contains your username and API key:
```json
{
  "username": "your_username",
  "key": "your_api_key_here"
}
```

⚠️ **Keep this file private!** Don't share your API key.

## Common Issues

### Issue: "kaggle.json not found"
**Solution:** Make sure the file is in the exact location:
```
C:\Users\Admin\.kaggle\kaggle.json
```

### Issue: "Permission denied"
**Solution:** The file shouldn't be read-only. Right-click → Properties → uncheck "Read-only"

### Issue: ".kaggle folder not visible"
**Solution:** In File Explorer, go to View → Show → check "Hidden items"

---

Once you've completed these steps, come back and I'll proceed with downloading the dataset!
