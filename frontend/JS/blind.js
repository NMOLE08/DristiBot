// ============================================
// ACCESSIBLE BLIND LANDING PAGE - JAVASCRIPT
// Drishtikosh Voice Assistant
// ============================================

// State Management
const state = {
    isListening: false,
    isSpeaking: false,
    uploadedFile: null,
    sessionId: null,
    mediaRecorder: null,
    audioChunks: [],
    currentAudio: null,
    hasGreeted: false,
    languageSelected: false,
    preferredLanguage: null,
    waitingForLanguageSelection: false
};

// DOM Elements
let micBtn, uploadBtn, fileInput, waveformContainer, statusText, srAnnouncements;

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', async function () {
    // Check authentication
    if (!requireAuth()) {
        return;
    }

    initializeElements();
    setupEventListeners();
    
    // Start session
    try {
        const sessionId = await getOrCreateSession();
        state.sessionId = sessionId;
        console.log('Blind mode session started:', sessionId);
        
        // Auto-play greeting after first user interaction (browser policy)
        document.body.addEventListener('click', playInitialGreeting, { once: true });
        document.body.addEventListener('keydown', playInitialGreeting, { once: true });
        
    } catch (error) {
        console.error('Error starting session:', error);
    }
    
    updateStatus('Click anywhere or press any key to start');
    announceToScreenReader('Welcome to Drishtikosh Voice Assistant. Click anywhere or press any key to hear the greeting.');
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

async function startListening() {
    try {
        // Ensure greeting has been played
        if (!state.hasGreeted) {
            await playInitialGreeting();
            return;
        }
        
        // Request microphone access
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        
        state.isListening = true;
        state.audioChunks = [];

        // Create MediaRecorder
        state.mediaRecorder = new MediaRecorder(stream);
        
        state.mediaRecorder.ondataavailable = (event) => {
            if (event.data.size > 0) {
                state.audioChunks.push(event.data);
            }
        };

        state.mediaRecorder.onstop = async () => {
            stream.getTracks().forEach(track => track.stop());
            await processAudioRecording();
        };

        // Start recording
        state.mediaRecorder.start();
        console.log('🎤 Started recording audio');

        // Update UI
        micBtn.classList.add('active');
        micBtn.setAttribute('aria-pressed', 'true');
        micBtn.setAttribute('aria-label', 'Voice assistant active. Press Space or Enter to stop listening.');

        // Update status
        updateStatus('Listening... Speak now');
        announceToScreenReader('Microphone activated. Listening for your voice.');

    } catch (error) {
        console.error('Error accessing microphone:', error);
        alert('Microphone access denied. Please allow microphone access to use voice assistant.');
        state.isListening = false;
    }
}

function stopListening() {
    if (!state.isListening || !state.mediaRecorder) {
        return;
    }

    // Stop recording
    if (state.mediaRecorder.state !== 'inactive') {
        state.mediaRecorder.stop();
    }

    state.isListening = false;

    // Update UI
    micBtn.classList.remove('active');
    micBtn.setAttribute('aria-pressed', 'false');
    micBtn.setAttribute('aria-label', 'Voice assistant. Press Space or Enter to start speaking. Currently inactive.');

    // Update status
    updateStatus('Processing...');
    announceToScreenReader('Stopped listening. Processing your request.');

    console.log('🛑 Stopped recording');
}

/**
 * Play initial greeting automatically (triggered by first user interaction)
 */
async function playInitialGreeting() {
    if (state.hasGreeted) return;
    state.hasGreeted = true;
    
    console.log('Playing initial greeting...');
    updateStatus('Dristi is greeting you...');
    
    try {
        const userId = getUserId();
        const sessionId = state.sessionId;
        
        if (!sessionId) {
            console.error('No session ID available');
            return;
        }
        
        const formData = new FormData();
        formData.append('user_id', userId);
        formData.append('is_first_interaction', 'true');
        formData.append('request_language_selection', 'true');
        
        const response = await apiCall(
            `${CONFIG.ENDPOINTS.BLIND_ASSISTANT}/${sessionId}/blind-assistant`,
            {
                method: 'POST',
                body: formData
            },
            true
        );
        
        console.log('Initial greeting response:', response);
        
        // Mark that we're waiting for language selection
        state.waitingForLanguageSelection = true;
        
        // Play greeting audio
        if (response.audio_url) {
            const audioUrl = `${CONFIG.API_BASE_URL}${response.audio_url}`;
            await playAudioResponse(audioUrl, response.answer);
        } else if (response.answer) {
            announceToScreenReader(response.answer);
        }
        
        // After greeting, prompt user to select language
        setTimeout(() => {
            updateStatus('Press microphone to select your language');
            announceToScreenReader('Please press the microphone button and say English, Hindi, or Kannada to select your language.');
        }, 2000);
        
    } catch (error) {
        console.error('Error playing initial greeting:', error);
        announceToScreenReader('Welcome to Drishtikosh! Press the microphone button to start learning.');
    }
}

/**
 * Send first interaction greeting
 */
async function sendFirstInteractionGreeting() {
    try {
        const userId = getUserId();
        const sessionId = state.sessionId;
        
        if (!sessionId) {
            console.error('No session ID available');
            return;
        }
        
        const formData = new FormData();
        formData.append('user_id', userId);
        formData.append('is_first_interaction', 'true');
        
        updateStatus('Dristi is greeting you...');
        
        const response = await apiCall(
            `${CONFIG.ENDPOINTS.BLIND_ASSISTANT}/${sessionId}/blind-assistant`,
            {
                method: 'POST',
                body: formData
            },
            true
        );
        
        console.log('Greeting response:', response);
        
        // Play greeting audio
        if (response.audio_url) {
            const audioUrl = `${CONFIG.API_BASE_URL}${response.audio_url}`;
            playAudioResponse(audioUrl, response.answer);
        } else if (response.answer) {
            startBotSpeaking(response.answer);
            setTimeout(() => {
                stopBotSpeaking();
            }, response.answer.length * 50);
        }
        
    } catch (error) {
        console.error('Error sending greeting:', error);
        // Fallback greeting
        announceToScreenReader('Welcome to Drishtikosh! Press the microphone button to start learning.');
    }
}

/**
 * Process recorded audio and send to backend
 */
async function processAudioRecording() {
    try {
        if (state.audioChunks.length === 0) {
            console.warn('No audio recorded');
            return;
        }

        // Create audio blob
        const audioBlob = new Blob(state.audioChunks, { type: 'audio/webm' });
        
        // Send to backend
        const userId = getUserId();
        const sessionId = state.sessionId || await getOrCreateSession();
        state.sessionId = sessionId;

        const formData = new FormData();
        formData.append('audio', audioBlob, 'recording.webm');
        formData.append('user_id', userId);
        formData.append('is_language_selection', state.waitingForLanguageSelection ? 'true' : 'false');

        updateStatus('Dristi is thinking...');
        announceToScreenReader('Processing your request with AI...');

        const response = await apiCall(
            `${CONFIG.ENDPOINTS.BLIND_ASSISTANT}/${sessionId}/blind-assistant`,
            {
                method: 'POST',
                body: formData
            },
            true // useFormData
        );

        console.log('Backend response:', response);

        // Handle language confirmation
        if (response.language_confirmed) {
            state.waitingForLanguageSelection = false;
            state.languageSelected = true;
            state.preferredLanguage = response.language;
            console.log(`Language confirmed: ${response.language}`);
        }

        // Display transcript
        if (response.transcript) {
            updateStatus(`You said: ${response.transcript}`);
            announceToScreenReader(`You said: ${response.transcript}`);
        }

        // Play audio response if available
        if (response.audio_url) {
            const audioUrl = `${CONFIG.API_BASE_URL}${response.audio_url}`;
            await playAudioResponse(audioUrl, response.answer);
            
            // After language confirmation, prompt for questions
            if (response.language_confirmed) {
                setTimeout(() => {
                    updateStatus('Press microphone to ask your question');
                }, 1000);
            }
        } else if (response.answer) {
            // If no audio, use TTS or just display text
            startBotSpeaking(response.answer);
            setTimeout(() => {
                stopBotSpeaking();
                if (response.language_confirmed) {
                    updateStatus('Press microphone to ask your question');
                }
            }, response.answer.length * 50); // Rough estimate
        }

    } catch (error) {
        console.error('Error processing audio:', error);
        alert(error.message || 'Failed to process audio. Please try again.');
        updateStatus('Error processing audio. Please try again.');
    }
}

/**
 * Play audio response from backend
 */
function playAudioResponse(audioUrl, text) {
    if (state.currentAudio) {
        state.currentAudio.pause();
        state.currentAudio = null;
    }

    state.currentAudio = new Audio(audioUrl);
    
    // Set playback rate to 0.9x for clearer, more natural speech
    // 1.0 = normal speed, 0.9 = 90% speed (slightly slower)
    // Adjust this value between 0.7-1.0 for desired clarity
    state.currentAudio.playbackRate = 0.9;
    
    startBotSpeaking(text);

    state.currentAudio.onended = () => {
        stopBotSpeaking();
        state.currentAudio = null;
    };

    state.currentAudio.onerror = (error) => {
        console.error('Error playing audio:', error);
        stopBotSpeaking();
        // Fallback: announce text
        announceToScreenReader(text);
    };

    state.currentAudio.play().catch(error => {
        console.error('Error playing audio:', error);
        stopBotSpeaking();
        announceToScreenReader(text);
    });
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
async function handleFileUpload(event) {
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

    try {
        // Upload file to backend
        const userId = getUserId();
        const sessionId = state.sessionId || await getOrCreateSession();
        state.sessionId = sessionId;

        const formData = new FormData();
        formData.append('file', file);
        formData.append('user_id', userId);
        formData.append('session_id', sessionId);

        const response = await apiCall(
            CONFIG.ENDPOINTS.CONTEXT_UPLOAD,
            {
                method: 'POST',
                body: formData
            },
            true // useFormData
        );

        console.log('File uploaded to backend:', response);

        const uploadMessage = `I've received your file: ${file.name}. I'm ready to help you learn from this content. What would you like to know?`;
        startBotSpeaking(uploadMessage);

        setTimeout(() => {
            stopBotSpeaking();
        }, 4000);

    } catch (error) {
        console.error('Error uploading file:', error);
        alert(error.message || 'Failed to upload file. Please try again.');
    }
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
 * Send uploaded file to backend (already integrated in handleFileUpload)
 */
async function sendFileToBackend(file) {
    return handleFileUpload({ target: { files: [file] } });
}

/**
 * Send voice query to backend (already integrated in processAudioRecording)
 */
async function sendVoiceQueryToBackend(query) {
    // This is handled automatically when audio is recorded and processed
    console.log('Voice query will be processed from audio recording');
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
