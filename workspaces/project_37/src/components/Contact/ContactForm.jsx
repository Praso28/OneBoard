import React, { useState } from 'react';
import '../styles/main.css';

// Regex for basic email validation
const emailRegex = /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/;

const ContactForm = () => {
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    message: '',
  });
  const [errors, setErrors] = useState({
    name: '',
    email: '',
    message: ''
  });
  const [submissionStatus, setSubmissionStatus] = useState(null); // 'success', 'error', or null

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData({ ...formData, [name]: value });
    // Clear error for this field as the user types
    setErrors(prev => ({ ...prev, [name]: '' }));
    // Clear status message on change
    if (submissionStatus) setSubmissionStatus(null);
  };

  const validateForm = () => {
    let newErrors = {};
    let isValid = true;

    // 1. Name Validation (Required)
    if (!formData.name.trim()) {
      newErrors.name = 'Name is required.';
      isValid = false;
    }
    
    // 2. Email Validation (Required & Format)
    const emailValue = formData.email.trim();
    if (!emailValue) {
      newErrors.email = 'Email is required.';
      isValid = false;
    } else if (!emailRegex.test(emailValue)) {
      newErrors.email = 'Please enter a valid email address.';
      isValid = false;
    }

    // 3. Message Validation (Required)
    if (!formData.message.trim()) {
      newErrors.message = 'Message is required.';
      isValid = false;
    }
    
    setErrors(newErrors);
    return isValid;
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    
    if (!validateForm()) {
      // Validation failed, errors are already set in state
      return;
    }

    // --- Simulation of Backend Submission ---
    console.log('Submitting form data:', formData);
    setSubmissionStatus('sending'); // Optionally show 'sending' state
    
    // Simulate a network delay (e.g., 1.5 seconds)
    setTimeout(() => {
      // Randomly simulate failure 20% of the time for testing error state
      const isSuccess = Math.random() > 0.2;
      
      if (isSuccess) {
        setSubmissionStatus('success');
        // Optionally clear form data on successful submission
        setFormData({ name: '', email: '', message: '' });
      } else {
        setSubmissionStatus('error');
      }
    }, 1500); 
  };

  const getStatusMessage = () => {
    if (submissionStatus === 'success') {
      return {
        message: 'Thank you! Your message has been sent successfully. We will get back to you shortly.',
        type: 'success',
      };
    } else if (submissionStatus === 'error') {
      return {
        message: 'Submission failed. Please try again later, or contact us via phone.',
        type: 'error',
      };
    }
    return null;
  };

  const statusMessage = getStatusMessage();

  return (
    <section id="contact" className={`contact-section ${statusMessage ? `status-${statusMessage.type}` : ''}`}>
      <div className="container">
        <h2 className="text-primary menu-main-title">Get In Touch</h2>
        <p className="subtitle-text">Have questions or just want to say hello? Fill out the form below, and we'll get back to you!</p>

        <div className="contact-form-wrapper">
          <form onSubmit={handleSubmit} className="contact-form">
            {/* Name Field */}
            <div className="form-group">
              <label htmlFor="name">Name</label>
              <input
                type="text"
                id="name"
                name="name"
                value={formData.name}
                onChange={handleChange}
                placeholder="Enter your full name"
                aria-invalid={!!errors.name}
                aria-describedby={errors.name ? "name-error" : null}
                required
              />
              {errors.name && <div id="name-error" className="error-message">{errors.name}</div>}
            </div>

            {/* Email Field */}
            <div className="form-group">
              <label htmlFor="email">Email</label>
              <input
                type="email"
                id="email"
                name="email"
                value={formData.email}
                onChange={handleChange}
                placeholder="you@example.com"
                aria-invalid={!!errors.email}
                aria-describedby={errors.email ? "email-error" : null}
                required
              />
              {errors.email && <div id="email-error" className="error-message">{errors.email}</div>}
            </div>
            
            {/* Message Field */}
            <div className="form-group">
              <label htmlFor="message">Message</label>
              <textarea
                id="message"
                name="message"
                rows="6"
                value={formData.message}
                onChange={handleChange}
                placeholder="What can we help you with today?"
                aria-invalid={!!errors.message}
                aria-describedby={errors.message ? "message-error" : null}
                required
              ></textarea>
              {errors.message && <div id="message-error" className="error-message">{errors.message}</div>}
            </div>

            {/* Submit Button */}
            <button
              type="submit"
              className="btn btn-primary"
              disabled={submissionStatus === 'sending'}
            >
              {submissionStatus === 'sending' ? 'Sending...' : 'Send Message'}
            </button>
          </form>
        </div>
        {/* Display Global Status Message (Success/Error) */}
        {statusMessage && (
          <div className={`submission-message ${statusMessage.type}`}>
            {statusMessage.message}
          </div>
        )}

      </div>
    </section>
  );
};

export default ContactForm;