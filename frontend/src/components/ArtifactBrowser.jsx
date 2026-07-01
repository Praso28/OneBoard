import { useState, useEffect } from 'react';
import { getArtifacts, reviewArtifact } from '../services/api';
import ConfirmationModal from './ConfirmationModal';

const ArtifactBrowser = ({ projectId, refreshTrigger }) => {
  const [artifacts, setArtifacts] = useState([]);
  const [selectedArtifact, setSelectedArtifact] = useState(null);
  const [rejectArtifactId, setRejectArtifactId] = useState(null);
  const [error, setError] = useState(null);
  
  useEffect(() => {
    fetchArtifacts();
    // No polling interval — parent passes refreshTrigger when WebSocket fires an agent event
  }, [projectId, refreshTrigger]);

  const fetchArtifacts = async () => {
    try {
      const data = await getArtifacts(projectId);
      setArtifacts(data);
    } catch (e) {
      console.error(e);
    }
  };

  const triggerReject = (id) => {
    setRejectArtifactId(id);
  };

  const handleReview = async (id, status, comments = "LGTM") => {
    try {
      await reviewArtifact(id, status, comments);
      fetchArtifacts();
      if (status === 'rejected') setRejectArtifactId(null);
      setError(null);
    } catch (e) {
      console.error(e);
      setError("Failed to submit review.");
    }
  };

  const formatContent = (content) => {
    if (!content) return "No content provided.";
    try {
      const parsed = JSON.parse(content);
      return JSON.stringify(parsed, null, 2);
    } catch (e) {
      return content;
    }
  };

  return (
    <div className="glass-panel" style={{marginBottom: '1.5rem'}}>
      <h2 style={{marginBottom: '1rem'}}>Artifacts & Outputs</h2>
      {error && <div style={{ color: 'var(--accent-error)', marginBottom: '1rem', fontSize: '0.875rem' }}>{error}</div>}
      {artifacts.length === 0 ? <p style={{color: 'var(--text-secondary)'}}>No artifacts generated yet.</p> : (
        <div style={{display: 'flex', flexDirection: 'column', gap: '0.5rem'}}>
          {artifacts.map(a => (
            <div key={a.id} style={{padding: '0.75rem', border: '1px solid var(--glass-border)', borderRadius: 'var(--border-radius-sm)', background: 'rgba(255,255,255,0.02)'}}>
              <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.5rem'}}>
                <strong 
                  style={{color: 'var(--accent-primary)', cursor: 'pointer', textDecoration: 'underline'}}
                  onClick={() => setSelectedArtifact(a)}
                >
                  {a.path_or_uri}
                </strong>
                <span style={{
                    fontSize: '0.8rem', padding: '2px 8px', borderRadius: '10px',
                    background: a.review_status === 'approved' ? 'rgba(0, 255, 204, 0.2)' : (a.review_status === 'rejected' ? 'rgba(255, 69, 0, 0.2)' : 'rgba(255,255,255,0.1)'),
                    color: a.review_status === 'approved' ? 'var(--accent-tertiary)' : (a.review_status === 'rejected' ? 'var(--accent-secondary)' : 'var(--text-secondary)')
                }}>
                    {(a.review_status || 'unknown').toUpperCase()}
                </span>
              </div>
              <div style={{fontSize: '0.9rem', color: 'var(--text-secondary)', marginBottom: '0.5rem'}}>Type: {a.type} | Owner: {a.owner}</div>
              
              {a.review_status === 'pending' && (
                <div style={{display: 'flex', gap: '0.5rem', marginTop: '0.5rem'}}>
                  <button className="btn btn-secondary" onClick={() => triggerReject(a.id)} style={{fontSize: '0.8rem', padding: '0.3rem 0.8rem'}}>Request Changes</button>
                  <button className="btn btn-primary" onClick={() => handleReview(a.id, 'approved')} style={{fontSize: '0.8rem', padding: '0.3rem 0.8rem'}}>Approve</button>
                </div>
              )}
            </div>
          ))}
        </div>
      )}

      <ConfirmationModal
        isOpen={!!rejectArtifactId}
        title="Request Changes"
        message="Please provide a reason for rejecting this artifact. The orchestrator will use this to correct the work."
        isPrompt={true}
        onConfirm={(reason) => handleReview(rejectArtifactId, 'rejected', reason)}
        onCancel={() => setRejectArtifactId(null)}
        confirmText="Submit Rejection"
      />

      {/* Artifact Content Preview Modal */}
      {selectedArtifact && (
        <div style={{
          position: 'fixed', top: 0, left: 0, right: 0, bottom: 0,
          backgroundColor: 'rgba(0, 0, 0, 0.8)', display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 1100, backdropFilter: 'blur(5px)'
        }} onClick={() => setSelectedArtifact(null)}>
          <div className="glass-panel" style={{
            width: '80%', maxWidth: '800px', maxHeight: '80vh', display: 'flex', flexDirection: 'column',
            boxShadow: '0 10px 30px rgba(0,0,0,0.5)', overflow: 'hidden'
          }} onClick={e => e.stopPropagation()}>
            <div style={{display: 'flex', justifyContent: 'space-between', borderBottom: '1px solid var(--glass-border)', paddingBottom: '1rem', marginBottom: '1rem'}}>
              <h3 style={{margin: 0, color: 'var(--text-primary)'}}>{selectedArtifact.path_or_uri}</h3>
              <button className="btn btn-secondary" onClick={() => setSelectedArtifact(null)} style={{padding: '0.2rem 0.5rem'}}>Close</button>
            </div>
            <div style={{overflowY: 'auto', flex: 1, background: 'rgba(0,0,0,0.3)', borderRadius: 'var(--border-radius-sm)', padding: '1rem'}}>
              <pre style={{margin: 0, whiteSpace: 'pre-wrap', wordBreak: 'break-word', color: 'var(--text-secondary)', fontSize: '0.9rem', fontFamily: 'monospace'}}>
                <code>{formatContent(selectedArtifact.content)}</code>
              </pre>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default ArtifactBrowser;
