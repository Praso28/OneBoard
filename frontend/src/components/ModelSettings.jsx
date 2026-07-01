import { useState, useEffect } from 'react';
import axios from 'axios';
import { API_BASE_URL } from '../services/api';

const ModelSettings = ({ onClose }) => {
  const [ollamaModels, setOllamaModels] = useState([]);
  const [pullingModel, setPullingModel] = useState('');
  const [modelToPull, setModelToPull] = useState('');
  
  // Mapping of roles to models
  const [roleConfigs, setRoleConfigs] = useState({
    'discovery': 'deepseek-r1:14b',
    'planner': 'llama3.1',
    'strategy': 'deepseek-r1:14b',
    'auditor': 'llama3.1',
    'software_engineer': 'qwen2.5-coder:7b',
    'researcher': 'deepseek-r1:14b',
    'qa_engineer': 'llama3.1'
  });

  useEffect(() => {
    fetchOllamaModels();
    // In a real app, also fetch current roleConfigs from backend /config
  }, []);

  const fetchOllamaModels = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/config/models`);
      setOllamaModels(response.data.models || []);
    } catch (err) {
      console.error("Failed to fetch Ollama models via proxy.", err);
    }
  };

  const handlePullModel = async () => {
    if (!modelToPull) return;
    setPullingModel(modelToPull);
    try {
      // For production we rely on the backend proxy route /config/pull.
      // Assuming a backend route POST /config/pull:
      const response = await axios.post(`${API_BASE_URL}/config/pull`, { name: modelToPull });
      if (response.data.status === 'success') {
        alert(`Successfully pulled ${modelToPull}`);
        setModelToPull('');
        fetchOllamaModels();
      } else {
        alert('Failed to pull model.');
      }
    } catch (err) {
      alert(`Error pulling model: ${err.message}`);
    } finally {
      setPullingModel('');
    }
  };

  const saveConfigs = async () => {
    // Post to backend /config for each role
    try {
      for (const [role, model_name] of Object.entries(roleConfigs)) {
        await axios.post(`${API_BASE_URL}/config`, {
          role,
          model_name,
          endpoint_url: 'http://localhost:11434'
        });
      }
      alert('Global Agent Models updated!');
      onClose();
    } catch (err) {
      alert(`Failed to save configs: ${err.message}`);
    }
  };

  return (
    <div style={{
      position: 'fixed', top: 0, left: 0, right: 0, bottom: 0,
      background: 'rgba(0,0,0,0.8)', backdropFilter: 'blur(4px)',
      display: 'flex', justifyContent: 'center', alignItems: 'center',
      zIndex: 1000
    }}>
      <div className="glass-panel" style={{width: '600px', maxWidth: '90vw'}}>
        <h2 className="text-gradient" style={{marginBottom: '1.5rem'}}>Global Agent Models</h2>
        
        <div style={{marginBottom: '2rem'}}>
          <h3 style={{marginBottom: '0.5rem', fontSize: '1rem'}}>Pull New Model</h3>
          <div style={{display: 'flex', gap: '0.5rem'}}>
            <input 
              type="text" 
              placeholder="e.g., deepseek-r1:14b"
              value={modelToPull}
              onChange={e => setModelToPull(e.target.value)}
              style={{
                flex: 1, padding: '0.5rem', borderRadius: '4px',
                background: 'rgba(255,255,255,0.1)', border: '1px solid var(--glass-border)',
                color: 'white'
              }}
            />
            <button className="btn btn-primary" onClick={handlePullModel} disabled={!!pullingModel}>
              {pullingModel ? `Pulling ${pullingModel}...` : 'Pull Model'}
            </button>
          </div>
        </div>

        <div style={{display: 'flex', flexDirection: 'column', gap: '1rem', marginBottom: '2rem'}}>
          {Object.entries(roleConfigs).map(([role, currentModel]) => (
            <div key={role} style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center'}}>
              <span style={{textTransform: 'capitalize', fontWeight: '500'}}>{role.replace('_', ' ')}</span>
              <select 
                value={currentModel}
                onChange={e => setRoleConfigs({...roleConfigs, [role]: e.target.value})}
                style={{
                  padding: '0.5rem', borderRadius: '4px', width: '200px',
                  background: 'rgba(20,20,30,0.8)', border: '1px solid var(--glass-border)',
                  color: 'white'
                }}
              >
                <option value={currentModel}>{currentModel}</option>
                {ollamaModels.filter(m => m.name !== currentModel).map(m => (
                  <option key={m.name} value={m.name}>{m.name}</option>
                ))}
              </select>
            </div>
          ))}
        </div>

        <div style={{display: 'flex', justifyContent: 'flex-end', gap: '1rem'}}>
          <button className="btn btn-secondary" onClick={onClose}>Cancel</button>
          <button className="btn btn-primary" onClick={saveConfigs}>Save Configuration</button>
        </div>
      </div>
    </div>
  );
};

export default ModelSettings;
