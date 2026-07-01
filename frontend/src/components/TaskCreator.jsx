import { useState } from 'react';
import { createTask } from '../services/api';

const TaskCreator = ({ milestoneId, onTaskCreated }) => {
  const [instruction, setInstruction] = useState('');
  const [agent, setAgent] = useState('Software Engineer');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!instruction.trim() || !milestoneId) return;

    setLoading(true);
    try {
      await createTask({
        milestone_id: milestoneId,
        assigned_agent: agent,
        instruction: instruction
      });
      setInstruction('');
      if (onTaskCreated) onTaskCreated();
    } catch (err) {
      alert("Error dispatching task: " + err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="glass-panel" style={{marginTop: '1.5rem'}}>
      <h3 style={{marginBottom: '1rem'}}>Dispatch Manual Task to Orchestrator</h3>
      <form onSubmit={handleSubmit} style={{display: 'flex', flexDirection: 'column', gap: '1rem'}}>
        <div style={{display: 'flex', gap: '1rem'}}>
          <select 
            value={agent} 
            onChange={e => setAgent(e.target.value)}
            style={{
              padding: '0.75rem', borderRadius: 'var(--border-radius-sm)',
              background: 'rgba(20,20,30,0.8)', border: '1px solid var(--glass-border)',
              color: 'white', outline: 'none', width: '200px'
            }}
          >
            <option value="Software Engineer">Software Engineer</option>
            <option value="Backend Developer">Backend Developer</option>
            <option value="Frontend Developer">Frontend Developer</option>
            <option value="QA Engineer">QA Engineer</option>
            <option value="Researcher">Researcher</option>
          </select>
          
          <input 
            type="text" 
            value={instruction}
            onChange={e => setInstruction(e.target.value)}
            placeholder="e.g. Add a README.md file"
            style={{
              flex: 1, padding: '0.75rem', borderRadius: 'var(--border-radius-sm)',
              background: 'rgba(20,20,30,0.8)', border: '1px solid var(--glass-border)',
              color: 'white', outline: 'none'
            }}
          />
        </div>
        
        <button type="submit" className="btn btn-primary" style={{alignSelf: 'flex-end'}} disabled={loading || !instruction.trim()}>
          {loading ? 'Dispatching...' : 'Dispatch Task'}
        </button>
      </form>
    </div>
  );
};

export default TaskCreator;
