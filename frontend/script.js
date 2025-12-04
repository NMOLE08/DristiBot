// Drishtikosh Landing Page JavaScript - Mobile-First & Accessible

// Wait for DOM to be fully loaded
document.addEventListener('DOMContentLoaded', function () {

    // Check for reduced motion preference
    const prefersReducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

    // Check if device is mobile/tablet
    const isMobile = window.innerWidth < 1024;

    // Button click handlers
    const signupBtn = document.querySelector('.btn-signup');
    const loginBtn = document.querySelector('.btn-login');

    if (signupBtn) {
        signupBtn.addEventListener('click', function () {
            console.log('Login clicked');
            // Add your login navigation logic here
            // Example: window.location.href = 'login.html';
            alert('Login functionality - Coming soon!');
        });
    }

    if (loginBtn) {
        loginBtn.addEventListener('click', function () {
            console.log('Sign Up clicked');
            // Add your signup navigation logic here
            // Example: window.location.href = 'signup.html';
            alert('Sign Up functionality - Coming soon!');
        });
    }

    // Language image click handlers
    const languageImages = document.querySelectorAll('.lang-img');

    languageImages.forEach(function (img) {
        img.addEventListener('click', function () {
            const altText = this.getAttribute('alt');
            console.log(`${altText} selected`);
            // Add language selection logic here
            alert(`You selected ${altText}!`);
        });

        // Add touch feedback for mobile
        img.addEventListener('touchstart', function () {
            this.style.transform = 'scale(0.95)';
        });

        img.addEventListener('touchend', function () {
            this.style.transform = '';
        });
    });

    // Logo click handler
    const logo = document.querySelector('.logo');

    if (logo) {
        logo.addEventListener('click', function () {
            console.log('Logo clicked');
            // Refresh page or navigate to home
            window.location.reload();
        });
    }

    // Add smooth scroll behavior for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: prefersReducedMotion ? 'auto' : 'smooth'
                });
            }
        });
    });

    // Add parallax effect to language images on mouse move (desktop only)
    // Disabled on mobile for performance
    if (!isMobile && !prefersReducedMotion) {
        document.addEventListener('mousemove', function (e) {
            const languageImages = document.querySelectorAll('.lang-img');
            const mouseX = e.clientX / window.innerWidth;
            const mouseY = e.clientY / window.innerHeight;

            languageImages.forEach(function (img, index) {
                const speed = (index + 1) * 0.5;
                const x = (mouseX - 0.5) * speed * 10;
                const y = (mouseY - 0.5) * speed * 10;

                img.style.transform = `translate(${x}px, ${y}px)`;
            });
        });
    }

    // Add entrance animation observer (only if motion is not reduced)
    if (!prefersReducedMotion) {
        const observerOptions = {
            threshold: 0.1,
            rootMargin: '0px 0px -50px 0px'
        };

        const observer = new IntersectionObserver(function (entries) {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    entry.target.style.opacity = '1';
                    entry.target.style.transform = 'translateY(0)';
                }
            });
        }, observerOptions);

        // Observe elements for animation
        const animatedElements = document.querySelectorAll('.text-content, .girl-image-wrapper');
        animatedElements.forEach(el => observer.observe(el));
    }

    // Add button ripple effect (desktop only, not on mobile for performance)
    if (!isMobile) {
        document.querySelectorAll('.btn').forEach(button => {
            button.addEventListener('click', function (e) {
                // Only add ripple if not a touch event
                if (e.pointerType !== 'touch') {
                    const ripple = document.createElement('span');
                    const rect = this.getBoundingClientRect();
                    const size = Math.max(rect.width, rect.height);
                    const x = e.clientX - rect.left - size / 2;
                    const y = e.clientY - rect.top - size / 2;

                    ripple.style.width = ripple.style.height = size + 'px';
                    ripple.style.left = x + 'px';
                    ripple.style.top = y + 'px';
                    ripple.classList.add('ripple');

                    this.appendChild(ripple);

                    setTimeout(() => {
                        ripple.remove();
                    }, 600);
                }
            });
        });
    }

    // Handle window resize for responsive behavior
    let resizeTimer;
    window.addEventListener('resize', function () {
        clearTimeout(resizeTimer);
        resizeTimer = setTimeout(function () {
            // Reload page if crossing mobile/desktop threshold
            const nowMobile = window.innerWidth < 1024;
            if (nowMobile !== isMobile) {
                console.log('Viewport threshold crossed, consider reloading for optimal experience');
            }
        }, 250);
    });

    console.log('Drishtikosh Landing Page Loaded Successfully!');
    console.log(`Mobile mode: ${isMobile}, Reduced motion: ${prefersReducedMotion}`);
});
