// ============================================
// Login Page - JavaScript
// ============================================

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
        userId: userIdInput.value.trim(),
        password: passwordInput.value
    };

    try {
        console.log('Submitting login data:', {
            userId: formData.userId,
            password: '***hidden***'
        });

        // TODO: Replace with actual API call
        // const response = await fetch('/api/auth/login', {
        //     method: 'POST',
        //     headers: {
        //         'Content-Type': 'application/json'
        //     },
        //     body: JSON.stringify(formData)
        // });
        // const data = await response.json();

        // For now, show placeholder response
        const placeholderResponse = {
            success: true,
            message: 'Login successful!',
            user: {
                id: 'user_' + Date.now(),
                name: 'User Name',
                userId: formData.userId,
                perception: 'adhd' // or 'blind' or 'deaf'
            },
            token: 'jwt_token_here'
        };

        console.log('Login response:', placeholderResponse);

        // Store token in localStorage
        // localStorage.setItem('auth_token', placeholderResponse.token);
        // localStorage.setItem('user_data', JSON.stringify(placeholderResponse.user));

        // Show success message
        alert(`Welcome back! Logging you in...`);

        // TODO: Redirect to appropriate page based on perception type
        // if (placeholderResponse.user.perception === 'blind') {
        //     window.location.href = '/Html/Blind.html';
        // } else if (placeholderResponse.user.perception === 'deaf') {
        //     window.location.href = '/Html/Deaf.html';
        // } else if (placeholderResponse.user.perception === 'adhd') {
        //     window.location.href = '/Html/ADHD.html';
        // }

        // For now, redirect to upload page
        // window.location.href = '/Html/Upload.html';

    } catch (error) {
        console.error('Login error:', error);
        alert('An error occurred during login. Please try again.');
    }
});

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
