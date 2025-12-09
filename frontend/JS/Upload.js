// ============================================
// Upload Page - JavaScript
// ============================================

// State Management
const state = {
    selectedFile: null,
    currentChatId: null,
    sessionId: null
};

// Check authentication on page load
document.addEventListener('DOMContentLoaded', () => {
    console.log('Upload page loaded');
    console.log('User ID:', getUserId());
    console.log('User Mode:', getUserMode());
    console.log('Session ID:', getSessionId());

    if (!getUserId()) {
        console.warn('No user ID found - user may not be logged in');
        alert('Please log in to continue');
        window.location.href = '/Html/Login.html';
    }
});

// DOM Elements
const uploadBtn = document.getElementById('uploadBtn');
const fileInput = document.getElementById('fileInput');
const selectedFileDiv = document.getElementById('selectedFile');
const fileNameSpan = document.getElementById('fileName');
const removeFileBtn = document.getElementById('removeFileBtn');
const promptInput = document.getElementById('promptInput');
const submitBtn = document.getElementById('submitBtn');
const chatsList = document.getElementById('chatsList');

// ============================================
// File Upload Handling
// ============================================

/**
 * Triggers file input click when upload button is clicked
 */
uploadBtn.addEventListener('click', () => {
    fileInput.click();
});

/**
 * Handles file selection
 */
fileInput.addEventListener('change', (e) => {
    const file = e.target.files[0];
    if (file) {
        state.selectedFile = file;
        displaySelectedFile(file);
    }
});

/**
 * Displays the selected file name
 */
function displaySelectedFile(file) {
    fileNameSpan.textContent = file.name;
    selectedFileDiv.style.display = 'flex';
}

/**
 * Removes the selected file
 */
removeFileBtn.addEventListener('click', () => {
    state.selectedFile = null;
    fileInput.value = '';
    selectedFileDiv.style.display = 'none';
    fileNameSpan.textContent = '';
});

// ============================================
// Prompt Input Handling
// ============================================

/**
 * Auto-resize textarea as user types
 */
promptInput.addEventListener('input', () => {
    promptInput.style.height = 'auto';
    promptInput.style.height = promptInput.scrollHeight + 'px';

    // Enable/disable submit button based on input
    updateSubmitButton();
});

/**
 * Handle Enter key to submit (Shift+Enter for new line)
 */
promptInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        submitPrompt();
    }
});

/**
 * Updates submit button state
 */
function updateSubmitButton() {
    const hasContent = promptInput.value.trim().length > 0 || state.selectedFile !== null;
    submitBtn.disabled = !hasContent;
}

// ============================================
// Submit Handling
// ============================================

/**
 * Handles submit button click
 */
submitBtn.addEventListener('click', submitPrompt);

/**
 * Submits the prompt and/or file to backend
 */
async function submitPrompt() {
    const prompt = promptInput.value.trim();

    // Validate input
    if (!prompt && !state.selectedFile) {
        console.log('No prompt or file to submit');
        return;
    }

    // Check authentication
    if (!requireAuth()) {
        return;
    }

    try {
        // Disable submit button during processing
        submitBtn.disabled = true;
        submitBtn.textContent = 'Processing...';

        const userId = getUserId();
        if (!userId) {
            throw new Error('User not authenticated. Please login.');
        }

        // Get or create session
        if (!state.sessionId) {
            console.log('Creating new session for user:', userId);
            try {
                const session = await startSession();
                console.log('Session created:', session);
                state.sessionId = session.id;
                setSessionId(session.id);
            } catch (sessionError) {
                console.error('Failed to create session:', sessionError);
                throw new Error('Failed to create session: ' + sessionError.message);
            }
        }

        console.log('Submitting:', {
            prompt: prompt,
            file: state.selectedFile ? state.selectedFile.name : 'No file',
            sessionId: state.sessionId,
            userId: userId
        });

        // Handle file upload if file is selected
        if (state.selectedFile) {
            console.log('Uploading file:', state.selectedFile.name);
            const formData = new FormData();
            formData.append('file', state.selectedFile);
            formData.append('user_id', userId);
            formData.append('session_id', state.sessionId);
            if (prompt) {
                formData.append('description', prompt);
            }

            // Upload file to context endpoint
            try {
                const uploadResponse = await apiCall(
                    CONFIG.ENDPOINTS.CONTEXT_UPLOAD,
                    {
                        method: 'POST',
                        body: formData
                    },
                    true // useFormData = true
                );
                console.log('File uploaded successfully:', uploadResponse);
            } catch (uploadError) {
                console.error('File upload failed:', uploadError);
                throw new Error('File upload failed: ' + uploadError.message);
            }
        }

        // If there's a prompt, get explanation from brain
        if (prompt) {
            console.log('Requesting explanation for:', prompt);
            const userMode = getUserMode();
            const user = await getUserInfo(); // We'll need to get user info for interest_field

            // Check if input is a YouTube URL
            const isYoutube = /^(https?:\/\/)?(www\.)?(youtube\.com|youtu\.be)\/.+$/.test(prompt);

            let responseData;

            if (isYoutube) {
                console.log('Detected YouTube URL');
                const videoRequest = {
                    user_id: userId,
                    session_id: state.sessionId,
                    youtube_url: prompt,
                    language: 'en',
                    interest_field: user?.interest_field || 'general',
                    tts: userMode === 'adhd'
                };

                console.log('Video explanation request:', videoRequest);

                try {
                    responseData = await apiCall(
                        CONFIG.ENDPOINTS.BRAIN_VIDEO_EXPLANATION,
                        {
                            method: 'POST',
                            body: JSON.stringify(videoRequest)
                        }
                    );
                    // Add topic for consistency with regular explanation
                    responseData.topic = "Video Analysis";
                    responseData.isVideo = true;
                    console.log('Video explanation received:', responseData);
                } catch (videoError) {
                    console.error('Video explanation failed:', videoError);
                    throw new Error('Failed to analyze video: ' + videoError.message);
                }
            } else {
                // Regular text explanation
                const explanationRequest = {
                    user_id: userId,
                    session_id: state.sessionId,
                    topic: prompt,
                    language: 'en', // TODO: Get from user preferences
                    interest_field: user?.interest_field || 'general',
                    tts: userMode === 'adhd' // Enable TTS for ADHD mode
                };

                console.log('Explanation request:', explanationRequest);

                try {
                    responseData = await apiCall(
                        CONFIG.ENDPOINTS.BRAIN_EXPLANATION,
                        {
                            method: 'POST',
                            body: JSON.stringify(explanationRequest)
                        }
                    );
                    responseData.isVideo = false;
                    console.log('Explanation received successfully:', responseData);
                } catch (explanationError) {
                    console.error('Explanation request failed:', explanationError);
                    throw new Error('Failed to get explanation: ' + explanationError.message);
                }
            }

            // Store explanation for later use
            localStorage.setItem('last_explanation', JSON.stringify(responseData));
        }

        // Clear form
        clearForm();

        // Show success message
        alert('Your request has been processed successfully!');

        // Redirect based on mode
        const userMode = getUserMode();
        console.log('Redirecting to mode:', userMode);

        if (userMode === 'blind') {
            window.location.href = '/Html/Blind.html';
        } else if (userMode === 'deaf') {
            window.location.href = '/Html/Deaf.html';
        } else if (userMode === 'adhd') {
            window.location.href = '/Html/ADHD.html';
        } else {
            // Default fallback
            window.location.href = '/Html/ADHD.html';
        }
    } catch (error) {
        console.error('Error submitting prompt:', error);
        alert(error.message || 'An error occurred. Please try again.');
    } finally {
        // Re-enable submit button
        submitBtn.disabled = false;
        submitBtn.innerHTML = '<svg class="submit-icon" viewBox="0 0 24 24" fill="currentColor"><path d="M2.01 21L23 12 2.01 3 2 10l15 2-15 2z" /></svg>';
        updateSubmitButton();
    }
}

/**
 * Get user info from backend (for interest_field, etc.)
 * TODO: Create a user info endpoint or use existing user endpoint
 */
async function getUserInfo() {
    // For now, return default values
    // In production, this would fetch from /users/{user_id}
    return {
        interest_field: 'general',
        preferred_language: 'en'
    };
}

/**
 * Clears the form after submission
 */
function clearForm() {
    promptInput.value = '';
    promptInput.style.height = 'auto';
    state.selectedFile = null;
    fileInput.value = '';
    selectedFileDiv.style.display = 'none';
    fileNameSpan.textContent = '';
    updateSubmitButton();
}

// ============================================
// Past Chats Management
// ============================================

/**
 * Fetches past chats from backend
 * 
 * TODO: Backend Integration
 * Endpoint: GET /api/chats
 * Query: user_id (from auth)
 * Returns: {
 *   chats: [
 *     {
 *       id: string,
 *       title: string,
 *       timestamp: string,
 *       preview: string
 *     }
 *   ]
 * }
 */
async function loadPastChats() {
    try {
        // TODO: Replace with actual API call
        // const response = await fetch('/api/chats?user_id=current_user_id');
        // const data = await response.json();

        // For now, no chats to display
        const data = { chats: [] };

        if (data.chats && data.chats.length > 0) {
            displayChats(data.chats);
        }

    } catch (error) {
        console.error('Error loading chats:', error);
    }
}

/**
 * Displays chats in the sidebar
 */
function displayChats(chats) {
    chatsList.innerHTML = '';

    chats.forEach(chat => {
        const chatItem = document.createElement('div');
        chatItem.className = 'chat-item';
        chatItem.dataset.chatId = chat.id;

        chatItem.innerHTML = `
            <div class="chat-title">${chat.title}</div>
            <div class="chat-timestamp">${formatTimestamp(chat.timestamp)}</div>
        `;

        chatItem.addEventListener('click', () => loadChat(chat.id));
        chatsList.appendChild(chatItem);
    });
}

/**
 * Loads a specific chat
 * 
 * TODO: Backend Integration
 * Endpoint: GET /api/chats/:chatId
 * Returns: {
 *   messages: [
 *     {
 *       role: 'user' | 'assistant',
 *       content: string,
 *       timestamp: string
 *     }
 *   ]
 * }
 */
async function loadChat(chatId) {
    try {
        console.log('Loading chat:', chatId);
        state.currentChatId = chatId;

        // TODO: Replace with actual API call
        // const response = await fetch(`/api/chats/${chatId}`);
        // const data = await response.json();

        // TODO: Display chat messages in UI
        // TODO: Navigate to chat view

    } catch (error) {
        console.error('Error loading chat:', error);
    }
}

/**
 * Formats timestamp for display
 */
function formatTimestamp(timestamp) {
    const date = new Date(timestamp);
    const now = new Date();
    const diff = now - date;

    // Less than 24 hours
    if (diff < 86400000) {
        return date.toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' });
    }
    // Less than 7 days
    else if (diff < 604800000) {
        return date.toLocaleDateString('en-US', { weekday: 'short' });
    }
    // Older
    else {
        return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
    }
}

// ============================================
// Initialization
// ============================================

document.addEventListener('DOMContentLoaded', async () => {
    console.log('Upload page loaded');

    // Check authentication
    if (!requireAuth()) {
        return;
    }

    // Initialize submit button state
    updateSubmitButton();

    // Start a new session when page loads
    try {
        const session = await startSession();
        state.sessionId = session.id;
        setSessionId(session.id);
        console.log('Session started:', session.id);
    } catch (error) {
        console.error('Error starting session:', error);
    }

    // Load past chats (if endpoint exists)
    // loadPastChats();
});

// ============================================
// Backend Integration Guide for Developers
// ============================================

/*
BACKEND ENDPOINTS NEEDED:

1. POST /api/upload
   - Handles file upload and prompt submission
   - Request: FormData with file (optional), prompt, user_id
   - Response: { success, chat_id, response, message }

2. GET /api/chats
   - Fetches user's past chats
   - Query: user_id
   - Response: { chats: [{ id, title, timestamp, preview }] }

3. GET /api/chats/:chatId
   - Fetches messages for a specific chat
   - Response: { messages: [{ role, content, timestamp }] }

NOTES:
- All TODO comments mark places where backend integration is needed
- File upload supports images, PDFs, and documents
- User authentication should provide user_id
- Replace placeholder responses with actual API calls
*/
