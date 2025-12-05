// ============================================
// Login Page - JavaScript
// ============================================

// Load API utilities (must be loaded before this script)
// <script src="../JS/config.js"></script>
// <script src="../JS/api.js"></script>

// DOM Elements
const loginForm = document.getElementById('loginForm');
const userIdInput = document.getElementById('userId');
const passwordInput = document.getElementById('password');

// ============================================
// Form Validation
// ============================================

/**
 * Validates the login form
 */
function validateForm() {
    const userId = userIdInput.value.trim();
    const password = passwordInput.value;

    // Check if all fields are filled
    if (!userId || !password) {
        alert('Please fill in all fields');
        return false;
    }

    // Validate user ID (at least 4 characters)
    if (userId.length < 4) {
        alert('User ID must be at least 4 characters long');
        userIdInput.focus();
        return false;
    }

    // Validate password (at least 8 characters)
    if (password.length < 8) {
        alert('Password must be at least 8 characters long');
        passwordInput.focus();
        return false;
    }

    return true;
}

// ============================================
// Form Submission
// ============================================

/**
 * Handles form submission
 * 
 * TODO: Backend Integration
 * Endpoint: POST /api/auth/login
 * Body: {
 *   userId: string,
 *   password: string
 * }
 * Returns: {
 *   success: boolean,
 *   message: string,
 *   user: { id: string, name: string, userId: string, perception: string },
 *   token: string
 * }
 */
loginForm.addEventListener('submit', async (e) => {
    e.preventDefault();

    // Validate form
    if (!validateForm()) {
        return;
    }

    // Get form data
    const formData = {
        user_id: userIdInput.value.trim(),
        password: passwordInput.value
    };

    try {
        console.log('Submitting login data:', {
            user_id: formData.user_id,
            password: '***hidden***'
        });

        // Call API using apiCall utility
        const data = await apiCall(CONFIG.ENDPOINTS.LOGIN, {
            method: 'POST',
            body: JSON.stringify(formData)
        });

        console.log('Login successful:', data);

        // Store token and user data in localStorage
        if (data.access_token) {
            localStorage.setItem('auth_token', data.access_token);
        }
        if (data.user_id) {
            localStorage.setItem('current_user_id', data.user_id);
        }
        if (data.mode) {
            localStorage.setItem('user_mode', data.mode);
        }

        // Show success message
        alert(`Welcome back! Logging you in...`);

        // Redirect based on user mode
        redirectToModePage(data.mode);

    } catch (error) {
        console.error('Login error:', error);
        // Ensure we're showing a string, not an object
        const errorMessage = error instanceof Error ? error.message : (typeof error === 'string' ? error : 'An error occurred during login. Please try again.');
        alert(errorMessage);
    }
});

/**
 * Redirects to the appropriate mode page
 */
function redirectToModePage(mode) {
    const normalizedMode = mode?.toLowerCase();
    console.log('redirectToModePage called with:', { mode, normalizedMode });

    // Navigation flow based on mode:
    // - Blind: Direct to Blind.html
    // - ADHD: Upload.html -> ADHD.html
    // - Deaf: Upload.html -> Deaf.html
    const modeMap = {
        'blind': './Blind.html',
        'deaf': './Upload.html',
        'adhd': './Upload.html'
    };

    // Store the final destination for Upload.html to handle
    if (normalizedMode === 'adhd' || normalizedMode === 'deaf') {
        console.log('Storing nextMode:', normalizedMode);
        sessionStorage.setItem('nextMode', normalizedMode);
    }

    const redirectPath = modeMap[normalizedMode] || './ADHD.html';
    console.log('Redirecting to:', redirectPath);
    window.location.href = redirectPath;
}

// ============================================
// Initialization
// ============================================

document.addEventListener('DOMContentLoaded', () => {
    console.log('Login page loaded');
});

// ============================================
// Backend Integration Guide for Developers
// ============================================

/*
BACKEND ENDPOINTS NEEDED:

1. POST /api/auth/login
   - Authenticates user and returns JWT token
   - Request body:
     {
       userId: string,
       password: string
     }
   - Response:
     {
       success: boolean,
       message: string,
       user: { id: string, name: string, userId: string, perception: string },
       token: string
     }

NOTES:
- Password should be verified against hashed password in database
- Return JWT token for authentication
- Store token in localStorage for subsequent requests
- Redirect user to appropriate interface based on perception type
- Implement proper error handling for invalid credentials
*/
