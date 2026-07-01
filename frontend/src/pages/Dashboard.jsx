import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import ModelSettings from '../components/ModelSettings';
import ConfirmationModal from '../components/ConfirmationModal';
import { API_BASE_URL, createProject as apiCreateProject } from '../services/api';

const API_URL = API_BASE_URL;

function Dashboard() {
  const [projects, setProjects] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showSettings, setShowSettings] = useState(false);

  // Creation State
  const [isCreating, setIsCreating] = useState(false);
  const [newName, setNewName] = useState('');
  const [newDescription, setNewDescription] = useState('');
  
  // Deletion State
  const [deleteId, setDeleteId] = useState(null);
  const [isDeleteConfirmOpen, setIsDeleteConfirmOpen] = useState(false);

  useEffect(() => {
    fetchProjects();
  }, []);

  const fetchProjects = async () => {
    try {
      const response = await fetch(`${API_URL}/projects/`);
      if (!response.ok) throw new Error('Network response was not ok');
      const data = await response.json();
      setProjects(data);
      setLoading(false);
    } catch (error) {
      console.error('Error fetching projects:', error);
      setLoading(false);
    }
  };

  const handleCreateSubmit = async (e) => {
    e.preventDefault();
    if (!newName.trim()) return;
    try {
      await apiCreateProject(newName, newDescription);
      setIsCreating(false);
      setNewName('');
      setNewDescription('');
      fetchProjects();
    } catch (error) {
      console.error('Failed to create project:', error);
    }
  };

  const triggerDelete = (e, id) => {
    e.preventDefault();
    e.stopPropagation();
    setDeleteId(id);
    setIsDeleteConfirmOpen(true);
  };

  const executeDelete = async () => {
    setIsDeleteConfirmOpen(false);
    if (!deleteId) return;
    try {
      await fetch(`${API_URL}/projects/${deleteId}`, { method: 'DELETE' });
      setDeleteId(null);
      fetchProjects();
    } catch (error) {
      console.error('Failed to delete project:', error);
    }
  };

  return (
    <div className="dashboard">
      <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '2rem'}}>
        <div>
          <h1 className="text-gradient" style={{fontSize: '2.5rem', marginBottom: '0.5rem'}}>Active Projects</h1>
          <p style={{color: 'var(--text-secondary)'}}>Monitor your autonomous agent workspaces</p>
        </div>
        <div style={{display: 'flex', gap: '1rem'}}>
          <button className="btn btn-secondary" onClick={() => setShowSettings(true)}>
            ⚙️ Agent Settings
          </button>
          <button className="btn btn-primary" onClick={() => setIsCreating(true)}>
            + New Project
          </button>
        </div>
      </div>

      {isCreating && (
        <div className="glass-panel" style={{marginBottom: '2rem', animation: 'fadeIn 0.3s ease'}}>
          <h3 style={{marginBottom: '1rem', color: 'var(--accent-primary)'}}>Create New Project</h3>
          <form onSubmit={handleCreateSubmit} style={{display: 'flex', flexDirection: 'column', gap: '1rem'}}>
            <div>
              <label style={{display: 'block', color: 'var(--text-secondary)', marginBottom: '0.5rem', fontSize: '0.9rem'}}>Project Name</label>
              <input 
                type="text" 
                value={newName} 
                onChange={(e) => setNewName(e.target.value)} 
                required 
                placeholder="e.g. Acme Backend Migration"
                style={{
                  width: '100%', padding: '0.75rem', borderRadius: 'var(--border-radius-sm)',
                  background: 'rgba(20,20,30,0.8)', border: '1px solid var(--glass-border)',
                  color: 'white', outline: 'none'
                }}
              />
            </div>
            <div>
              <label style={{display: 'block', color: 'var(--text-secondary)', marginBottom: '0.5rem', fontSize: '0.9rem'}}>Board Goal / Context (Optional)</label>
              <textarea 
                value={newDescription} 
                onChange={(e) => setNewDescription(e.target.value)} 
                placeholder="Briefly describe the ultimate goal of this project to seed the Discovery Agent..."
                style={{
                  width: '100%', padding: '0.75rem', borderRadius: 'var(--border-radius-sm)',
                  background: 'rgba(20,20,30,0.8)', border: '1px solid var(--glass-border)',
                  color: 'white', outline: 'none', resize: 'vertical', minHeight: '80px'
                }}
              />
            </div>
            <div style={{display: 'flex', justifyContent: 'flex-end', gap: '1rem'}}>
              <button type="button" className="btn btn-secondary" onClick={() => setIsCreating(false)}>Cancel</button>
              <button type="submit" className="btn btn-primary" disabled={!newName.trim()}>Initialize Project</button>
            </div>
          </form>
        </div>
      )}

      {showSettings && <ModelSettings onClose={() => setShowSettings(false)} />}

      {loading ? (
        <div style={{textAlign: 'center', padding: '3rem'}}>Loading workspaces...</div>
      ) : (
        <div className="grid" style={{gridTemplateColumns: 'repeat(auto-fill, minmax(300px, 1fr))'}}>
          {projects.map(project => (
            <Link to={`/project/${project.id}`} key={project.id} style={{textDecoration: 'none'}}>
              <div className="glass-panel" style={{transition: 'transform 0.2s', cursor: 'pointer'}}>
                <h3 style={{color: 'var(--text-primary)', marginBottom: '0.5rem'}}>{project.name}</h3>
                <p style={{color: 'var(--text-secondary)', fontSize: '0.9rem', marginBottom: '1.5rem'}}>{project.description || 'No description'}</p>
                
                <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center', borderTop: '1px solid var(--glass-border)', paddingTop: '1rem'}}>
                  <span style={{
                    fontSize: '0.75rem', 
                    padding: '4px 8px', 
                    borderRadius: '12px',
                    backgroundColor: project.status === 'executing' ? 'rgba(0, 255, 204, 0.1)' : 'rgba(255,255,255,0.05)',
                    color: project.status === 'executing' ? 'var(--accent-tertiary)' : 'var(--text-secondary)'
                  }}>
                    {project.status.toUpperCase()}
                  </span>
                  <div style={{display: 'flex', alignItems: 'center', gap: '0.5rem'}}>
                    <span style={{fontSize: '0.8rem', color: 'var(--text-secondary)'}}>
                      ID: {project.id}
                    </span>
                    <button 
                      onClick={(e) => triggerDelete(e, project.id)}
                      style={{
                        background: 'none', border: 'none', color: 'var(--accent-secondary)', 
                        cursor: 'pointer', fontSize: '1.2rem', padding: '0 4px'
                      }}
                      title="Delete Project"
                    >
                      ×
                    </button>
                  </div>
                </div>
              </div>
            </Link>
          ))}
          {projects.length === 0 && (
            <div className="glass-panel" style={{gridColumn: '1 / -1', textAlign: 'center', padding: '4rem 2rem'}}>
              <h3>No projects found</h3>
              <p style={{color: 'var(--text-secondary)', marginTop: '0.5rem'}}>Create a new project to unleash the agents.</p>
            </div>
          )}
        </div>
      )}

      <ConfirmationModal
        isOpen={isDeleteConfirmOpen}
        title="Delete Project"
        message="Are you sure you want to delete this project and all its agents/workspaces? This action is permanent."
        onConfirm={executeDelete}
        onCancel={() => { setIsDeleteConfirmOpen(false); setDeleteId(null); }}
        confirmText="Yes, Delete"
      />
    </div>
  );
}

export default Dashboard;
