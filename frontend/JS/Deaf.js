// ============================================
// Deaf Learning Page - JavaScript
// ============================================

// State Management
const state = {
    currentLessonId: 1,
    selectedOption: null,
    lessonData: null,
    sessionId: null,
    currentTopic: 'Newton\'s laws', // Default topic
    currentQuiz: null
};

// DOM Elements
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
            tts: false  // Deaf mode: TTS disabled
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

        // Load explanation (no TTS for deaf mode)
        const explanationRequest = {
            user_id: userId,
            session_id: sessionId,
            topic: topicToLoad,
            language: 'en',
            interest_field: interestField,
            tts: false // No TTS for deaf mode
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

        // Load quiz (no TTS for deaf mode)
        const quizRequest = {
            user_id: userId,
            session_id: sessionId,
            topic: topicToLoad,
            explanation_text: explanationResponse.explanation,
            num_questions: 5,
            difficulty: 'medium',
            language: 'en',
            interest_field: interestField,
            tts: false // No TTS for deaf mode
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
            mcq: quizResponse.questions && quizResponse.questions.length > 0 ? {
                image_url: data.image_url || '../assets/AI_generated_image.png',
                explanation_text: data.explanation || 'No explanation available',
                mcq: {
                    question: data.quiz?.question || 'Loading quiz...',
                    options: data.quiz?.options || [
                        { id: 'A', text: 'Option A' },
                        { id: 'B', text: 'Option B' },
                        { id: 'C', text: 'Option C' },
                        { id: 'D', text: 'Option D' }
                    ],
                    correct_answer: data.quiz?.correct_answer || 'A'
                }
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

    function navigatePrev() {
        // For now, reload current lesson
        loadLesson(state.currentTopic);
    }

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

    async function submitCheatCode(query) {
        if (!requireAuth()) {
            return;
        }

        try {
            console.log('Submitting cheat code query:', query);

            const userId = getUserId();
            const sessionId = await getOrCreateSession();
            state.sessionId = sessionId;

            // Use brain explanation endpoint for cheat code queries (no TTS for deaf mode)
            const explanationRequest = {
                user_id: userId,
                session_id: sessionId,
                topic: query,
                language: 'en',
                const authToken = localStorage.getItem('auth_token');
                const sessionId = localStorage.getItem('current_session_id');

                if(!authToken) {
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

                if(!response.ok) {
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
    console.log('Deaf Learning Page Loaded');

    // Check authentication
    if (!requireAuth()) {
        return;
    }

    // Check if we have context from Upload.html
    const lastExplanation = localStorage.getItem('last_explanation');
    if (lastExplanation) {
        try {
            const explanation = JSON.parse(lastExplanation);
            // Use the explanation data if available
            console.log('Using explanation from Upload:', explanation);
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
            console.error('Error parsing stored explanation:', error);
        }
    }

    // Start session if not already started
    try {
        const sessionId = await getOrCreateSession();
        state.sessionId = sessionId;
    } catch (error) {
        console.error('Error starting session:', error);
    }

    // Load first lesson (default topic or from context)
    // If we already have explanation from Upload, just load image and quiz
    if (lastExplanation && state.lessonData?.explanation_text) {
        loadLessonWithoutExplanation();
    } else {
        loadLesson();
    }
});

// ============================================
// Avatar Eye Animation
// ============================================

(function initEyeAnimation() {
    const leftEye = document.querySelector('.Left_eye img');
    const rightEye = document.querySelector('.Right_eye img');

    if (!leftEye || !rightEye) {
        return;
    }

    let eyes = [];
    const mouse = { x: window.innerWidth / 2, y: window.innerHeight / 2 };
    let needsUpdate = false;

    function computeEyeCenters() {
        eyes = [leftEye, rightEye].map(el => {
            const rect = el.getBoundingClientRect();
            const cx = rect.left + rect.width / 2 + window.scrollX;
            const cy = rect.top + rect.height / 2 + window.scrollY;
            return { el, cx, cy };
        });
    }

    computeEyeCenters();
    window.addEventListener('resize', computeEyeCenters, { passive: true });
    window.addEventListener('scroll', computeEyeCenters, { passive: true });

    function onMouseMove(e) {
        mouse.x = e.clientX + window.scrollX;
        mouse.y = e.clientY + window.scrollY;
        needsUpdate = true;
    }

    document.addEventListener('mousemove', onMouseMove, { passive: true });

    function angleBetween(x1, y1, x2, y2) {
        const dx = x2 - x1;
        const dy = y2 - y1;
        const rad = Math.atan2(dy, dx);
        const deg = rad * (180 / Math.PI);
        return deg;
    }

    function update() {
        if (needsUpdate) {
            eyes.forEach(({ el, cx, cy }) => {
                const deg = angleBetween(cx, cy, mouse.x, mouse.y);
                el.style.transform = `rotate(${deg}deg)`;
            });

            needsUpdate = false;
        }

        requestAnimationFrame(update);
    }

    requestAnimationFrame(update);
})();


// ============================================
// Power-Up Popup Modal
// ============================================

function initPowerUpModal() {
    const overlay = document.getElementById('powerupOverlay');
    const modal = document.getElementById('powerupModal');
    const input = document.getElementById('powerupInput');

    setTimeout(() => {
        input.focus();
    }, 300);

    input.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            const breakActivity = input.value.trim();

            if (breakActivity) {
                localStorage.setItem('deaf_break_activity', breakActivity);
                console.log('Break activity saved:', breakActivity);

                modal.classList.add('vanish');

                setTimeout(() => {
                    overlay.classList.add('hide');
                    setTimeout(() => {
                        overlay.style.display = 'none';
                    }, 500);
                }, 600);
            } else {
                modal.style.animation = 'shake 0.5s';
                setTimeout(() => {
                    modal.style.animation = '';
                }, 500);
            }
        }
    });
}

document.addEventListener('DOMContentLoaded', () => {
    initPowerUpModal();
});

// ============================================
// Completion Popup Modal
// ============================================

function showCompletionPopup() {
    const overlay = document.getElementById('completionOverlay');
    const message = document.getElementById('completionMessage');

    const breakActivity = localStorage.getItem('deaf_break_activity') || 'your break';

    message.textContent = `Now you can enjoy ${breakActivity}!`;

    overlay.style.display = 'flex';

    setTimeout(() => {
        overlay.classList.add('show');
    }, 100);
}
