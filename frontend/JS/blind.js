// ============================================
// ACCESSIBLE BLIND LANDING PAGE - JAVASCRIPT
// Drishtikosh Voice Assistant
// ============================================

// State Management
const state = {
    isListening: false,
    isSpeaking: false,
    uploadedFile: null
};

// DOM Elements
let micBtn, uploadBtn, fileInput, waveformContainer, statusText, srAnnouncements;

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', function () {
    initializeElements();
    setupEventListeners();
    announceToScreenReader('Welcome to Drishtikosh Voice Assistant. Press Tab to navigate, Space or Enter to activate controls.');
});

// ============================================
// INITIALIZATION
// ============================================
function initializeElements() {
    micBtn = document.getElementById('micBtn');
    uploadBtn = document.getElementById('uploadBtn');
    fileInput = document.getElementById('fileInput');
    waveformContainer = document.getElementById('waveformContainer');
    statusText = document.getElementById('statusText');
    srAnnouncements = document.getElementById('sr-announcements');

    console.log('Drishtikosh Voice Assistant initialized');
}

// ============================================
// EVENT LISTENERS
// ============================================
function setupEventListeners() {
    // Microphone button
    micBtn.addEventListener('click', toggleVoiceAssistant);

    // Keyboard support for microphone
    micBtn.addEventListener('keydown', function (e) {
        if (e.key === ' ' || e.key === 'Enter') {
            e.preventDefault();
            toggleVoiceAssistant();
        }
    });

    // Upload button
    uploadBtn.addEventListener('click', function () {
        fileInput.click();
    });

    // File input change
    fileInput.addEventListener('change', handleFileUpload);

    // Global keyboard shortcuts
    document.addEventListener('keydown', function (e) {
        // Space key for quick mic activation (when not in input)
        if (e.key === ' ' && e.target === document.body) {
            e.preventDefault();
            toggleVoiceAssistant();
        }
    });
}

// ============================================
// VOICE ASSISTANT FUNCTIONS
// ============================================
function toggleVoiceAssistant() {
    if (state.isListening) {
        stopListening();
    } else {
        startListening();
    }
}

function startListening() {
    state.isListening = true;

    // Update UI
    micBtn.classList.add('active');
    micBtn.setAttribute('aria-pressed', 'true');
    micBtn.setAttribute('aria-label', 'Voice assistant active. Press Space or Enter to stop listening.');

    // Update status
    updateStatus('Listening... Speak now');
    announceToScreenReader('Microphone activated. Listening for your voice.');

    // TODO: Backend integration - Start Speech-to-Text
    // This is where you'll call your backend STT service
    console.log('🎤 Started listening for voice input');

    // Simulate listening (remove this when integrating backend)
    simulateListening();
}

function stopListening() {
    state.isListening = false;

    // Update UI
    micBtn.classList.remove('active');
    micBtn.setAttribute('aria-pressed', 'false');
    micBtn.setAttribute('aria-label', 'Voice assistant. Press Space or Enter to start speaking. Currently inactive.');

    // Update status
    updateStatus('Processing...');
    announceToScreenReader('Stopped listening. Processing your request.');

    // TODO: Backend integration - Stop Speech-to-Text
    console.log('🛑 Stopped listening');

    // Simulate processing and response
    setTimeout(() => {
        simulateBotResponse();
    }, 1000);
}

function simulateListening() {
    // Simulate listening for 3 seconds
    setTimeout(() => {
        if (state.isListening) {
            stopListening();
        }
    }, 3000);
}

function simulateBotResponse() {
    // This simulates the bot speaking
    // In production, this will be triggered by your backend TTS
    const responses = [
        'Hello! How can I help you learn today?',
        'I\'m ready to assist you with your learning materials.',
        'Please upload a document or ask me a question.',
        'I\'m here to make learning accessible for you.'
    ];

    const randomResponse = responses[Math.floor(Math.random() * responses.length)];

    startBotSpeaking(randomResponse);

    // Simulate speech duration
    setTimeout(() => {
        stopBotSpeaking();
    }, 3000);
}

// ============================================
// BOT SPEAKING FUNCTIONS (TTS)
// ============================================
function startBotSpeaking(text) {
    state.isSpeaking = true;

    // Show waveform animation
    waveformContainer.classList.add('active');

    // Update status
    updateStatus('Dristi is speaking...');
    announceToScreenReader(text);

    // TODO: Backend integration - Start Text-to-Speech
    console.log('🔊 Bot speaking:', text);
}

function stopBotSpeaking() {
    state.isSpeaking = false;

    // Hide waveform animation
    waveformContainer.classList.remove('active');

    // Update status
    updateStatus('Press the microphone or Space key to start');

    console.log('🔇 Bot stopped speaking');
}

// ============================================
// FILE UPLOAD FUNCTIONS
// ============================================
function handleFileUpload(event) {
    const file = event.target.files[0];

    if (!file) {
        return;
    }

    state.uploadedFile = file;

    // Announce to screen reader
    const fileInfo = `File uploaded: ${file.name}, size: ${formatFileSize(file.size)}`;
    announceToScreenReader(fileInfo);

    // Update status
    updateStatus(`Uploaded: ${file.name}`);

    // TODO: Backend integration - Send file to backend for processing
    console.log('📁 File uploaded:', file.name, file.type, file.size);

    // Simulate bot response about the upload
    setTimeout(() => {
        const uploadMessage = `I've received your file: ${file.name}. I'm ready to help you learn from this content. What would you like to know?`;
        startBotSpeaking(uploadMessage);

        setTimeout(() => {
            stopBotSpeaking();
        }, 4000);
    }, 1000);
}

function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}

// ============================================
// ACCESSIBILITY FUNCTIONS
// ============================================
function updateStatus(message) {
    if (statusText) {
        statusText.textContent = message;
    }
}

function announceToScreenReader(message) {
    if (srAnnouncements) {
        srAnnouncements.textContent = message;

        // Clear after announcement
        setTimeout(() => {
            srAnnouncements.textContent = '';
        }, 1000);
    }
}

// ============================================
// BACKEND INTEGRATION HOOKS
// ============================================

/**
 * Call this function when your backend STT service starts
 */
function onBackendSTTStart() {
    startListening();
}

/**
 * Call this function when your backend STT service stops
 * @param {string} transcribedText - The text transcribed from speech
 */
function onBackendSTTComplete(transcribedText) {
    console.log('Transcribed text:', transcribedText);
    stopListening();
    // Process the transcribed text with your backend
}

/**
 * Call this function when your backend TTS service starts speaking
 * @param {string} textToSpeak - The text that will be spoken
 */
function onBackendTTSStart(textToSpeak) {
    startBotSpeaking(textToSpeak);
}

/**
 * Call this function when your backend TTS service finishes speaking
 */
function onBackendTTSComplete() {
    stopBotSpeaking();
}

/**
 * Call this function to send uploaded file to backend
 * @param {File} file - The uploaded file
 */
async function sendFileToBackend(file) {
    // TODO: Implement your backend API call here
    console.log('Sending file to backend:', file.name);

    // Example:
    // const formData = new FormData();
    // formData.append('file', file);
    // const response = await fetch('/api/upload', {
    //     method: 'POST',
    //     body: formData
    // });
    // return response.json();
}

/**
 * Call this function to send voice query to backend
 * @param {string} query - The user's voice query
 */
async function sendVoiceQueryToBackend(query) {
    // TODO: Implement your backend API call here
    console.log('Sending query to backend:', query);

    // Example:
    // const response = await fetch('/api/query', {
    //     method: 'POST',
    //     headers: { 'Content-Type': 'application/json' },
    //     body: JSON.stringify({ query })
    // });
    // return response.json();
}

// ============================================
// EXPORT FUNCTIONS FOR BACKEND INTEGRATION
// ============================================
window.DrishtiVoiceAssistant = {
    onSTTStart: onBackendSTTStart,
    onSTTComplete: onBackendSTTComplete,
    onTTSStart: onBackendTTSStart,
    onTTSComplete: onBackendTTSComplete,
    sendFile: sendFileToBackend,
    sendQuery: sendVoiceQueryToBackend
};

console.log('✅ Drishtikosh Voice Assistant ready for backend integration');
