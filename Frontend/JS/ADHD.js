// ============================================
// ADHD Learning Page - JavaScript
// ============================================

// State Management
const state = {
    currentLessonId: 1,
    audioPlaying: false,
    selectedOption: null,
    lessonData: null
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
 * @param {number} lessonId - The ID of the lesson to load
 * 
 * TODO: Backend Integration
 * Endpoint: GET /api/lessons/:lessonId
 * Returns: { image_url, explanation_text, mcq: { question, options, correct_answer } }
 */
async function loadLesson(lessonId) {
    try {
        // TODO: Replace with actual API call
        // const response = await fetch(`/api/lessons/${lessonId}`);
        // const data = await response.json();

        // Using dummy data for now
        const data = dummyLessons[lessonId] || dummyLessons[1];

        state.lessonData = data;
        state.currentLessonId = lessonId;

        // Update UI
        updateLessonUI(data);

    } catch (error) {
        console.error('Error loading lesson:', error);
        // TODO: Show error message to user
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
 * Submits the selected answer to backend
 * 
 * TODO: Backend Integration
 * Endpoint: POST /api/lessons/:lessonId/submit-answer
 * Body: { selected_option: string, user_id: string }
 * Returns: { correct: boolean, feedback: string }
 */
async function submitAnswer(selectedOption) {
    try {
        // TODO: Replace with actual API call
        // const response = await fetch(`/api/lessons/${state.currentLessonId}/submit-answer`, {
        //     method: 'POST',
        //     headers: { 'Content-Type': 'application/json' },
        //     body: JSON.stringify({
        //         selected_option: selectedOption,
        //         user_id: 'current_user_id' // TODO: Get from auth
        //     })
        // });
        // const result = await response.json();

        // For now, just check against dummy data
        const isCorrect = selectedOption === state.lessonData.mcq.correct_answer;
        console.log(`Answer ${selectedOption} is ${isCorrect ? 'correct' : 'incorrect'}`);

        // TODO: Show feedback to user

    } catch (error) {
        console.error('Error submitting answer:', error);
    }
}

// ============================================
// Navigation
// ============================================

/**
 * Navigates to previous lesson
 * 
 * TODO: Backend Integration
 * Endpoint: GET /api/lessons/:lessonId/navigate?direction=prev
 * Returns: { lesson_id, image_url, explanation_text, mcq }
 */
function navigatePrev() {
    // TODO: Replace with actual API call
    // For now, just decrement lesson ID
    const prevId = Math.max(1, state.currentLessonId - 1);
    if (prevId !== state.currentLessonId) {
        loadLesson(prevId);
    }
}

/**
 * Navigates to next lesson
 * 
 * TODO: Backend Integration
 * Endpoint: GET /api/lessons/:lessonId/navigate?direction=next
 * Returns: { lesson_id, image_url, explanation_text, mcq }
 */
function navigateNext() {
    // TODO: Replace with actual API call
    // For now, just increment lesson ID
    const nextId = state.currentLessonId + 1;
    loadLesson(nextId);
}

// ============================================
// Cheat Code / AI Help System
// ============================================

/**
 * Submits cheat code query to Google AI / Vertex AI
 * 
 * TODO: Backend Integration
 * Endpoint: POST /api/ai/cheat-code
 * Body: { query: string, lesson_id: number, user_id: string }
 * Returns: { response: string, success: boolean }
 */
async function submitCheatCode(query) {
    try {
        console.log('Submitting cheat code query:', query);

        // TODO: Replace with actual API call to Google AI / Vertex AI
        // const response = await fetch('/api/ai/cheat-code', {
        //     method: 'POST',
        //     headers: { 'Content-Type': 'application/json' },
        //     body: JSON.stringify({
        //         query: query,
        //         lesson_id: state.currentLessonId,
        //         user_id: 'current_user_id', // TODO: Get from auth
        //         context: state.lessonData?.explanation_text || ''
        //     })
        // });
        // const data = await response.json();

        // For now, show a placeholder response
        const placeholderResponse = `AI Response: I understand you're asking about "${query}". This feature will connect to Google AI/Vertex AI to provide helpful explanations and hints!`;

        // Display the response in the bionic text area
        const bionicHTML = bionicText(placeholderResponse, 0.35);
        bionicTextArea.innerHTML = bionicHTML;

        // Clear the input
        cheatCodeInput.value = '';

        // TODO: Show success message to user
        console.log('Cheat code response displayed');

    } catch (error) {
        console.error('Error submitting cheat code:', error);
        // TODO: Show error message to user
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

document.addEventListener('DOMContentLoaded', () => {
    console.log('ADHD Learning Page Loaded');

    // Initialize audio
    initAudio();

    // Load first lesson
    loadLesson(1);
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

// ============================================
// Eye Tracker Alert System Integration
// ============================================

/**
 * Connects to eye tracker backend via Server-Sent Events
 * Shows refocus popup when user looks away for >20 seconds
 */
function initEyeTrackerAlerts() {
    const overlay = document.getElementById('refocusOverlay');
    const modal = document.getElementById('refocusModal');

    if (!overlay || !modal) {
        console.log('Refocus popup elements not found');
        return;
    }

    // Connect to Flask backend SSE endpoint
    const eventSource = new EventSource('http://localhost:5000/events');

    eventSource.onopen = () => {
        console.log('✓ Connected to eye tracker alert system');
    };

    eventSource.onmessage = (event) => {
        try {
            const data = JSON.parse(event.data);

            if (data.type === 'connected') {
                console.log('Eye tracker backend:', data.message);
            } else if (data.type === 'off_screen') {
                console.log(`Refocus alert received: off-screen for ${data.duration}s`);
                showRefocusPopup();
            }
        } catch (e) {
            console.error('Error parsing alert:', e);
        }
    };

    eventSource.onerror = (error) => {
        console.log('Eye tracker backend not available (this is normal if not running)');
        // Don't show error to user - backend is optional
        eventSource.close();
    };

    console.log('Eye tracker alert system initialized');
}

/**
 * Shows the refocus popup with animation
 */
function showRefocusPopup() {
    const overlay = document.getElementById('refocusOverlay');

    // Show overlay
    overlay.style.display = 'flex';

    // Trigger animation
    setTimeout(() => {
        overlay.classList.add('show');
    }, 100);

    // Auto-hide after 15 seconds
    setTimeout(() => {
        hideRefocusPopup();
    }, 15000);
}

/**
 * Hides the refocus popup with animation
 */
function hideRefocusPopup() {
    const overlay = document.getElementById('refocusOverlay');

    // Fade out
    overlay.classList.remove('show');

    // Remove from display after animation
    setTimeout(() => {
        overlay.style.display = 'none';
    }, 500);
}

// Initialize eye tracker alerts when page loads
document.addEventListener('DOMContentLoaded', () => {
    initEyeTrackerAlerts();
});
