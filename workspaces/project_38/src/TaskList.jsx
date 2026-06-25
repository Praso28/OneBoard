import React, { useState, useEffect } from 'react';
import axios from 'axios';

// Assuming the FastAPI backend runs on http://localhost:8000
const API_URL = 'http://localhost:8000/tasks';

/**
 * TaskList Component
 * Fetches and displays the list of tasks from the backend API.
 */
const TaskList = () => {
    // State for tasks (array of task objects)
    const [tasks, setTasks] = useState([]);
    // State for loading indicator
    const [loading, setLoading] = useState(true);
    // State for errors
    const [error, setError] = useState(null);

    // useEffect hook runs side effects, perfect for data fetching
    useEffect(() => {
        const fetchTasks = async () => {
            try {
                setLoading(true);
                setError(null);
                
                // 1. Asynchronously fetch data from the API endpoint
                const response = await axios.get(API_URL);
                
                // 2. Set the fetched data into the tasks state
                setTasks(response.data);
            } catch (err) {
                // Handle network or HTTP errors
                console.error("Error fetching tasks:", err);
                setError("Failed to load tasks. Please ensure the backend server is running.");
            } finally {
                // 3. Set loading state to false regardless of outcome
                setLoading(false);
            }
        };
        
        fetchTasks();
    }, []); // Empty dependency array ensures this runs only once on component mount

    /**
     * Helper function to determine the completion status display.
     * @param {boolean} isCompleted - The completion status of the task.
     * @returns {string} CSS class or display text.
     */
    const getTaskCompletionStatus = (isCompleted) => {
        return isCompleted ? '✅ Completed' : '⏳ To Do';
    };

    // --- Conditional Rendering based on state ---

    if (loading) {
        return <div className="task-list-container">Loading tasks...</div>;
    }

    if (error) {
        return <div className="task-list-container error">Error: {error}</div>;
    }

    // --- Main Render --- 
    return (
        <div className="task-list-container">
            <h2>📋 OneBoard Task List</h2>
            <ul className="task-list">
                {tasks.length > 0 ? (tasks.map((task) => (
                    <li key={task.id} className={`task-item ${task.completed ? 'completed' : ''}`}>
                        <span className="task-title">{task.title}</span>
                        <div className="task-status">
                            {getTaskCompletionStatus(task.completed)}
                        </div>
                    </li>
                )) : (
                    <div className="empty-state">No tasks found. Start adding some tasks!</div>
                )}
            </ul>
            {/* Basic styling recommendation */}
            <style jsx global>{`
                .task-list-container { padding: 20px; font-family: sans-serif; max-width: 800px; margin: 0 auto; }
                .task-list { list-style-type: none; padding: 0; }
                .task-item { display: flex; justify-content: space-between; align-items: center; padding: 10px 0; border-bottom: 1px solid #eee; }
                .task-item:last-child { border-bottom: none; }
                .task-title { font-size: 1.1em; color: #333; } 
                .task-status { font-weight: bold; }
                .task-item.completed .task-title { text-decoration: line-through; color: #888; }
                .task-item.completed .task-status { color: green; }
                .task-item:not(.completed) .task-status { color: orange; }
                .task-list-container.error { color: red; padding: 20px; border: 1px solid red; background: #fdd; }
                .empty-state { color: #666; font-style: italic; }
            `}</style>
        </div>
    );
};

export default TaskList;
