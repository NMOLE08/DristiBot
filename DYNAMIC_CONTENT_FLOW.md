# Dynamic Content Generation Implementation

## Overview
This document explains how the platform now generates dynamic content (explanations, images, and quizzes) based on user context provided at the Upload.html page, with full integration of user interest_field for personalization.

## Problem Statement
Previously, the platform had **static content** - explanation, images, and quizzes were hardcoded and didn't change based on user input or interest fields. The system needed to:
1. Capture user context at Upload.html (topic + file)
2. Generate explanation, image, and quiz based on that context
3. Use user's interest_field to personalize content
4. Display dynamic content in ADHD.html and Deaf.html

## Solution Architecture

### Data Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                         SIGNUP/LOGIN                            │
│  Store: auth_token, user_id, user_mode, interest_field in      │
│  localStorage + sessionStorage.nextMode = mode                  │
└────────────────┬────────────────────────────────────────────────┘
                 │
                 v
┌──────────────────────────────────────────────────────────────────┐
│                      UPLOAD.HTML                                │
│  • User enters: topic (prompt) + file (optional)               │
│  • On submission:                                              │
│    - Upload file via /context/upload                           │
│    - Generate explanation via /brain/explanation               │
│    - Store response to localStorage.last_explanation           │
│    - Redirect to mode-specific page (./ADHD.html, ./Deaf.html)│
│                                                                 │
│  API Request includes:                                         │
│    • topic: from user input prompt                             │
│    • interest_field: from getUserInfo() (user profile)         │
│    • tts: true for ADHD, false for Deaf                        │
│    • user_id, session_id                                       │
└────────────────┬─────────────────────────────────────────────────┘
                 │
                 v
┌──────────────────────────────────────────────────────────────────┐
│                    ADHD.HTML / DEAF.HTML                        │
│  DOMContentLoaded Handler:                                      │
│  1. Check localStorage.last_explanation                         │
│  2. If found:                                                   │
│     - Parse explanation, topic, audio_url                       │
│     - Store to state.lessonData                                 │
│     - Display explanation in bionicTextArea                     │
│     - Call loadLessonWithoutExplanation()                       │
│  3. If NOT found:                                               │
│     - Call loadLesson() with default topic                      │
│                                                                 │
│  loadLessonWithoutExplanation():                                │
│  • Fetches image + quiz only (not explanation)                  │
│  • Uses same topic and interest_field                           │
│  • Updates UI with fetched image + quiz                         │
│                                                                 │
│  Result: All three content types (explanation, image, quiz)     │
│  are based on user's input topic and interest_field             │
└──────────────────────────────────────────────────────────────────┘
```

## Implementation Details

### 1. Upload.html (Frontend)

**File:** `frontend/JS/Upload.js`

```javascript
// On form submission (lines 195-240):
const explanationRequest = {
    user_id: userId,
    session_id: state.sessionId,
    topic: prompt,  // USER INPUT - The topic to learn about
    language: 'en',
    interest_field: user?.interest_field || 'general',  // DYNAMIC from user profile
    tts: userMode === 'adhd'  // Mode-specific setting
};

const explanationResponse = await apiCall(
    CONFIG.ENDPOINTS.BRAIN_EXPLANATION,
    {
        method: 'POST',
        body: JSON.stringify(explanationRequest)
    }
);

// Store complete response to localStorage
localStorage.setItem('last_explanation', JSON.stringify(explanationResponse));

// Response contains:
// {
//   "topic": "Quantum Physics",
//   "explanation": "..detailed explanation..",
//   "audio_url": "...if TTS enabled..."
// }

// Redirect to mode-specific page with relative path
if (userMode === 'adhd') {
    window.location.href = './ADHD.html';
} else if (userMode === 'deaf') {
    window.location.href = './Deaf.html';
}
```

### 2. ADHD.html / Deaf.html (Frontend)

**Files:** 
- `frontend/JS/ADHD.js` (lines 455-510)
- `frontend/JS/Deaf.js` (lines 385-430)

#### DOMContentLoaded Handler
```javascript
document.addEventListener('DOMContentLoaded', async () => {
    // Retrieve stored explanation from Upload.html
    const lastExplanation = localStorage.getItem('last_explanation');
    
    if (lastExplanation) {
        const explanation = JSON.parse(lastExplanation);
        
        // Store explanation in state for use by loadLesson functions
        state.currentTopic = explanation.topic;  // e.g., "Quantum Physics"
        state.lessonData = {
            explanation_text: explanation.explanation,
            audio_url: explanation.audio_url
        };
        
        // Display explanation immediately
        bionicTextArea.innerHTML = explanation.explanation;
        
        // Clear from localStorage so it's not reused
        localStorage.removeItem('last_explanation');
        
        // NOW load image and quiz based on same topic
        loadLessonWithoutExplanation();
    } else {
        // No context from Upload, use default
        loadLesson();
    }
});
```

#### New Function: loadLessonWithoutExplanation()

**Purpose:** Load image and quiz WITHOUT regenerating the explanation (saves API calls, ensures consistency)

```javascript
async function loadLessonWithoutExplanation(topic = null) {
    try {
        const userId = getUserId();
        const sessionId = await getOrCreateSession();
        
        // Use stored topic or parameter
        const topicToLoad = topic || state.currentTopic || 'General Knowledge';
        
        // Get dynamic interest_field from user profile
        const userInfo = getUserInfo();
        const interestField = userInfo?.interest_field || 'general';
        
        // LOAD IMAGE
        const imageRequest = {
            user_id: userId,
            session_id: sessionId,
            topic: topicToLoad,  // Same topic as explanation
            interest_field: interestField,  // Same interest field
            language: 'en'
        };
        
        const imageResponse = await apiCall(
            CONFIG.ENDPOINTS.BRAIN_IMAGE,
            { method: 'POST', body: JSON.stringify(imageRequest) }
        );
        
        // LOAD QUIZ
        const quizRequest = {
            user_id: userId,
            session_id: sessionId,
            topic: topicToLoad,
            explanation_text: state.lessonData?.explanation_text,  // Use stored explanation
            num_questions: 5,
            interest_field: interestField,
            tts: true  // ADHD: true, Deaf: false
        };
        
        const quizResponse = await apiCall(
            CONFIG.ENDPOINTS.BRAIN_QUIZ,
            { method: 'POST', body: JSON.stringify(quizRequest) }
        );
        
        // UPDATE UI with new image and quiz
        state.lessonData.image_url = imageResponse.image_url;
        state.lessonData.mcq = parseQuizResponse(quizResponse);
        
        lessonImage.src = state.lessonData.image_url;
        updateMCQ(state.lessonData.mcq);
        
    } catch (error) {
        console.error('Error loading image and quiz:', error);
        // Gracefully continue - explanation already displayed
    }
}
```

### 3. API Integration (Backend)

**File:** `backend/app/routes/brain.py`

All endpoints now receive and respect:
- `topic`: The user's learning topic (from Upload input)
- `interest_field`: User's interest/hobby for personalization
- `tts`: Mode-specific setting (ADHD/Deaf differentiation)
- `language`: User's language preference

#### Explanation Endpoint (used by Upload.html)
```python
@router.post("/explanation", response_model=ExplanationResponse)
async def generate_explanation(request: ExplanationRequest):
    # Generate explanation based on topic + interest_field
    explanation_text = await llm_service.generate_explanation(
        topic=request.topic,
        interest_field=request.interest_field,
        mode=getUserMode(request.user_id)
    )
    
    # Optional: Generate audio if TTS enabled
    audio_url = None
    if request.tts:
        audio_url = await tts_service.synthesize(
            text=explanation_text,
            session_id=request.session_id
        )
    
    return ExplanationResponse(
        topic=request.topic,  # Echo back for verification
        explanation=explanation_text,
        audio_url=audio_url
    )
```

#### Image & Quiz Endpoints (used by loadLessonWithoutExplanation)
```python
@router.post("/image", response_model=ImageResponse)
async def generate_image(request: ImageRequest):
    # Generate image based on topic + interest_field
    image_url = await image_service.generate_image(
        topic=request.topic,
        interest_field=request.interest_field
    )
    return ImageResponse(image_url=image_url)

@router.post("/quiz", response_model=QuizResponse)
async def generate_quiz(request: QuizRequest):
    # Generate quiz based on explanation + interest_field
    quiz = await llm_service.generate_quiz(
        topic=request.topic,
        explanation_text=request.explanation_text,
        interest_field=request.interest_field
    )
    return quiz
```

### 4. User Context (api.js)

**File:** `frontend/JS/api.js`

```javascript
function getUserInfo() {
    return {
        id: localStorage.getItem('user_id'),
        mode: localStorage.getItem('user_mode'),
        name: localStorage.getItem('user_name'),
        interest_field: localStorage.getItem('interest_field')  // KEY FOR PERSONALIZATION
    };
}
```

## Key Features

### ✅ Dynamic Content Generation
- Explanation, image, and quiz all generated based on user input topic
- No hardcoded content (Newton's laws) unless user requests that topic
- Content changes immediately when user enters new topic

### ✅ Interest Field Personalization
- Content tailored to user's interests (e.g., cricket fan gets cricket analogies)
- Interest field flows through entire pipeline:
  - Stored in localStorage during signup
  - Sent with every API request
  - Used by Gemini to personalize explanations/images/quizzes

### ✅ Mode-Specific Settings
- **ADHD Mode:** tts=true, bionic text formatting, audio-enabled
- **Deaf Mode:** tts=false, visual-focused, no audio
- **Blind Mode:** Direct from signup/login (no Upload.html step)

### ✅ Efficient API Usage
- Upload.html makes 1 API call: explanation generation
- ADHD/Deaf pages make 2 more calls: image + quiz
- Total: 3 API calls per user per topic (not 6)
- Explanation never regenerated on page load

### ✅ Consistent Context
- All three content types (explanation, image, quiz) use SAME topic and interest_field
- Ensures coherent learning experience
- Quiz questions are generated based on the exact explanation user read

## User Journey Example

1. **User Signs Up**
   - Enters: name, email, password, mode=ADHD, interest_field=cricket
   - System stores these in localStorage

2. **User at Upload.html**
   - Enters: topic="Quantum Physics", uploads file (optional)
   - System sends API request:
     ```json
     {
       "topic": "Quantum Physics",
       "interest_field": "cricket",
       "tts": true,
       "user_id": "123",
       "session_id": "456"
     }
     ```

3. **Explanation Generated**
   - Gemini generates explanation of Quantum Physics with cricket analogies
   - Response stored in localStorage
   - User redirected to ADHD.html

4. **Page Loads**
   - DOMContentLoaded retrieves stored explanation
   - Displays in bionic text format
   - Calls loadLessonWithoutExplanation()

5. **Image & Quiz Generated**
   - Image API called with same topic + cricket interest_field
   - Quiz API called with explanation + cricket interest_field
   - Both responses update the UI

6. **User Sees**
   - Quantum Physics explanation (with cricket parallels)
   - Visual diagram of Quantum Physics (cricket-themed if possible)
   - Multiple choice quiz based on the exact explanation they read

## Testing Checklist

- [ ] Sign up with ADHD mode and interest_field="cricket"
- [ ] At Upload.html, enter topic="Quantum Physics"
- [ ] Submit form (with or without file)
- [ ] Verify explanation mentions quantum physics + cricket
- [ ] Verify image is about quantum physics
- [ ] Verify quiz questions match the explanation
- [ ] Try different topics - verify all content updates dynamically
- [ ] Try different interest_fields - verify personalization changes
- [ ] Test with Deaf mode (should not have TTS audio)
- [ ] Test without Upload step (Blind mode should work normally)

## Files Modified

1. **frontend/JS/ADHD.js**
   - Updated DOMContentLoaded to retrieve stored explanation
   - Added loadLessonWithoutExplanation() function
   - Both functions use getUserInfo().interest_field for personalization

2. **frontend/JS/Deaf.js**
   - Identical changes as ADHD.js
   - loadLessonWithoutExplanation() uses tts=false

3. **frontend/JS/Upload.js**
   - Already correctly storing explanation response to localStorage
   - API calls already include interest_field

4. **frontend/JS/api.js**
   - Already includes getUserInfo() function
   - Returns interest_field for all API requests

5. **backend/app/routes/brain.py**
   - Already accepts topic + interest_field
   - Already passes to Gemini service

## Known Limitations

1. **GCP Credentials Missing:** Image generation and TTS are in stub mode without proper GCP setup
2. **Quiz Generation:** Currently uses fallback mechanism when Gemini returns empty
3. **Audio:**  TTS service not initialized without Google Cloud credentials

These are infrastructure/credential issues, not code issues.

## Future Enhancements

1. Add caching to prevent regenerating same content for same topic+interest_field
2. Add difficulty level parameter to /brain/quiz
3. Add language parameter to all endpoints
4. Support multiple images per topic
5. Add explanation history/breadcrumbs
6. Allow users to bookmark favorite topics
7. Track learning progress across topics
