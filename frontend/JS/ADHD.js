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

        const topicToLoad = topic || state.currentTopic;

        // Get user info for interest_field
        const userMode = getUserMode();

        // Load explanation
        console.log('Loading explanation for topic:', topicToLoad);
        let explanationResponse;
        try {
            const explanationRequest = {
                user_id: userId,
                session_id: sessionId,
                topic: topicToLoad,
                language: 'en',
                interest_field: 'football', // TODO: Get from user profile
                tts: true // Enable TTS for ADHD
            };
            console.log('Explanation request:', explanationRequest);

            explanationResponse = await apiCall(
                CONFIG.ENDPOINTS.BRAIN_EXPLANATION,
                {
                    method: 'POST',
                    body: JSON.stringify(explanationRequest)
                }
            );
            console.log('Explanation loaded successfully:', explanationResponse);
        } catch (error) {
            console.error('Failed to load explanation:', error);
            throw new Error('Failed to load explanation: ' + error.message);
        }

        // Load image
        console.log('Loading image for topic:', topicToLoad);
        let imageResponse;
        try {
            const imageRequest = {
                user_id: userId,
                session_id: sessionId,
                topic: topicToLoad,
                language: 'en',
                interest_field: 'football'
            };
            console.log('Image request:', imageRequest);

            imageResponse = await apiCall(
                CONFIG.ENDPOINTS.BRAIN_IMAGE,
                {
                    method: 'POST',
                    body: JSON.stringify(imageRequest)
                }
            );
            console.log('Image loaded successfully:', imageResponse);
        } catch (error) {
            console.error('Failed to load image:', error);
            // Use fallback image if image generation fails
            imageResponse = { image_url: '../assets/AI_generated_image.png' };
            console.log('Using fallback image');
        }

        // Load quiz
        console.log('Loading quiz for topic:', topicToLoad);
        let quizResponse;
        try {
            const quizRequest = {
                user_id: userId,
                session_id: sessionId,
                topic: topicToLoad,
                explanation_text: explanationResponse.explanation,
                num_questions: 5,
                difficulty: 'medium',
                language: 'en',
                interest_field: 'football',
                tts: true
            };
            console.log('Quiz request:', quizRequest);

            quizResponse = await apiCall(
                CONFIG.ENDPOINTS.BRAIN_QUIZ,
                {
                    method: 'POST',
                    body: JSON.stringify(quizRequest)
                }
            );
            console.log('Quiz loaded successfully:', quizResponse);
        } catch (error) {
            console.error('Failed to load quiz:', error);
            throw new Error('Failed to load quiz: ' + error.message);
        }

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
        state.currentTopic = topicToLoad;
        state.currentQuiz = quizResponse.questions || [];

        // Update UI
        updateLessonUI(lessonData);

        // Play audio if available
        if (lessonData.audio_url) {
            playExplanationAudio(lessonData.audio_url);
        }

    } catch (error) {
        console.error('Error loading lesson:', error);
        console.error('Error details:', {
            message: error.message,
            stack: error.stack,
            userId: getUserId(),
            sessionId: state.sessionId
        });
        alert('Failed to load lesson: ' + (error.message || 'Unknown error') + '\n\nPlease check the console for details.');

        // Load fallback dummy lesson
        console.log('Loading fallback dummy lesson');
        const fallbackLesson = dummyLessons[1];
        if (fallbackLesson) {
            state.lessonData = fallbackLesson;
            updateLessonUI(fallbackLesson);
        }
    }
}

/**
 * Play explanation audio
 */
function playExplanationAudio(audioUrl) {
    // Create audio element and play
    const audio = new Audio(audioUrl);
    audio.play().catch(err => {
        console.error('Error playing audio:', err);
    });
}

/**
 * Load quiz for a specific topic (when explanation is already loaded)
 */
async function loadQuizForTopic(topic) {
    if (!requireAuth()) {
        return;
    }

    try {
        const userId = getUserId();
        const sessionId = state.sessionId || await getOrCreateSession();

        console.log('Loading quiz for topic:', topic);

        const quizRequest = {
            user_id: userId,
            session_id: sessionId,
            topic: topic,
            explanation_text: state.lessonData?.explanation_text || topic,
            num_questions: 5,
            difficulty: 'medium',
            language: 'en',
            interest_field: 'football',
            tts: true
        };

        console.log('Quiz request:', quizRequest);

        const quizResponse = await apiCall(
            CONFIG.ENDPOINTS.BRAIN_QUIZ,
            {
                method: 'POST',
                body: JSON.stringify(quizRequest)
            }
        );

        console.log('Quiz loaded successfully:', quizResponse);

        state.currentQuiz = quizResponse.questions || [];

        // Update UI with first question if available
        if (quizResponse.questions && quizResponse.questions.length > 0) {
            const firstQuestion = quizResponse.questions[0];
            const mcq = {
                question: firstQuestion.question,
                options: Object.entries(firstQuestion.options).map(([id, text]) => ({
                    id: id,
                    text: text
                })),
                correct_answer: firstQuestion.correct_option,
                explanation: firstQuestion.explanation
            };

            // Update state
            if (state.lessonData) {
                state.lessonData.mcq = mcq;
            }

            // Update quiz UI
            updateMCQ(mcq);
        }

    } catch (error) {
        console.error('Error loading quiz:', error);
        console.error('Quiz error details:', {
            message: error.message,
            userId: getUserId(),
            sessionId: state.sessionId,
            topic: topic
        });
        // Don't show alert, just log - quiz is optional
        console.log('Quiz generation failed, continuing without quiz');
    }
}

/**
 * Updates the UI with lesson data
 */
function updateLessonUI(data) {
    console.log('Updating UI with:', data);

    // Update visual (Image or Video)
    const lessonImage = document.getElementById('lessonImage');
    const videoContainer = document.getElementById('videoContainer');

    if (data.youtube_url) {
        // Show video
        if (lessonImage) lessonImage.style.display = 'none';
        if (videoContainer) {
            videoContainer.style.display = 'block';

            // Extract video ID
            const videoId = extractVideoId(data.youtube_url);
            if (videoId) {
                videoContainer.innerHTML = `
                    <iframe 
                        width="100%" 
                        height="100%" 
                        src="https://www.youtube.com/embed/${videoId}?autoplay=1&mute=0" 
                        frameborder="0" 
                        allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" 
                        allowfullscreen>
                    </iframe>
                `;
            } else {
                videoContainer.innerHTML = '<p style="text-align:center; padding:20px;">Invalid Video URL</p>';
            }
        }
    } else {
        // Show image
        if (videoContainer) videoContainer.style.display = 'none';
        if (lessonImage) {
            lessonImage.style.display = 'block';
            if (data.image_url) {
                lessonImage.src = data.image_url;
            }
        }
    }

    // Convert and display bionic text
    if (data.explanation_text) {
        const bionicHTML = bionicText(data.explanation_text, 0.35);
        bionicTextArea.innerHTML = bionicHTML;
    }

    // Update MCQ
    updateMCQ(data.mcq);

    // Reset selected option
    state.selectedOption = null;

    // Play audio if available
    if (data.audio_url) {
        playExplanationAudio(data.audio_url);
    }
}

/**
 * Extract YouTube Video ID
 */
function extractVideoId(url) {
    if (!url) return null;
    const regExp = /^.*(youtu.be\/|v\/|u\/\w\/|embed\/|watch\?v=|&v=)([^#&?]*).*/;
    const match = url.match(regExp);
    return (match && match[2].length === 11) ? match[2] : null;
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

        const userId = getUserId();
        const sessionId = await getOrCreateSession();
        state.sessionId = sessionId;

        // Use brain explanation endpoint for cheat code queries
        const explanationRequest = {
            user_id: userId,
            session_id: sessionId,
            topic: query,
            language: 'en',
            interest_field: 'football', // TODO: Get from user profile
            context: state.lessonData?.explanation_text || '',
            tts: true
        };

        const response = await apiCall(
            CONFIG.ENDPOINTS.BRAIN_EXPLANATION,
            {
                method: 'POST',
                body: JSON.stringify(explanationRequest)
            }
        );

        // Display the response in the bionic text area
        const bionicHTML = bionicText(response.explanation, 0.35);
        bionicTextArea.innerHTML = bionicHTML;

        // Play audio if available
        if (response.audio_url) {
            playExplanationAudio(response.audio_url);
        }

        // Clear the input
        cheatCodeInput.value = '';

        console.log('Cheat code response displayed');

    } catch (error) {
        console.error('Error submitting cheat code:', error);
        alert(error.message || 'Failed to get AI response. Please try again.');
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
    console.log('ADHD Learning Page Loaded');

    // Check authentication
    if (!requireAuth()) {
        return;
    }

    // Initialize audio
    initAudio();

    // Start session if not already started
    try {
        const sessionId = await getOrCreateSession();
        state.sessionId = sessionId;
    } catch (error) {
        console.error('Error starting session:', error);
    }

    // Check if there's a saved explanation from Upload page
    const savedExplanation = localStorage.getItem('last_explanation');
    if (savedExplanation) {
        try {
            const explanationData = JSON.parse(savedExplanation);
            console.log('Found saved explanation:', explanationData);

            // Use the topic from saved explanation
            if (explanationData.topic) {
                state.currentTopic = explanationData.topic;
                console.log('Using topic from Upload page:', state.currentTopic);
            }

            // If we have a complete explanation, use it directly
            if (explanationData.explanation) {
                console.log('Using saved explanation data directly');

                const lessonData = {
                    explanation_text: explanationData.explanation,
                    audio_url: explanationData.audio_url,
                    mcq: null // Will load quiz separately
                };

                if (explanationData.isVideo && explanationData.youtube_url) {
                    lessonData.youtube_url = explanationData.youtube_url;
                } else {
                    lessonData.image_url = '../assets/AI_generated_image.png';
                }

                state.lessonData = lessonData;
                updateLessonUI(lessonData);

                // Now load the quiz
                loadQuizForTopic(state.currentTopic);

                // Clear the saved explanation
                localStorage.removeItem('last_explanation');
                return;
            }
        } catch (error) {
            console.error('Error parsing saved explanation:', error);
        }
    }

    // Load first lesson (default topic or from state)
    console.log('Loading lesson for topic:', state.currentTopic);
    loadLesson();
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
                // Calculate angle
                const dx = mouse.x - cx;
                const dy = mouse.y - cy;
                const angle = Math.atan2(dy, dx);

                // Calculate distance, capped at a maximum radius (e.g., 5px)
                const maxRadius = 5;
                const distance = Math.min(Math.hypot(dx, dy), maxRadius);

                // Calculate new position
                const x = Math.cos(angle) * distance;
                const y = Math.sin(angle) * distance;

                // Move the eye element
                el.style.transform = `translate(${x}px, ${y}px)`;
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
