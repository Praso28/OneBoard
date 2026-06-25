import React, { useState } from 'react';
import axios from 'axios';

// Assuming the FastAPI backend runs on http://localhost:8000
// NOTE: We will add a new endpoint for updating tasks: /tasks/{{id}}/status
const BASE_API_URL = 'http://localhost:8000/tasks';

/**
 * TaskForm Component
 * Handles user input for a new task and submits it to the backend API.
 * NOTE: The current backend requires 'title' and optionally accepts 'completed'.
 * For this implementation, we will use the provided structure (title only)
 * and default completed to false.
 */
const TaskForm = ({ onTaskAdded }) => {
    // State for task input
    const [title, setTitle] = useState('');
    // State for notes (optional, but good practice to include)
    const [notes, setNotes] = useState('');
    // State for form submission feedback
    const [submissionStatus, setSubmissionStatus] = useState({ message: '', type: '' });

    /**
     * Handles the form submission.
     * @param {Event} e - The form event.
     */
    const handleSubmit = async (e) => {
        e.preventDefault();
        
        if (!title.trim()) {
            setSubmissionStatus({ message: 'Task title is required.', type: 'error' });
            return;
        }

        setSubmissionStatus({ message: 'Adding task...', type: 'loading' });

        // Payload structure matching the FastAPI backend (TaskCreate model):
        // FastAPI only expects 'title' and 'completed'. We send title, and implicitly set completed=false.
        const payload = {
            title: title.trim(),
            completed: false
        };
        
        try {
            // Use POST request to create the task
            const response = await axios.post(`${BASE_API_URL}`, payload);
            
            // Success handling
            setSubmissionStatus({ message: 'Task added successfully!', type: 'success' });
            
            // Clear form fields
            setTitle('');
            setNotes('');
            
            // Optional: Trigger a parent update/refresh of the task list
            if (onTaskAdded) {
                // We should pass the full task object if possible, but for now, let's just trigger the refresh
                onTaskAdded(); 
            }

        } catch (error) {
            console.error('Error submitting task:', error);
            // Error handling based on Axios response data
            const errorMessage = error.response ? error.response.data.detail : 'Failed to connect to the backend.';
            setSubmissionStatus({ message: `Failed to add task: ${errorMessage}`, type: 'error' });
        } finally {
            // Clear loading status after a brief delay to allow the user to see the success message
            setTimeout(() => {
                setSubmissionStatus({ message: '', type: '' });
            }, 3000);
        }
    };

    /**
     * Renders the submission status message.
     * @returns {JSX.Element | null} The status message component.
     */
    const renderStatusMessage = () => {
        if (!submissionStatus.message) return null;

        const baseClass = 'task-status-message';
        let colorClass = '';

        switch (submissionStatus.type) {
            case 'success':
                colorClass = 'success';
                break;
            case 'error':
                colorClass = 'error';
                break;
            case 'loading':
                colorClass = 'loading';
                break;
        }

        return (
            <div className={`${baseClass} ${colorClass}`}>
                {submissionStatus.message}
            </div>
        );
    };

    return (
        <div className="task-form-container">
            <h2 style={{ borderBottom: '1px solid #eee', paddingBottom: '10px' }}>➕ Add New Task</h2>
            <form onSubmit={handleSubmit} className="task-form">
                {renderStatusMessage()}
                
                {/* Title Input */}
                <div className="form-group">
                    <label htmlFor="title">Title:</label>
                    <input
                        id="title"
                        type="text"
                        placeholder="e.g., Implement feature XYZ"
                        value={title}
                        onChange={(e) => setTitle(e.target.value)} 
                        required
                        aria-describedby="titleHelp"
                    />
                    <small id="titleHelp">This is the main title of your task.</small>
                </div>

                {/* Notes Input (Optional) */}
                <div className="form-group">
                    <label htmlFor="notes">Notes (Optional):</label>
                    <textarea
                        id="notes"
                        placeholder="Any details or sub-steps..."
                        value={notes}
                        onChange={(e) => setNotes(e.target.value)}
                        rows="3"
                    ></textarea>
                </div>

                {/* Submit Button */}
                <button
                    type="submit"
                    className="submit-button"
                    disabled={!title.trim() || submissionStatus.type === 'loading'}
                >
                    {submissionStatus.type === 'loading' ? 'Saving...' : 'Create Task'}
                </button>
            </form>
            
            {/* Basic styling recommendation for the form */}
            <style jsx>{`
                .task-form-container { 
                    padding: 20px; 
                    background: #f9f9f9; 
                    border-radius: 8px; 
                    margin-bottom: 30px; 
                    box-shadow: 0 2px 4px rgba(0,0,0,0.05);
                }
                .task-form { display: flex; flex-direction: column; gap: 15px; }
                .form-group label { display: block; margin-bottom: 5px; font-weight: 600; color: #555; }
                .form-group input, .form-group textarea { 
                    width: 100%; 
                    padding: 10px; 
                    border: 1px solid #ccc; 
                    border-radius: 4px; 
                    box-sizing: border-box; 
                    font-family: inherit;
                }
                .form-group small { display: block; font-size: 0.85em; color: #888; margin-top: 3px; }
                .submit-button { 
                    padding: 10px 20px; 
                    background-color: #007bff; 
                    color: white; 
                    border: none; 
                    border-radius: 4px; 
                    cursor: pointer; 
                    font-size: 1em; 
                    transition: background-color 0.2s;
                }
                .submit-button:disabled { 
                    background-color: #a0c0e0; 
                    cursor: not-allowed;
                }
                /* Status Message Styling */
                .task-status-message { 
                    padding: 10px; 
                    border-radius: 4px; 
                    margin-bottom: 10px; 
                    font-weight: bold; 
                    text-align: center;
                }
                .task-status-message.success { 
                    background-color: #d4edda; 
                    color: #155724;
                }
                .task-status-message.error { 
                    background-color: #f8d7da; 
                    color: #721c24;
                }
                .task-status-message.loading { 
                    background-color: #ffeeba; 
                    color: #856404;
                }
            `}</style>
        </div>
    );
};

export default TaskForm;
