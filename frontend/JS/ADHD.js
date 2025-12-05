// ============================================
// ADHD Learning Page - JavaScript
// ============================================

// State Management
const state = {
    currentLessonId: 1,
    audioPlaying: false,
    selectedOption: null,
    lessonData: null,
    sessionId: null,
    currentTopic: 'Newton\'s laws', // Default topic
    currentQuiz: null
};

// DOM Elements
const audioToggle = document.getElementById('audioToggle');
const brownNoise = document.getElementById('brownNoise');
const bionicTextArea = document.getElementById('bionicTextArea');
const lessonImage = document.getElementById('lessonImage');
const questionBox = document.getElementById('questionBox');
const optionsContainer = document.getElementById('optionsContainer');
const prevBtn = document.getElementById('prevBtn');
const nextBtn = document.getElementById('nextBtn');
const cheatCodeInput = document.getElementById('cheatCodeInput');

// ============================================
// Bionic Text Conversion
// ============================================

/**
 * Escapes HTML to prevent injection
 */
function escapeHtml(str) {
    return str.replace(/[&<>"']/g, function (c) {
        return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
}

/**
 * Converts normal text to bionic reading format
 * @param {string} input - The text to convert
 * @param {number} ratio - The ratio of characters to bold (0.1 to 0.9)
 * @returns {string} - HTML string with bionic formatting
 */
function bionicText(input, ratio = 0.35) {
    // Regex for words: includes letters, numbers, unicode letters and keeps hyphens/apostrophes inside words
    const wordRegex = /[A-Za-zÀ-ÖØ-öø-ÿ0-9]+(?:[-''][A-Za-zÀ-ÖØ-öø-ÿ0-9]+)*/g;

    // Build output by replacing words with <strong>prefix</strong>rest
    return escapeHtml(input).replace(wordRegex, (word) => {
        const len = word.length;
        // Ensure at least 1 char bold, and never bold entire word
        let n = Math.ceil(len * ratio);
        if (n < 1) n = 1;
        if (n >= len) n = Math.max(1, len - 1);

        const prefix = word.slice(0, n);
        const rest = word.slice(n);
        return `<strong>${prefix}</strong>${rest}`;
    });
}

// ============================================
// Audio Control
// ============================================

/**
 * Initializes brown noise audio
 * Attempts to auto-play on page load
 */
function initAudio() {
    // Try to auto-play brown noise
    brownNoise.play()
        .then(() => {
            state.audioPlaying = true;
            audioToggle.classList.add('active');
            console.log('Brown noise started automatically');
        })
        .catch((error) => {
            console.log('Auto-play prevented by browser. User interaction required.', error);
            state.audioPlaying = false;
            audioToggle.classList.remove('active');
        });
}

/**
 * Toggles brown noise audio on/off
 */
function toggleAudio() {
    if (state.audioPlaying) {
        brownNoise.pause();
        state.audioPlaying = false;
        audioToggle.classList.remove('active');
    } else {
        brownNoise.play();
        state.audioPlaying = true;
        audioToggle.classList.add('active');
    }
}

// ============================================
// Lesson Content Management
// ============================================

/**
 * Dummy lesson data for demonstration
 * TODO: Replace with actual API call to backend
 */
const dummyLessons = {
    1: {
        image_url: '../assets/AI_generated_image.png',
        explanation_text: `The Lazy Couch Potato Rule 🛋️
Objects are lazy. They want to keep doing exactly what they are doing.
If it's sitting still: It wants to stay sitting forever. (Like a soccer ball on the grass).
If it's moving: It wants to keep zooming forever. (Like a soccer ball in space).
The Only Exception? Something pushes or pulls it (like a kick or a wall). That's the only way to change its mind!
Summary: Things keep doing their thing until forced to stop.`,
        mcq: {
            question: 'You kick a ball in deep space. What will it do?',
            options: [
                { id: 'A', text: 'Slow down' },
                { id: 'B', text: 'Stop soon' },
                { id: 'C', text: 'Come back' },
                { id: 'D', text: 'Go forever' }
            ],
            correct_answer: 'D'
        }
    }
};

/**
 * Load image and quiz only (when explanation is already provided from Upload.html)
 */
async function loadLessonWithoutExplanation(topic = null) {
    if (!requireAuth()) {
        return;
    }

    try {
        const userId = getUserId();
        const sessionId = await getOrCreateSession();
        state.sessionId = sessionId;

        // Get topic from parameter, state, or use current
        const topicToLoad = topic || state.currentTopic || 'General Knowledge';

        // Get user info for interest_field and other details
        const userInfo = getUserInfo();
        const userMode = getUserMode();
        const interestField = userInfo?.interest_field || 'general';

        console.log('Loading image and quiz with:', { topicToLoad, interestField, userMode });

        // Load image
        const imageRequest = {
            user_id: userId,
            session_id: sessionId,
            topic: topicToLoad,
            language: 'en',
            interest_field: interestField
        };

        const imageResponse = await apiCall(
            CONFIG.ENDPOINTS.BRAIN_IMAGE,
            {
                method: 'POST',
                body: JSON.stringify(imageRequest)
            }
        );

        // Load quiz
        const quizRequest = {
            user_id: userId,
            session_id: sessionId,
            topic: topicToLoad,
            explanation_text: state.lessonData?.explanation_text || 'See above for context',
            num_questions: 5,
            difficulty: 'medium',
            language: 'en',
            interest_field: interestField,
            tts: true
        };

        const quizResponse = await apiCall(
            CONFIG.ENDPOINTS.BRAIN_QUIZ,
            {
                method: 'POST',
                body: JSON.stringify(quizRequest)
            }
        );

        // Update lesson data with image and quiz
        state.lessonData.image_url = imageResponse.image_url || '../assets/AI_generated_image.png';
        state.lessonData.mcq = quizResponse.questions && quizResponse.questions.length > 0 ? {
            question: quizResponse.questions[0].question,
            options: Object.entries(quizResponse.questions[0].options).map(([id, text]) => ({
                id: id,
                text: text
            })),
            correct_answer: quizResponse.questions[0].correct_option,
            explanation: quizResponse.questions[0].explanation
        } : null;

        state.currentQuiz = quizResponse.questions || [];

        // Update UI with new image and quiz
        lessonImage.src = state.lessonData.image_url;
        updateMCQ(state.lessonData.mcq);

    } catch (error) {
        console.error('Error loading image and quiz:', error);
        // Don't alert here, just log - content might still display from Upload
    }
}

/**
 * Loads lesson content from backend
 * @param {string} topic - The topic to learn about
 */
async function loadLesson(topic = null) {
    if (!requireAuth()) {
        return;
    }

    try {
        const userId = getUserId();
        const sessionId = await getOrCreateSession();
        state.sessionId = sessionId;

        // Get topic from parameter, state, or localStorage (from Upload.html)
        const topicToLoad = topic || state.currentTopic;

        // Get user info for interest_field and other details
        const userInfo = getUserInfo();
        const userMode = getUserMode();
        const interestField = userInfo?.interest_field || 'general';

        console.log('Loading lesson with:', { topicToLoad, interestField, userMode });

        // Load explanation
        const explanationRequest = {
            user_id: userId,
            session_id: sessionId,
            topic: topicToLoad,
            language: 'en',
            interest_field: interestField,
            tts: true // Enable TTS for ADHD
        };

        const explanationResponse = await apiCall(
            CONFIG.ENDPOINTS.BRAIN_EXPLANATION,
            {
                method: 'POST',
                body: JSON.stringify(explanationRequest)
            }
        );

        // Load image
        const imageRequest = {
            user_id: userId,
            session_id: sessionId,
            topic: topicToLoad,
            language: 'en',
            interest_field: interestField
        };

        const imageResponse = await apiCall(
            CONFIG.ENDPOINTS.BRAIN_IMAGE,
            {
                method: 'POST',
                body: JSON.stringify(imageRequest)
            }
        );

        // Load quiz
        const quizRequest = {
            user_id: userId,
            session_id: sessionId,
            topic: topicToLoad,
            explanation_text: explanationResponse.explanation,
            num_questions: 5,
            difficulty: 'medium',
            language: 'en',
            interest_field: interestField,
            tts: true
        };

        const quizResponse = await apiCall(
            CONFIG.ENDPOINTS.BRAIN_QUIZ,
            {
                method: 'POST',
                body: JSON.stringify(quizRequest)
            }
        );

        // Construct lesson data
        const lessonData = {
            image_url: imageResponse.image_url || '../assets/AI_generated_image.png',
            explanation_text: explanationResponse.explanation,
            audio_url: explanationResponse.audio_url,
            mcq: quizResponse.questions && quizResponse.questions.length > 0 ? {
                question: quizResponse.questions[0].question,
                options: Object.entries(quizResponse.questions[0].options).map(([id, text]) => ({
                    id: id,
                    text: text
                })),
                correct_answer: quizResponse.questions[0].correct_option,
                explanation: quizResponse.questions[0].explanation
            } : null
        };

        state.lessonData = lessonData;
        state.currentLessonId = lessonId;

        // Update UI
        updateLessonUI(lessonData);

    } catch (error) {
        console.error('Error loading lesson:', error);
        alert('Failed to load lesson. Please try again.');
    }
}

/**
 * Plays audio from URL (if available)
 */
function playAudio(audioUrl) {
    if (!audioUrl) return;

    const audio = new Audio(audioUrl);
    audio.play().catch(err => {
        console.error('Error playing audio:', err);
    });
}

// ============================================
// Backend Integration Functions
// ============================================

/**
 * Load lesson content from backend API
 */
async function loadLessonFromBackend(topic) {
    try {
        console.log('🔵 [DEBUG] === loadLessonFromBackend START ===');
        console.log('🔵 [DEBUG] Topic:', topic);

        const userId = getUserId();
        console.log('🔵 [DEBUG] User ID:', userId);

        const authToken = localStorage.getItem('auth_token');
        console.log('🔵 [DEBUG] Auth token:', authToken ? 'Present' : 'Missing');

        const sessionId = state.sessionId || localStorage.getItem('current_session_id');
        console.log('🔵 [DEBUG] Session ID:', sessionId);

        if (!authToken || !sessionId) {
            console.error('🔴 [DEBUG] Missing auth token or session ID');
            console.error('🔴 [DEBUG] authToken:', !!authToken, 'sessionId:', !!sessionId);
            return;
        }

        const requestBody = {
            user_id: userId,
            session_id: sessionId,
            topic: topic,
            language: 'en',
            interest_field: localStorage.getItem('interest_field') || 'general',
            context: null,
            tts: false
        };
        console.log('🔵 [DEBUG] Request body:', JSON.stringify(requestBody, null, 2));

        // Call backend explanation endpoint
        console.log('🔵 [DEBUG] Calling backend API:', `${CONFIG.API_BASE_URL}/brain/explanation`);
        const response = await fetch(`${CONFIG.API_BASE_URL}/brain/explanation`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${authToken}`
            },
            body: JSON.stringify(requestBody)
        });

        console.log('🔵 [DEBUG] Response status:', response.status);
        if (!response.ok) {
            const errorText = await response.text();
            console.error('🔴 [DEBUG] Backend error response:', errorText);
            throw new Error(`Backend error: ${response.status}`);
        }

        const data = await response.json();
        console.log('✅ [DEBUG] Received explanation from backend');
        console.log('🔵 [DEBUG] Response data keys:', Object.keys(data));
        console.log('🔵 [DEBUG] Has image_url:', !!data.image_url);
        console.log('🔵 [DEBUG] Has explanation:', !!data.explanation);
        console.log('🔵 [DEBUG] Has quiz:', !!data.quiz);

        // Update lesson image if provided
        if (data.image_url) {
            console.log('🔵 [DEBUG] Setting image URL:', `${CONFIG.API_BASE_URL}${data.image_url}`);
            lessonImage.src = `${CONFIG.API_BASE_URL}${data.image_url}`;
            lessonImage.onerror = () => {
                console.warn('⚠️ [DEBUG] Image failed to load, using default');
                lessonImage.src = '../assets/AI_generated_image.png';
            };
        } else {
            console.log('⚠️ [DEBUG] No image URL in response');
        }

        // Display the explanation with bionic text
        console.log('🔵 [DEBUG] Converting to bionic text...');
        const bionicHTML = bionicText(data.explanation, 0.35);
        console.log('🔵 [DEBUG] Setting bionicTextArea innerHTML');
        bionicTextArea.innerHTML = bionicHTML;
        console.log('✅ [DEBUG] Explanation displayed');

        // Load quiz if available
        if (data.quiz && data.quiz.question) {
            console.log('🔵 [DEBUG] Quiz provided in response, displaying...');
            displayQuizFromBackend(data.quiz);
        } else {
            console.log('🔵 [DEBUG] No quiz in response, generating separately...');
            // Generate quiz separately
            await loadQuizFromBackend(topic, data.explanation);
        }

        console.log('✅ [DEBUG] Content loaded and displayed');
        console.log('🔵 [DEBUG] === loadLessonFromBackend END ===');

    } catch (error) {
        console.error('🔴 [DEBUG] Error loading from backend:', error);
        console.error('🔴 [DEBUG] Error stack:', error.stack);
        alert('Failed to load lesson. Please try again.');
    }
}

/**
 * Load quiz from backend
 */
async function loadQuizFromBackend(topic, explanationText) {
    try {
        const userId = getUserId();
        const authToken = localStorage.getItem('auth_token');
        const sessionId = state.sessionId;

        const response = await fetch(`${CONFIG.API_BASE_URL}/brain/quiz`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${authToken}`
            },
            body: JSON.stringify({
                user_id: userId,
                session_id: sessionId,
                topic: topic,
                explanation_text: explanationText,
                num_questions: 1,
                difficulty: 'medium',
                language: 'en',
                interest_field: localStorage.getItem('interest_field') || 'general',
                tts: false
            })
        });

        if (!response.ok) {
            console.warn('Quiz generation failed');
            return;
        }

        const data = await response.json();
        if (data.questions && data.questions.length > 0) {
            // Convert backend format to frontend format
            const quiz = data.questions[0];
            const formattedQuiz = {
                question: quiz.question,
                options: Object.entries(quiz.options).map(([id, text]) => ({ id, text })),
                correct_answer: quiz.correct_option
            };
            displayQuizFromBackend(formattedQuiz);
        }
    } catch (error) {
        console.error('Error loading quiz:', error);
    }
}

/**
 * Display quiz from backend on the page
 */
function displayQuizFromBackend(quiz) {
    // Display question
    questionBox.textContent = quiz.question;

    // Clear previous options
    optionsContainer.innerHTML = '';

    // Create option buttons
    quiz.options.forEach(option => {
        const optionBtn = document.createElement('button');
        optionBtn.className = 'quiz-option';
        optionBtn.textContent = `${option.id}. ${option.text}`;
        optionBtn.dataset.option = option.id;

        optionBtn.addEventListener('click', () => {
            // Remove previous selection
            document.querySelectorAll('.quiz-option').forEach(btn => {
                btn.classList.remove('selected');
            });

            // Mark as selected
            optionBtn.classList.add('selected');
            state.selectedOption = option.id;

            // Check if correct
            const isCorrect = option.id === quiz.correct_answer;
            if (isCorrect) {
                optionBtn.classList.add('correct');
                console.log('✅ Correct answer!');
            } else {
                optionBtn.classList.add('incorrect');
                console.log('❌ Incorrect answer');
            }
        });

        optionsContainer.appendChild(optionBtn);
    });

    // Store quiz in state
    state.lessonData = { ...state.lessonData, mcq: quiz };
}

/**
 * Updates the UI with lesson data
 */
function updateLessonUI(data) {
    // Update image
    lessonImage.src = data.image_url;

    // Convert and display bionic text
    const bionicHTML = bionicText(data.explanation_text, 0.35);
    bionicTextArea.innerHTML = bionicHTML;

    // Update MCQ
    updateMCQ(data.mcq);

    // Reset selected option
    state.selectedOption = null;
}

/**
 * Updates the MCQ section
 */
function updateMCQ(mcq) {
    if (!mcq) {
        questionBox.textContent = 'No quiz available for this topic.';
        optionsContainer.innerHTML = '';
        return;
    }

    // Update question
    questionBox.textContent = mcq.question;

    // Clear and populate options
    optionsContainer.innerHTML = '';

    mcq.options.forEach(option => {
        const btn = document.createElement('button');
        btn.className = 'option-btn';
        btn.textContent = `${option.id}. ${option.text}`;
        btn.dataset.optionId = option.id;

        btn.addEventListener('click', () => selectOption(option.id, btn));

        optionsContainer.appendChild(btn);
    });
}

/**
 * Handles option selection
 */
function selectOption(optionId, btnElement) {
    // Remove previous selection
    document.querySelectorAll('.option-btn').forEach(btn => {
        btn.classList.remove('selected');
    });

    // Add selection to clicked button
    btnElement.classList.add('selected');
    state.selectedOption = optionId;

    // TODO: Submit answer to backend
    submitAnswer(optionId);
}

/**
 * Submits the selected answer
 */
async function submitAnswer(selectedOption) {
    try {
        if (!state.lessonData || !state.lessonData.mcq) {
            return;
        }

        const isCorrect = selectedOption === state.lessonData.mcq.correct_answer;

        // Show visual feedback
        const selectedBtn = document.querySelector(`[data-option-id="${selectedOption}"]`);
        if (selectedBtn) {
            if (isCorrect) {
                selectedBtn.classList.add('correct');
                alert(`Correct! ${state.lessonData.mcq.explanation || 'Well done!'}`);
            } else {
                selectedBtn.classList.add('incorrect');
                const correctBtn = document.querySelector(`[data-option-id="${state.lessonData.mcq.correct_answer}"]`);
                if (correctBtn) {
                    correctBtn.classList.add('correct');
                }
                alert(`Incorrect. The correct answer is ${state.lessonData.mcq.correct_answer}. ${state.lessonData.mcq.explanation || ''}`);
            }
        }

        console.log(`Answer ${selectedOption} is ${isCorrect ? 'correct' : 'incorrect'}`);

    } catch (error) {
        console.error('Error submitting answer:', error);
    }
}

// ============================================
// Navigation
// ============================================

/**
 * Navigates to previous lesson (for now, just reloads current)
 */
function navigatePrev() {
    // For now, reload current lesson
    // In future, could implement topic history
    loadLesson(state.currentTopic);
}

/**
 * Navigates to next lesson (for now, prompts for new topic)
 */
function navigateNext() {
    const newTopic = prompt('Enter a new topic to learn about:');
    if (newTopic && newTopic.trim()) {
        state.currentTopic = newTopic.trim();
        loadLesson(newTopic.trim());
    }
}

// ============================================
// Cheat Code / AI Help System
// ============================================

/**
 * Submits cheat code query to backend for AI explanation
 */
async function submitCheatCode(query) {
    if (!requireAuth()) {
        return;
    }

    try {
        console.log('Submitting cheat code query:', query);

        const authToken = localStorage.getItem('auth_token');
        const sessionId = localStorage.getItem('current_session_id');

        if (!authToken) {
            console.error('No auth token found');
            return;
        }

        // Call backend API
        const response = await fetch(`${CONFIG.API_BASE_URL}/brain/explanation`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${authToken}`
            },
            body: JSON.stringify({
                session_id: sessionId || 'default_session',
                query: query,
                context_id: state.lessonData?.context_id || null
            })
        });

        if (!response.ok) {
            throw new Error(`Failed to get response: ${response.statusText}`);
        }

        const data = await response.json();
        console.log('Cheat code response:', data);

        // Display the response in the bionic text area
        const bionicHTML = bionicText(data.explanation || 'No response available', 0.35);
        bionicTextArea.innerHTML = bionicHTML;

        // Update image if provided
        if (data.image_url) {
            lessonImage.src = data.image_url;
        }

        // Clear the input
        cheatCodeInput.value = '';

        console.log('Cheat code response displayed');

    } catch (error) {
        console.error('Error submitting cheat code:', error);
        alert('Failed to get AI response. Please try again.');
    }
}

// ============================================
// Event Listeners
// ============================================

// Audio toggle
audioToggle.addEventListener('click', toggleAudio);

// Navigation buttons
prevBtn.addEventListener('click', navigatePrev);
nextBtn.addEventListener('click', navigateNext);

// Cheat Code Input - Submit on Enter key
cheatCodeInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        const query = cheatCodeInput.value.trim();
        if (query) {
            submitCheatCode(query);
        }
    }
});

// ============================================
// Initialization
// ============================================

document.addEventListener('DOMContentLoaded', async () => {
    console.log('🔵 [DEBUG] DOMContentLoaded event fired');
    console.log('🔵 [DEBUG] ADHD Learning Page Loaded');

    // Check authentication
    console.log('🔵 [DEBUG] Checking authentication...');
    if (!requireAuth()) {
        console.log('🔴 [DEBUG] Authentication failed, returning');
        return;
    }
    console.log('✅ [DEBUG] Authentication passed');

    // Check if we have context from Upload.html
    const lastExplanation = localStorage.getItem('last_explanation');
    console.log('🔵 [DEBUG] lastExplanation from localStorage:', lastExplanation ? 'Found' : 'Not found');
    if (lastExplanation) {
        try {
            const explanation = JSON.parse(lastExplanation);
            // Use the explanation data if available
            console.log('🔵 [DEBUG] Using explanation from Upload:', explanation);
            // Update the state with the topic and explanation
            if (explanation.explanation) {
                state.currentTopic = explanation.topic || 'New Topic';
                // Store the explanation in state so loadLesson knows to use it
                state.lessonData = {
                    explanation_text: explanation.explanation,
                    audio_url: explanation.audio_url
                };
            }
            // Clear the stored explanation so it's not reused on next visit
            localStorage.removeItem('last_explanation');
        } catch (error) {
            console.error('🔴 [DEBUG] Error parsing stored explanation:', error);
        }
    }

    // Initialize audio
    console.log('🔵 [DEBUG] Initializing audio...');
    initAudio();
    console.log('✅ [DEBUG] Audio initialized');

    // Start session if not already started
    try {
        console.log('🔵 [DEBUG] Creating/getting session...');
        const sessionId = await getOrCreateSession();
        console.log('✅ [DEBUG] Session ID obtained:', sessionId);
        state.sessionId = sessionId;

        // Get topic from localStorage or use default
        const topic = localStorage.getItem('current_topic') || state.currentTopic;
        console.log('🔵 [DEBUG] Topic to load:', topic);

        // Load from backend
        console.log('🔵 [DEBUG] Calling loadLessonFromBackend with topic:', topic);
        await loadLessonFromBackend(topic);
        console.log('✅ [DEBUG] loadLessonFromBackend completed successfully');
    } catch (error) {
        console.error('🔴 [DEBUG] Error in session/backend loading:', error);
        console.error('🔴 [DEBUG] Error stack:', error.stack);
        // Fallback to dummy data
        console.log('🔵 [DEBUG] Falling back to dummy data');
        loadLesson();
    }
});

// ============================================
// Backend Integration Guide for Developers
// ============================================

/*
BACKEND ENDPOINTS NEEDED:
 
1. GET /api/lessons/:lessonId
   - Returns lesson content including image URL, explanation text, and MCQ
   - Response format:
     {
       "image_url": "string",
       "explanation_text": "string",
       "mcq": {
         "question": "string",
         "options": [
           { "id": "A", "text": "string" },
           { "id": "B", "text": "string" },
           { "id": "C", "text": "string" },
           { "id": "D", "text": "string" }
         ],
         "correct_answer": "string"
       }
     }
 
2. GET /api/lessons/:lessonId/navigate?direction=prev|next
   - Returns the previous or next lesson
   - Response format: Same as above
 
3. POST /api/lessons/:lessonId/submit-answer
   - Submits user's answer
   - Request body:
     {
       "selected_option": "string",
       "user_id": "string"
     }
   - Response format:
     {
       "correct": boolean,
       "feedback": "string"
     }
 
NOTES:
- All TODO comments in this file mark places where backend integration is needed
- The bionic text conversion happens on the frontend
- Brown noise audio is handled entirely on the frontend
- Replace dummy data with actual API calls
*/

// ============================================
// Avatar Eye Animation
// Add this code to the end of ADHD.js
// ============================================

/**
 * Eye-following cursor animation
 * Makes the avatar's eyes follow the mouse cursor
 */
(function initEyeAnimation() {
    // Get the eye elements
    const leftEye = document.querySelector('.Left_eye img');
    const rightEye = document.querySelector('.Right_eye img');

    if (!leftEye || !rightEye) {
        console.log('Eye elements not found');
        return;
    }

    // Data for each eye: element and its center coordinates {cx, cy}
    let eyes = [];

    // Current mouse coordinates
    const mouse = { x: window.innerWidth / 2, y: window.innerHeight / 2 };
    let needsUpdate = false;

    // Compute centers for each eye (in page coordinates)
    function computeEyeCenters() {
        eyes = [leftEye, rightEye].map(el => {
            const rect = el.getBoundingClientRect();
            const cx = rect.left + rect.width / 2 + window.scrollX;
            const cy = rect.top + rect.height / 2 + window.scrollY;
            return { el, cx, cy };
        });
    }

    // Call it initially and on resize/scroll
    computeEyeCenters();
    window.addEventListener('resize', computeEyeCenters, { passive: true });
    window.addEventListener('scroll', computeEyeCenters, { passive: true });

    // Mouse move handler
    function onMouseMove(e) {
        mouse.x = e.clientX + window.scrollX;
        mouse.y = e.clientY + window.scrollY;
        needsUpdate = true;
    }

    document.addEventListener('mousemove', onMouseMove, { passive: true });

    // Calculate angle in degrees from (x1,y1) -> (x2,y2)
    function angleBetween(x1, y1, x2, y2) {
        const dx = x2 - x1;
        const dy = y2 - y1;
        const rad = Math.atan2(dy, dx);
        const deg = rad * (180 / Math.PI);
        return deg;
    }

    // Animation loop
    function update() {
        if (needsUpdate) {
            eyes.forEach(({ el, cx, cy }) => {
                const deg = angleBetween(cx, cy, mouse.x, mouse.y);
                // Rotate the eye element so it points toward the cursor
                el.style.transform = `rotate(${deg}deg)`;
            });

            needsUpdate = false;
        }

        requestAnimationFrame(update);
    }

    // Start the animation loop
    requestAnimationFrame(update);

    console.log('Avatar eye animation initialized');
})();


// ============================================
// Power-Up Popup Modal
// ============================================

/**
 * Handles the Power-Up popup modal
 */
function initPowerUpModal() {
    const overlay = document.getElementById('powerupOverlay');
    const modal = document.getElementById('powerupModal');
    const input = document.getElementById('powerupInput');

    // Focus on input when page loads
    setTimeout(() => {
        input.focus();
    }, 300);

    // Handle Enter key press
    input.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            const breakActivity = input.value.trim();

            if (breakActivity) {
                // Store the break activity
                localStorage.setItem('adhd_break_activity', breakActivity);
                console.log('Break activity saved:', breakActivity);

                // Animate modal vanishing into progress bar
                modal.classList.add('vanish');

                // Hide overlay after animation
                setTimeout(() => {
                    overlay.classList.add('hide');

                    // Remove from DOM after fade out
                    setTimeout(() => {
                        overlay.style.display = 'none';
                    }, 500);
                }, 600);

                // TODO: Send to backend
                // sendBreakActivityToBackend(breakActivity);
            } else {
                // Shake animation if empty
                modal.style.animation = 'shake 0.5s';
                setTimeout(() => {
                    modal.style.animation = '';
                }, 500);
            }
        }
    });
}

/**
 * Sends break activity to backend
 * 
 * TODO: Backend Integration
 * Endpoint: POST /api/user/break-activity
 * Body: { activity: string, user_id: string }
 * Returns: { success: boolean }
 */
function sendBreakActivityToBackend(activity) {
    // TODO: Implement backend call
    // const response = await fetch('/api/user/break-activity', {
    //     method: 'POST',
    //     headers: { 'Content-Type': 'application/json' },
    //     body: JSON.stringify({
    //         activity: activity,
    //         user_id: 'current_user_id'
    //     })
    // });
}

// Initialize Power-Up modal on page load
document.addEventListener('DOMContentLoaded', () => {
    initPowerUpModal();
});

// ============================================
// Completion Popup Modal
// ============================================

/**
 * Shows completion popup when progress reaches 100%
 */
function showCompletionPopup() {
    const overlay = document.getElementById('completionOverlay');
    const message = document.getElementById('completionMessage');

    // Get the saved break activity
    const breakActivity = localStorage.getItem('adhd_break_activity') || 'your break';

    // Update message with the break activity
    message.textContent = `Now you can enjoy ${breakActivity}!`;

    // Show the overlay
    overlay.style.display = 'flex';

    // Trigger animation
    setTimeout(() => {
        overlay.classList.add('show');
    }, 100);

    console.log('Task completed! Showing completion popup');
}

/**
 * Call this function when progress reaches 100%
 * Example usage: when all lessons are completed
 * showCompletionPopup();
 */
