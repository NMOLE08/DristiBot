# Vertex AI Setup Guide for Drishtikosh

## Step 1: Create Google Cloud Project

1. Go to **Google Cloud Console**: https://console.cloud.google.com/
2. Click "Select a project" → "New Project"
3. Enter project name (e.g., "drishtikosh")
4. Note your **Project ID** (e.g., `drishtikosh-12345`)

## Step 2: Enable Required APIs

In your GCP Console, enable these APIs:

1. **Vertex AI API**: https://console.cloud.google.com/apis/library/aiplatform.googleapis.com
2. **Cloud Text-to-Speech API**: https://console.cloud.google.com/apis/library/texttospeech.googleapis.com

Click "Enable" for each.

## Step 3: Create Service Account

1. Go to **IAM & Admin → Service Accounts**: https://console.cloud.google.com/iam-admin/serviceaccounts
2. Click "**Create Service Account**"
3. Enter details:
   - Name: `drishtikosh-backend`
   - Description: `Service account for Drishtikosh backend AI services`
4. Click "Create and Continue"

## Step 4: Grant Permissions

Add these roles to the service account:
- **Vertex AI User**
- **Cloud Text-to-Speech User**

Click "Continue" → "Done"

## Step 5: Create JSON Key

1. Click on the service account you just created
2. Go to "**Keys**" tab
3. Click "**Add Key**" → "Create new key"
4. Select "**JSON**"
5. Click "Create" - a JSON file will download

## Step 6: Configure Backend

1. **Copy the JSON key file to your backend directory:**
```bash
cp ~/Downloads/YOUR-KEY-FILE.json /Users/adityajadhav/Drishti/DristiBot/backend/gcp-service-account.json
```

2. **Update `.env` file** with your actual values:
```env
GCP_PROJECT_ID=your-actual-project-id-here
GCP_LOCATION=us-central1
GOOGLE_APPLICATION_CREDENTIALS=./gcp-service-account.json
```

## Step 7: Restart the Server

```bash
cd /Users/adityajadhav/Drishti/DristiBot/backend
pkill -f uvicorn
source venv/bin/activate
./run_dev.sh
```

## Verify It's Working

Check the server logs - you should see:
```
INFO - Vertex AI initialized successfully
INFO - Google Cloud TTS initialized successfully
```

Instead of:
```
WARNING - Vertex AI not available
WARNING - Google Cloud TTS initialization failed
```

---

## What to Do Now?

**Option 1: Quick Test (No GCP Setup)**
The server is already running in stub mode! You can test all endpoints now - they'll return placeholder responses showing you how the system works.

**Option 2: Full Setup (With GCP)**
Follow the steps above to enable real AI responses with Gemini 1.5 Pro.

**Want me to help you with either option?** I can:
- Show you how to test the API endpoints right now (stub mode)
- Guide you through the GCP setup step-by-step
- Help you configure the credentials once you have the JSON key
