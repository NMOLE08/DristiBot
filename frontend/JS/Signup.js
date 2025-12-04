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

    // Get form data
    const formData = {
        name: nameInput.value.trim(),
        userId: userIdInput.value.trim(),
        password: passwordInput.value,
        vibe: vibeInput.value.trim(),
        perception: perceptionSelect.value
    };

    try {
        console.log('Submitting signup data:', {
            ...formData,
            password: '***hidden***'
        });

        // TODO: Replace with actual API call
        // const response = await fetch('/api/auth/signup', {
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
            message: 'Account created successfully!',
            user: {
                id: 'user_' + Date.now(),
                name: formData.name,
                userId: formData.userId
            }
        };

        console.log('Signup response:', placeholderResponse);

        // Show success message
        alert(`Welcome ${formData.name}! Your account has been created successfully.`);

        // TODO: Redirect to appropriate page based on perception type
        // if (formData.perception === 'blind') {
        //     window.location.href = '/Html/Blind.html';
        // } else if (formData.perception === 'deaf') {
        //     window.location.href = '/Html/Deaf.html';
        // } else if (formData.perception === 'adhd') {
        //     window.location.href = '/Html/ADHD.html';
        // }

        // Clear form
        signupForm.reset();

    } catch (error) {
        console.error('Signup error:', error);
        alert('An error occurred during signup. Please try again.');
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
// Initialization
// ============================================

document.addEventListener('DOMContentLoaded', () => {
    console.log('Signup page loaded');
});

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
});
