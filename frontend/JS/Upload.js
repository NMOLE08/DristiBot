// ============================================
// Upload Page - JavaScript
// ============================================

// State Management
const state = {
    selectedFile: null,
    currentChatId: null
};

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
 * 
 * TODO: Backend Integration
 * Endpoint: POST /api/upload
 * Body: FormData with:
 *   - file: File (optional)
 *   - prompt: string
 *   - user_id: string
 * Returns: {
 *   success: boolean,
 *   chat_id: string,
 *   response: string,
 *   message: string
 * }
 */
async function submitPrompt() {
    const prompt = promptInput.value.trim();

    // Validate input
    if (!prompt && !state.selectedFile) {
        console.log('No prompt or file to submit');
        return;
    }

    try {
        console.log('Submitting:', {
            prompt: prompt,
            file: state.selectedFile ? state.selectedFile.name : 'No file'
        });

        // TODO: Replace with actual API call
        // const formData = new FormData();
        // if (state.selectedFile) {
        //     formData.append('file', state.selectedFile);
        // }
        // formData.append('prompt', prompt);
        // formData.append('user_id', 'current_user_id'); // TODO: Get from auth
        //
        // const response = await fetch('/api/upload', {
        //     method: 'POST',
        //     body: formData
        // });
        // const data = await response.json();

        // For now, show placeholder response
        const placeholderResponse = {
            success: true,
            chat_id: 'chat_' + Date.now(),
            response: `Received your ${state.selectedFile ? 'file and ' : ''}prompt: "${prompt}". This will be processed by the backend!`,
            message: 'Upload successful'
        };

        console.log('Response:', placeholderResponse);

        // TODO: Display response in UI
        // TODO: Add to chat history
        // TODO: Navigate to chat view

        // Clear form
        clearForm();

        // Show success message (temporary)
        alert(placeholderResponse.response);

    } catch (error) {
        console.error('Error submitting:', error);
        // TODO: Show error message to user
        alert('Error submitting. Please try again.');
    }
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

document.addEventListener('DOMContentLoaded', () => {
    console.log('Upload page loaded');

    // Initialize submit button state
    updateSubmitButton();

    // Load past chats
    loadPastChats();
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
