// Function to handle dynamic elements and event listeners

/**
 * Simple validator function to check if a string is empty, null, or purely whitespace.
 * @param {string} str - The string to check.
 * @returns {boolean} True if the string is valid (not empty/whitespace), false otherwise.
 */
function isValid(str) {
    return typeof str === 'string' && str.trim().length > 0;
}

/**
 * Handles the submission of the contact form with enhanced client-side validation.
 */
function setupContactForm() {
    const contactForm = document.querySelector('.contact-form');
    const nameInput = document.getElementById('name');
    const emailInput = document.getElementById('email');
    const messageInput = document.getElementById('message');
    const submissionMessage = document.getElementById('submission-message');

    if (!contactForm) return;

    // Regex for basic email validation
    const emailRegex = /^([a-zA-Z0-9._-]+@[a-zA-Z0-9._-]+\.[a-zA-Z0-9._-]+)$/;

    /**
     * Displays an error message under the relevant field.
     * @param {HTMLElement} fieldElement - The input/textarea element.
     * @param {string} message - The error message to display.
     * @param {boolean} isError - Whether to display an error (true) or clear it (false).
     */
    function displayFeedback(fieldElement, message, isError) {
        let feedback = document.getElementById(fieldElement.id + '-feedback');
        if (!feedback) {
            feedback = document.createElement('p');
            feedback.id = fieldElement.id + '-feedback';
            feedback.style.color = 'red';
            feedback.style.fontSize = '0.9rem';
            feedback.style.marginTop = '0.5rem';
            fieldElement.parentNode.appendChild(feedback);
        }
        
        if (isError) {
            feedback.textContent = message;
            fieldElement.style.borderColor = '#dc3545'; // Red border on error
        } else {
            feedback.textContent = '';
            fieldElement.style.borderColor = ''; // Reset border
        }
    }

    // Input listeners for real-time feedback
    nameInput.addEventListener('input', () => {
        if (isValid(nameInput.value)) {
            displayFeedback(nameInput, '', false);
        } else {
            displayFeedback(nameInput, 'Name is required.', true);
        }
    });

    emailInput.addEventListener('input', () => {
        if (isValid(emailInput.value)) {
            if (emailRegex.test(emailInput.value)) {
                displayFeedback(emailInput, '', false);
            } else {
                displayFeedback(emailInput, 'Please enter a valid email address (e.g., user@domain.com).', true);
            }
        } else {
            displayFeedback(emailInput, 'Email is required.', true);
        }
    });

    messageInput.addEventListener('input', () => {
        if (isValid(messageInput.value)) {
            displayFeedback(messageInput, '', false);
        } else {
            displayFeedback(messageInput, 'Message content is required.', true);
        }
    });

    // Form Submission Listener
    contactForm.addEventListener('submit', function(event) {
        event.preventDefault();
        
        let isValidName = isValid(nameInput.value);
        let isValidEmail = emailRegex.test(emailInput.value) && isValid(emailInput.value);
        let isValidMessage = isValid(messageInput.value);
        
        // 1. Run all validations and display feedback
        displayFeedback(nameInput, '', false); 
        displayFeedback(emailInput, '', false); 
        displayFeedback(messageInput, '', false); 
        
        if (isValidName && isValidEmail && isValidMessage) {
            // All fields are valid
            
            // Simulation of API call/submission
            console.log('Form submitted successfully: Name:', nameInput.value, ', Email:', emailInput.value, ', Message:', messageInput.value);

            // Simulate success after a delay
            submissionMessage.style.color = 'green';
            submissionMessage.textContent = 'Thank you! Your inquiry has been submitted successfully. We will be in touch shortly.';
            submissionMessage.style.display = 'block';
            contactForm.reset(); // Clear the form fields

        } else { 
            // One or more fields failed validation
            submissionMessage.style.color = 'red';
            submissionMessage.textContent = 'Please check your inputs. All fields must be filled out correctly.';
            submissionMessage.style.display = 'block';
        }
    });
}

/**
 * Initializes Intersection Observer for smooth scrolling and animation.
 */
function setupObservers() {
    // Select all major content sections to observe
    const sections = document.querySelectorAll('section#projects, section#about, section#contact');

    const observerOptions = {
        root: null,
        rootMargin: '0px',
        threshold: 0.2
    };

    const observer = new IntersectionObserver((entries, observer) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                // Add a class to the section when it enters the viewport
                entry.target.style.opacity = '1';
                entry.target.style.transform = 'translateY(0)';
                
                // Stop observing once the element has been seen once
                observer.unobserve(entry.target);
            }
        });
    }, observerOptions);

    // Observe each selected section
    sections.forEach(section => {
        // Initial state setup for animation
        section.style.opacity = '0';
        section.style.transform = 'translateY(20px)';
        observer.observe(section);
    });
}

// --- Initialization ---

// 1. Run the form setup
setupContactForm(); 

// 2. Run the observer setup
setupObservers();
