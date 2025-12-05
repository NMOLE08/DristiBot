// ============================================
// Signup Page - JavaScript
// ============================================

// DOM Elements
const signupForm = document.getElementById('signupForm');
const nameInput = document.getElementById('name');
const userIdInput = document.getElementById('userId');
const passwordInput = document.getElementById('password');
const confirmPasswordInput = document.getElementById('confirmPassword');
const vibeInput = document.getElementById('vibe');
const perceptionSelect = document.getElementById('perception');

// ============================================
// Form Validation
// ============================================

/**
 * Validates the signup form
 */
function validateForm() {
    const name = nameInput.value.trim();
    const userId = userIdInput.value.trim();
    const password = passwordInput.value;
    const confirmPassword = confirmPasswordInput.value;
    const vibe = vibeInput.value.trim();
    const perception = perceptionSelect.value;

    // Check if all fields are filled
    if (!name || !userId || !password || !confirmPassword || !vibe || !perception) {
        alert('Please fill in all fields');
        return false;
    }

    // Validate name (at least 2 characters)
    if (name.length < 2) {
        alert('Name must be at least 2 characters long');
        nameInput.focus();
        return false;
    }

    // Validate user ID (alphanumeric and special characters allowed)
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

    // Check if passwords match
    if (password !== confirmPassword) {
        alert('Passwords do not match');
        confirmPasswordInput.focus();
        return false;
    }

    // Validate perception/mode is selected
    if (!perception || perception === '') {
        alert('Please select how you perceive the world (Blind, Deaf, or ADHD)');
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
 * Endpoint: POST /api/auth/signup
 * Body: {
 *   name: string,
 *   userId: string,
 *   password: string,
 *   vibe: string,
 *   perception: 'blind' | 'deaf' | 'adhd'
 * }
 * Returns: {
 *   success: boolean,
 *   message: string,
 *   user: { id: string, name: string, userId: string }
 * }
 */
signupForm.addEventListener('submit', async (e) => {
    e.preventDefault();

    // Validate form
    if (!validateForm()) {
        return;
    }

    // Get form data - ensure we get the perception value correctly
    const perceptionValue = perceptionSelect.value || perceptionSelect.getAttribute('value') || '';
    
    // Double-check perception value
    if (!perceptionValue) {
        alert('Please select how you perceive the world (Blind, Deaf, or ADHD)');
        return;
    }

    // Map frontend fields to backend fields
    // Backend expects email, so use userId as email
    const formData = {
        name: nameInput.value.trim(),
        email: userIdInput.value.trim(),  // Backend expects 'email'
        password: passwordInput.value,
        mode: perceptionValue,  // Backend expects 'mode'
        interest_field: vibeInput.value.trim()  // Backend expects 'interest_field'
    };

    try {
        console.log('Submitting signup data:', {
            ...formData,
            password: '***hidden***'
        });

        // Call API using apiCall utility
        const data = await apiCall(CONFIG.ENDPOINTS.REGISTER, {
            method: 'POST',
            body: JSON.stringify(formData)
        });

        console.log('Signup successful:', data);

        // Store token and user data in localStorage
        if (data.access_token) {
            localStorage.setItem('auth_token', data.access_token);
        }
        if (data.user_id) {
            localStorage.setItem('user_id', data.user_id);
        }
        if (data.mode) {
            localStorage.setItem('user_mode', data.mode);
        }
        // Store additional user info for context
        localStorage.setItem('user_name', formData.name);
        localStorage.setItem('interest_field', formData.interest_field);

        // Show welcome popup
        console.log('Calling showWelcomePopup with mode:', formData.mode);
        showWelcomePopup(formData.name, formData.mode);

        // Clear form
        signupForm.reset();

    } catch (error) {
        console.error('Signup error:', error);
        // Ensure we're showing a string, not an object
        const errorMessage = error instanceof Error ? error.message : (typeof error === 'string' ? error : 'An error occurred during signup. Please try again.');
        alert(errorMessage);
    }
});

// ============================================
// Real-time Validation Feedback
// ============================================

/**
 * Shows visual feedback for password match
 */
confirmPasswordInput.addEventListener('input', () => {
    const password = passwordInput.value;
    const confirmPassword = confirmPasswordInput.value;

    if (confirmPassword.length > 0) {
        if (password === confirmPassword) {
            confirmPasswordInput.style.borderColor = '#27ae60';
        } else {
            confirmPasswordInput.style.borderColor = '#e74c3c';
        }
    } else {
        confirmPasswordInput.style.borderColor = '#2283B7';
    }
});

/**
 * Reset border color on password input
 */
passwordInput.addEventListener('input', () => {
    if (confirmPasswordInput.value.length > 0) {
        const password = passwordInput.value;
        const confirmPassword = confirmPasswordInput.value;

        if (password === confirmPassword) {
            confirmPasswordInput.style.borderColor = '#27ae60';
        } else {
            confirmPasswordInput.style.borderColor = '#e74c3c';
        }
    }
});

// ============================================
// Welcome Popup
// ============================================

/**
 * Shows welcome popup and redirects to appropriate page
 */
function showWelcomePopup(userName, mode) {
    // Create popup overlay
    const overlay = document.createElement('div');
    overlay.className = 'welcome-overlay';
    overlay.style.cssText = `
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: rgba(0, 0, 0, 0.5);
        display: flex;
        justify-content: center;
        align-items: center;
        z-index: 10000;
        animation: fadeIn 0.3s ease;
    `;

    // Create popup modal
    const modal = document.createElement('div');
    modal.className = 'welcome-modal';
    modal.style.cssText = `
        background: white;
        padding: 40px;
        border-radius: 20px;
        text-align: center;
        box-shadow: 0 10px 40px rgba(0, 0, 0, 0.3);
        max-width: 400px;
        animation: slideUp 0.3s ease;
    `;

    modal.innerHTML = `
        <div style="font-size: 48px; margin-bottom: 20px;">🎉</div>
        <h2 style="color: #2283B7; font-size: 28px; margin-bottom: 15px; font-weight: 700;">Welcome to Drishtikosh!</h2>
        <p style="color: #333; font-size: 18px; margin-bottom: 30px;">Hi ${userName}! Your account has been created successfully.</p>
        <button id="welcomeOkBtn" style="
            background: #2283B7;
            color: white;
            border: none;
            padding: 12px 40px;
            border-radius: 25px;
            font-size: 16px;
            font-weight: 600;
            cursor: pointer;
            transition: background 0.3s;
        ">Get Started</button>
    `;

    // Add animations
    const style = document.createElement('style');
    style.textContent = `
        @keyframes fadeIn {
            from { opacity: 0; }
            to { opacity: 1; }
        }
        @keyframes slideUp {
            from { transform: translateY(30px); opacity: 0; }
            to { transform: translateY(0); opacity: 1; }
        }
        #welcomeOkBtn:hover {
            background: #3B93C2;
        }
    `;
    document.head.appendChild(style);

    overlay.appendChild(modal);
    document.body.appendChild(overlay);

    // Handle button click
    const okBtn = document.getElementById('welcomeOkBtn');
    okBtn.addEventListener('click', () => {
        overlay.style.animation = 'fadeOut 0.3s ease';
        modal.style.animation = 'slideDown 0.3s ease';
        
        setTimeout(() => {
            document.body.removeChild(overlay);
            document.head.removeChild(style);
            
            // Redirect based on mode
            redirectToModePage(mode);
        }, 300);
    });

    // Add fade out animation
    const fadeOutStyle = document.createElement('style');
    fadeOutStyle.textContent = `
        @keyframes fadeOut {
            from { opacity: 1; }
            to { opacity: 0; }
        }
        @keyframes slideDown {
            from { transform: translateY(0); opacity: 1; }
            to { transform: translateY(30px); opacity: 0; }
        }
    `;
    document.head.appendChild(fadeOutStyle);
}

/**
 * Redirects to the appropriate mode page
 */
function redirectToModePage(mode) {
    const normalizedMode = mode.toLowerCase();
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

    const redirectPath = modeMap[normalizedMode] || './Upload.html';
    console.log('Redirecting to:', redirectPath);
    window.location.href = redirectPath;
}

// ============================================
// Initialization
// ============================================

// This is already handled above with initCustomDropdown

// ============================================
// Backend Integration Guide for Developers
// ============================================

/*
BACKEND ENDPOINTS NEEDED:

1. POST /api/auth/signup
   - Creates a new user account
   - Request body:
     {
       name: string,
       userId: string,
       password: string,
       vibe: string,
       perception: 'blind' | 'deaf' | 'adhd'
     }
   - Response:
     {
       success: boolean,
       message: string,
       user: { id: string, name: string, userId: string }
     }

NOTES:
- Password should be hashed on the backend (bcrypt recommended)
- User ID should be unique (check for duplicates)
- Store perception type to customize user experience
- After successful signup, redirect user to appropriate interface
- Consider email verification for production
*/


// ============================================
// Custom Dropdown Functionality
// ============================================

/**
 * Initializes custom dropdown for perception selection
 */
function initCustomDropdown() {
    const customSelect = document.getElementById('customSelect');
    const selectSelected = customSelect.querySelector('.select-selected');
    const selectItems = document.getElementById('selectItems');
    const options = selectItems.querySelectorAll('.select-option');
    const hiddenInput = document.getElementById('perception');

    // Toggle dropdown on click
    selectSelected.addEventListener('click', (e) => {
        e.stopPropagation();
        selectItems.classList.toggle('show');
        selectSelected.classList.toggle('select-arrow-active');
    });

    // Handle option selection
    options.forEach(option => {
        option.addEventListener('click', (e) => {
            e.stopPropagation();

            // Get selected value and content
            const value = option.getAttribute('data-value');
            const content = option.innerHTML;

            // Update selected display
            selectSelected.innerHTML = content;

            // Update hidden input
            hiddenInput.value = value;

            // Remove selected class from all options
            options.forEach(opt => opt.classList.remove('selected'));

            // Add selected class to clicked option
            option.classList.add('selected');

            // Close dropdown
            selectItems.classList.remove('show');
            selectSelected.classList.remove('select-arrow-active');
        });
    });

    // Close dropdown when clicking outside
    document.addEventListener('click', () => {
        selectItems.classList.remove('show');
        selectSelected.classList.remove('select-arrow-active');
    });
}

// Initialize dropdown when page loads
document.addEventListener('DOMContentLoaded', () => {
    initCustomDropdown();
    console.log('Signup page loaded and dropdown initialized');
});
