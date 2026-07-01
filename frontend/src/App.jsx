import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom';
import Dashboard from './pages/Dashboard';
import ProjectView from './pages/ProjectView';
import './index.css';

function App() {
  return (
    <Router>
      <div className="app-container">
        <nav className="navbar">
          <div className="nav-brand">
            <span className="status-indicator status-live"></span>
            <span className="text-gradient">OneBoard</span>
            <span style={{fontSize: '0.8rem', color: 'var(--text-secondary)', marginLeft: '10px'}}>Autonomous Agent Platform</span>
          </div>
          <div className="nav-links" style={{display: 'flex', gap: '1rem'}}>
            <Link to="/" className="btn btn-secondary">Dashboard</Link>
          </div>
        </nav>
        
        <main className="container">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/project/:id" element={<ProjectView />} />
          </Routes>
        </main>
      </div>
    </Router>
  );
}

export default App;
