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
        
        // Load explanation (no TTS for deaf mode)
        const explanationRequest = {
            user_id: userId,
            session_id: sessionId,
            topic: topicToLoad,
            language: 'en',
            interest_field: 'space', // TODO: Get from user profile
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
            interest_field: 'space'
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
            interest_field: 'space',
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

    } catch (error) {
        console.error('Error loading lesson:', error);
        alert(error.message || 'Failed to load lesson. Please try again.');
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
            interest_field: 'space', // TODO: Get from user profile
            context: state.lessonData?.explanation_text || '',
            tts: false // No TTS for deaf mode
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

    // Start session if not already started
    try {
        const sessionId = await getOrCreateSession();
        state.sessionId = sessionId;
    } catch (error) {
        console.error('Error starting session:', error);
    }

    // Load first lesson (default topic)
    loadLesson();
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
