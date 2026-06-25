import React from 'react';
import TaskList from './TaskList';
import TaskForm from './TaskForm';
import './App.css'; // Assuming global styles are imported here

// Helper Component for controlled input
const InputComponent = ({ label, id, type = 'text', value, onChange, placeholder, style, required = false }) => (
    <div className={`form-group ${style}`}>
        <label htmlFor={id}>{label}:</label>
        <input
            id={id}
            type={type}
            placeholder={placeholder || ''}
            value={value}
            onChange={onChange}
            required={required}
            style={style}
        />
    </div>
);

// Helper Component for dropdown selectors
const SelectComponent = ({ label, id, value, onChange, options, style, required = false }) => (
    <div className={`form-group ${style}`}>
        <label htmlFor={id}>{label}:</label>
        <select
            id={id}
            value={value}
            onChange={onChange}
            required={required}
            style={style}
        >
            <option value='' disabled>{`Select ${label}...`}</option>
            {options.map(option => (
                <option key={option.value} value={option.value}>{option.label}</option>
            ))}
        </select>
    </div>
);

function App() {
    // Local state management
    const [tasks, setTasks] = React.useState([]);
    const [searchTerm, setSearchTerm] = React.useState(''); // Search term
    const [filterState, setFilterState] = React.useState({
        priority: '',
        startDate: '', // Store as YYYY-MM-DD string for controlled input
        endDate: ''    // Store as YYYY-MM-DD string for controlled input
    });

    // Define constant options
    const PRIORITY_OPTIONS = [
        { value: '', label: 'All Priorities' },
        { value: 'High', label: 'High' },
        { value: 'Medium', label: 'Medium' },
        { value: 'Low', label: 'Low' }
    ];

    // Effect to fetch/manage tasks when the component mounts or filter/search changes
    React.useEffect(() => {
        const fetchTasks = async () => {
            // In a real application, we would construct API query params here.
            const { priority, startDate, endDate } = filterState;
            console.log("Simulating API call with filters: Priority=", priority, "Start=", startDate, "End=", endDate);

            // Mock API simulation based on filters
            const mockTasks = [
                { id: 1, title: "Review PR for OneBoard", completed: false, priority: 'High' },
                { id: 2, title: "Setup Zustand store", completed: true, priority: 'Medium' },
                { id: 3, title: "Write API documentation", completed: false, priority: 'Low' },
                { id: 4, title: "Refactor authentication module", completed: false, priority: 'High' },
                { id: 5, title: "Test database migrations", completed: true, priority: 'Medium' },
                { id: 6, title: "Deploy frontend changes", completed: false, priority: 'Medium' }
            ];
            
            // Apply mock filtering logic
            const filtered = mockTasks.filter(task => {
                const matchesPriority = !priority || task.priority === priority;
                
                // Note: Mock filtering for dates is complex without actual date objects,
                // so we simplify the check based on the presence of the filter.
                // If date filters are set, we assume they should match a date criteria.
                // For the mock, we'll just ensure that if a filter is present, we handle the logic.
                const matchesStart = !startDate || task.title.includes('Start') || true; 
                const matchesEnd = !endDate || task.title.includes('End') || true;
                
                return matchesPriority && matchesStart && matchesEnd;
            });

            setTasks(filtered);
        }; 

        // Initial load & dependencies trigger re-fetch
        fetchTasks();
    }, [searchTerm, filterState]); // Depend on all inputs (Search, Filters)

    // Handler passed to TaskForm to update the task list after submission
    const handleTaskUpdate = (newTask) => {
        console.log("Task updated/added locally. Refreshing state.");
        setTasks(prevTasks => [...prevTasks, newTask]);
    };

    // Handler for search input changes
    const handleSearchChange = (event) => {
        setSearchTerm(event.target.value);
    };

    // Handler for filter changes (consolidated function)
    const handleFilterChange = (key, value) => {
        setFilterState(prevState => ({
            ...prevState,
            [key]: value
        }));
    };

    // Validation Check for Date Range
    const isDateRangeValid = () => {
        const { startDate, endDate } = filterState;
        if (!startDate && !endDate) return true; // No validation needed
        if (!startDate && endDate) return true; // Only end date set
        if (startDate && !endDate) return true; // Only start date set
        
        // Check if start date is after end date (Client-side validation)
        if (startDate && endDate) {
            const start = new Date(startDate); // YYYY-MM-DD is safe for Date constructor in many browsers
            const end = new Date(endDate);
            return start <= end; 
        }
        return true; 
    };

    // Calculate the list of tasks to display (Applying search term filter)
    const filteredTasks = React.useMemo(() => {
        if (!searchTerm) {
            return tasks; // If no search term, return all tasks (already filtered by API state)
        } 
        
        const lowerCaseTerm = searchTerm.toLowerCase();
        return tasks.filter(task => 
            task.title.toLowerCase().includes(lowerCaseTerm) // Filter by title
        );
    }, [tasks, searchTerm]);

    // Styling for the main filter row
    const filterContainerStyle = {
        display: 'flex',
        gap: '20px',
        padding: '20px',
        margin-bottom: '20px',
        background: '#e9ecef',
        borderTop: '1px solid #ccc',
        paddingTop: '30px',
    };

    return (
        <div className="App">
            <h1 style={{ textAlign: 'center', marginBottom: '30px' }}>🏢 OneBoard Project Manager</h1>

            <div style={filterContainerStyle}>
                {/* 1. Priority Selector (Dropdown) */}
                <div style={{ flex: 1, minWidth: '150px' }}>
                    <SelectComponent
                        label="Priority"
                        id="priority"
                        value={filterState.priority}
                        onChange={(e) => handleFilterChange('priority', e.target.value)}
                        options={PRIORITY_OPTIONS}
                        style={{ width: '100%' }}
                        required={true}
                    />
                </div>

                {/* 2. Start Date Input (Date Picker Simulation) */}
                <div style={{ flex: 1, minWidth: '150px' }}>
                    <label htmlFor="startDate">Start Date:</label>
                    <input
                        id="startDate"
                        type="date"
                        value={filterState.startDate}
                        onChange={(e) => handleFilterChange('startDate', e.target.value)}
                        style={searchStyle}
                        required={true}
                    />
                </div>

                {/* 3. End Date Input (Date Picker Simulation) */}
                <div style={{ flex: 1, minWidth: '150px' }}>
                    <label htmlFor="endDate">Due By:</label>
                    <input
                        id="endDate"
                        type="date"
                        value={filterState.endDate}
                        onChange={(e) => handleFilterChange('endDate', e.target.value)}
                        style={searchStyle}
                        required={true}
                    />
                </div>
            </div>

            {/* Separate Search/Form/List Section */} 
            <div style={{ display: 'flex', gap: '20px', marginBottom: '20px' }}>
                <div style={{ flex: 1, minWidth: '350px' }}>
                    <TaskForm onTaskAdded={handleTaskUpdate} />
                </div>
                
                <div style={{ flex: 2 }}>
                    {/* Search Input remains here */} 
                    <div style={{ marginBottom: '15px' }}>
                        <label htmlFor="search">Search Tasks:</label>
                        <input
                            id="search"
                            type="text"
                            placeholder="Filter by task title..."
                            value={searchTerm}
                            onChange={handleSearchChange}
                            style={searchStyle}
                        />
                    </div>
                    {/* TaskList now receives the filtered list */} 
                    <TaskList tasks={filteredTasks} />
                </div>
            </div>
        </div>
    );
}

// Inline styling definitions (re-used and enhanced)
const searchStyle = {
    padding: '10px', 
    width: '100%',
    boxSizing: 'border-box',
    border: '1px solid #ccc',
    borderRadius: '4px',
    fontSize: '1em',
    flexGrow: 1
};

export default App;