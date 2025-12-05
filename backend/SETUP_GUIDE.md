# Drishtikosh Backend - Quick Setup Guide

## ✅ What's Already Done

1. ✅ Memori cloned into `backend/Memori/`
2. ✅ Virtual environment created at `backend/venv/`
3. ✅ All Python dependencies installed
4. ✅ `.env` file created with default configuration

## 🔧 Configuration Required

### 1. **MongoDB Setup**

You need MongoDB running locally or accessible remotely.

**Option A: Install MongoDB locally**
```bash
# macOS (using Homebrew)
brew tap mongodb/brew
brew install mongodb-community
brew services start mongodb-community

# Verify it's running
pgrep -l mongod
```

**Option B: Use MongoDB Atlas (Cloud)**
1. Go to https://www.mongodb.com/cloud/atlas
2. Create a free cluster
3. Get connection string
4. Update `MONGO_URI` in `.env`

### 2. **Google Cloud / Vertex AI Setup**

**Required for Gemini 1.5 Pro and TTS:**

1. **Create a Google Cloud Project:**
   - Go to https://console.cloud.google.com/
   - Create a new project or select existing

2. **Enable APIs:**
   ```
   - Vertex AI API
   - Cloud Text-to-Speech API
   ```

3. **Create Service Account:**
   - Go to IAM & Admin → Service Accounts
   - Create service account
   - Grant roles:
     - Vertex AI User
     - Cloud Text-to-Speech User
   - Download JSON key file

4. **Update .env file:**
   ```env
   GCP_PROJECT_ID=your-actual-project-id
   GCP_LOCATION=us-central1
   GOOGLE_APPLICATION_CREDENTIALS=./gcp-service-account.json
   ```

5. **Place the JSON key:**
   ```bash
   # Copy your downloaded key to backend folder
   cp ~/Downloads/your-key.json /Users/adityajadhav/Drishti/DristiBot/backend/gcp-service-account.json
   ```

### 3. **Optional: Memori Installation**

If you want to use Memori directly (our implementation wraps it):
```bash
cd Memori
pip install -e .
cd ..
```

## 🚀 Running the Backend

### Start the server:
```bash
cd /Users/adityajadhav/Drishti/DristiBot/backend
source venv/bin/activate
./run_dev.sh
```

Or manually:
```bash
source venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Access the API:
- Base URL: http://localhost:8000
- Swagger Docs: http://localhost:8000/docs
- Health Check: http://localhost:8000/healthz

## 🧪 Testing the Setup

### 1. Test Health Endpoint
```bash
curl http://localhost:8000/healthz
```

Expected response:
```json
{
  "status": "healthy",
  "service": "Drishtikosh Backend",
  "timestamp": "2025-12-04T..."
}
```

### 2. Check Database Initialization
The backend will automatically:
- Create MongoDB collections on startup
- Insert 3 dummy users (adhd_user, deaf_user, blind_user)
- Create active sessions for each user

### 3. Test Login with Dummy User
```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "email=adhd_user@drishtikosh.com&password=demo123"
```

### 4. Test ADHD Mode Explanation
```bash
# First, get user_id and session_id from login/session start
# Then:
curl -X POST http://localhost:8000/brain/explanation \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "YOUR_USER_ID",
    "session_id": "YOUR_SESSION_ID",
    "topic": "black holes",
    "language": "en",
    "interest_field": "football",
    "tts": false
  }'
```

## 🐛 Troubleshooting

### MongoDB Connection Error
```
pymongo.errors.ServerSelectionTimeoutError
```
**Solution:** Make sure MongoDB is running:
```bash
brew services start mongodb-community
# or
mongod --dbpath ~/data/db
```

### Vertex AI Authentication Error
```
google.auth.exceptions.DefaultCredentialsError
```
**Solution:**
1. Verify `GOOGLE_APPLICATION_CREDENTIALS` path in `.env`
2. Check the JSON key file exists
3. Ensure APIs are enabled in Google Cloud Console

### Import Error for Memori
**Solution:** Our implementation doesn't require Memori to be installed - we have a custom MongoDB-based implementation in `app/db/memori_client.py`

## 📊 Database Collections Created

Once the server starts, these collections are auto-created:

- `users` - User profiles with mode and preferences
- `sessions` - Active and ended learning sessions
- `resources` - Explanations, videos, quizzes, images
- `quiz_attempts` - Quiz submissions and scores  
- `interactions` - Conversation history for context
- `context_files` - Uploaded materials metadata

## 🎯 Next Steps After Setup

1. **Test all endpoints** using Swagger UI at `/docs`
2. **Try ADHD mode** with football analogies
3. **Try Deaf mode** with visual explanations
4. **Test quiz generation** from explanations
5. **Test video explanation** with YouTube URL
6. **Connect your frontend** to the API

## 📝 API Endpoint Summary

### Authentication
- `POST /auth/register` - Register new user
- `POST /auth/login` - Login with email/password

### Sessions
- `POST /session/start` - Create new learning session
- `POST /session/end` - End active session
- `GET /session/{id}` - Get session details

### Brain (Learning)
- `POST /brain/explanation` - Get mode-specific explanation
- `POST /brain/video-explanation` - Explain YouTube video
- `POST /brain/image` - Generate image prompt
- `POST /brain/quiz` - Generate quiz from content

### Users
- `GET /users/{id}` - Get user profile
- `PATCH /users/{id}` - Update preferences

### Blind Mode
- `POST /session/{id}/blind-assistant` - Audio interaction (STT/TTS stubbed)

### Context
- `POST /context/upload` - Upload learning materials
- `GET /context/list/{session_id}` - List uploaded files

## 🔐 Security Notes for Production

- Change `JWT_SECRET` to a strong random value
- Use environment-specific MongoDB credentials
- Configure CORS for specific frontend URLs only
- Enable HTTPS/TLS
- Implement rate limiting
- Add request validation

---

**Need help?** Check the full walkthrough at `/Users/adityajadhav/.gemini/antigravity/brain/787bdfe2-4940-4b76-a552-4fc372e4da39/walkthrough.md`
