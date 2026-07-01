import { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import { getDashboardData, refineProject, ratifyProject, generatePlan, API_BASE_URL } from '../services/api';
import AgentFeed from '../components/AgentFeed';
import DiscoveryChat from '../components/DiscoveryChat';
import TaskCreator from '../components/TaskCreator';
import ConstitutionView from '../components/ConstitutionView';
import ArtifactBrowser from '../components/ArtifactBrowser';
import MilestonePanel from '../components/MilestonePanel';
import ConfirmationModal from '../components/ConfirmationModal';

function ProjectView() {
  const { id } = useParams();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  
  const [isConfirmRefineOpen, setIsConfirmRefineOpen] = useState(false);
  const [isConfirmAuthOpen, setIsConfirmAuthOpen] = useState(false);
  const [wsEventCount, setWsEventCount] = useState(0); // increments on each WS event to trigger child refreshes

  useEffect(() => {
    fetchProjectData();
    
    // Replace polling with WebSocket listener
    const wsUrl = API_BASE_URL.replace('http', 'ws');
    const ws = new WebSocket(`${wsUrl}/ws/project/${id}`);
    
    ws.onmessage = (event) => {
      // Refresh data and notify children on any backend broadcast event
      fetchProjectData();
      setWsEventCount(c => c + 1);
    };
    
    ws.onerror = (err) => {
      console.error("ProjectView WebSocket Error:", err);
    };

    return () => {
      ws.close();
    };
  }, [id]);

  const fetchProjectData = async () => {
    try {
      const responseData = await getDashboardData(id);
      setData(responseData);
      setError(null);
    } catch (err) {
      console.error('Error fetching project data:', err);
      setError(err.message || 'Failed to load project.');
    } finally {
      setLoading(false);
    }
  };

  const triggerRefine = () => setIsConfirmRefineOpen(true);
  const executeRefine = async () => {
    setIsConfirmRefineOpen(false);
    try {
      await refineProject(id);
      fetchProjectData();
    } catch (e) {
      console.error(e);
      setError("Failed to refine project.");
    }
  };

  const triggerAuthorize = () => setIsConfirmAuthOpen(true);
  const executeAuthorize = async () => {
    setIsConfirmAuthOpen(false);
    setLoading(true);
    try {
      await ratifyProject(id);
      await generatePlan(id);
      fetchProjectData();
    } catch (e) {
      console.error(e);
      setError("Failed to authorize execution: " + e.message);
      setLoading(false);
    }
  };

  if (loading) return <div style={{padding: '3rem', textAlign: 'center'}}>Loading Workspace...</div>;

  if (error || !data) return (
    <div style={{padding: '3rem', textAlign: 'center'}}>
      <p style={{color: 'var(--accent-secondary)', marginBottom: '1rem'}}>⚠️ {error || 'Failed to load project data.'}</p>
      <button className="btn btn-secondary" onClick={fetchProjectData}>Retry</button>
    </div>
  );

  const { project, constitution, active_tasks, milestones } = data;
  
  const isDiscoveryPhase = project.status === 'draft';
  const isRatificationPhase = project.status === 'planning';
  const isCompletedPhase = project.status === 'completed';
  
  return (
    <>
    <div style={{display: 'flex', gap: '2rem', height: 'calc(100vh - 120px)'}}>
      
      {/* Left Column: Context & Actions */}
      <div style={{flex: '1 1 50%', display: 'flex', flexDirection: 'column', gap: '1.5rem', overflowY: 'auto', paddingRight: '1rem'}}>
        <div className="glass-panel">
          <div style={{display: 'flex', justifyContent: 'space-between'}}>
            <h1 className="text-gradient" style={{fontSize: '2rem', marginBottom: '0.5rem'}}>{project.name}</h1>
            <span style={{color: 'var(--text-secondary)'}}>
              Status: <b style={{color: 'var(--text-primary)'}}>
                {isDiscoveryPhase ? 'Discovery' : isRatificationPhase ? 'Board Ratification' : isCompletedPhase ? 'Completed' : 'Execution'}
              </b>
            </span>
          </div>
          <p style={{color: 'var(--text-secondary)'}}>{project.description}</p>
        </div>

        {isDiscoveryPhase ? (
          <DiscoveryChat projectId={project.id} onStatusChange={fetchProjectData} initialHistory={project.discovery_history} />
        ) : isRatificationPhase ? (
          <>
            <div style={{
              background: 'rgba(255, 215, 0, 0.05)', 
              border: '1px solid rgba(255, 215, 0, 0.3)', 
              borderRadius: 'var(--border-radius-md)', 
              padding: '1.5rem',
              display: 'flex',
              flexDirection: 'column',
              gap: '1rem'
            }}>
              <h2 style={{margin: 0, color: 'var(--accent-primary)'}}>Board Ratification Required</h2>
              <p style={{margin: 0, color: 'var(--text-secondary)', fontSize: '0.95rem'}}>
                The Strategy Agent and Auditor have finalized the technical architecture. Please review the Constitution below and the Architecture Document in the Artifacts tab.
              </p>
              <div style={{display: 'flex', gap: '1rem', marginTop: '0.5rem'}}>
                <button className="btn btn-secondary" onClick={triggerRefine}>
                  Reject & Refine Scope
                </button>
                <button className="btn btn-primary" onClick={triggerAuthorize} style={{flex: 1}}>
                  ✓ Authorize Execution (Ratify Project)
                </button>
              </div>
            </div>
            
            <ConstitutionView constitution={constitution} />
            <ArtifactBrowser projectId={project.id} />
          </>
        ) : isCompletedPhase ? (
          <>
            <div style={{
              background: 'rgba(0, 255, 204, 0.05)', 
              border: '1px solid rgba(0, 255, 204, 0.3)', 
              borderRadius: 'var(--border-radius-md)', 
              padding: '1.5rem',
              display: 'flex',
              flexDirection: 'column',
              gap: '1rem'
            }}>
              <h2 style={{margin: 0, color: 'var(--accent-primary)'}}>Project Execution Completed</h2>
              <p style={{margin: 0, color: 'var(--text-secondary)', fontSize: '0.95rem'}}>
                All milestones have been successfully completed. You can review the final artifacts and milestone history below.
              </p>
            </div>
            
            <ConstitutionView constitution={constitution} />
            <MilestonePanel
              milestones={milestones}
              onRefine={() => {}}
              onMilestoneApproved={() => {}}
            />
            <ArtifactBrowser projectId={project.id} refreshTrigger={wsEventCount} />
          </>
        ) : (
          <>
            <ConstitutionView constitution={constitution} />
            <MilestonePanel
              milestones={milestones}
              onRefine={triggerRefine}
              onMilestoneApproved={() => fetchProjectData()}
            />
            <ArtifactBrowser projectId={project.id} refreshTrigger={wsEventCount} />

            <div className="glass-panel" style={{flex: 1}}>
              <h2 style={{marginBottom: '1rem'}}>Orchestrator Task Queue</h2>
              {active_tasks && active_tasks.length > 0 ? (
                <div style={{display: 'flex', flexDirection: 'column', gap: '1rem'}}>
                  {active_tasks.map(task => (
                    <div key={task.id} style={{
                      padding: '1rem', 
                      borderRadius: 'var(--border-radius-sm)', 
                      background: 'rgba(255,255,255,0.03)',
                      border: '1px solid var(--glass-border)'
                    }}>
                      <div style={{display: 'flex', justifyContent: 'space-between', marginBottom: '0.5rem'}}>
                        <strong style={{color: 'var(--accent-primary)'}}>{task.assigned_agent || 'Unassigned'}</strong>
                        <span style={{
                          fontSize: '0.8rem', padding: '2px 8px', borderRadius: '10px',
                          background: task.status === 'running' ? 'rgba(0, 255, 204, 0.2)' : 'rgba(255, 69, 0, 0.2)',
                          color: task.status === 'running' ? 'var(--accent-tertiary)' : 'var(--text-primary)'
                        }}>{task.status}</span>
                      </div>
                      <p style={{fontSize: '0.9rem', color: 'var(--text-primary)'}}>{task.instruction}</p>
                    </div>
                  ))}
                </div>
              ) : (
                <p style={{color: 'var(--text-secondary)'}}>No active tasks.</p>
              )}
            </div>
            
            {project.current_milestone_id ? (
              <TaskCreator milestoneId={project.current_milestone_id} onTaskCreated={fetchProjectData} />
            ) : (
              <div className="glass-panel" style={{color: 'var(--text-secondary)', textAlign: 'center'}}>
                No active milestone — approve a milestone to dispatch tasks.
              </div>
            )}
          </>
        )}
      </div>

      {/* Right Column: WebSocket Agent Feed (Hidden in Discovery & Ratification) */}
      {(!isDiscoveryPhase && !isRatificationPhase) && (
        <div style={{flex: '1 1 50%'}}>
          <AgentFeed projectId={project.id} />
        </div>
      )}

    </div>

      <ConfirmationModal
        isOpen={isConfirmRefineOpen}
        title="Refine Scope"
        message="Are you sure you want to return this project to the Discovery phase? This will reset the current draft constitution."
        onConfirm={executeRefine}
        onCancel={() => setIsConfirmRefineOpen(false)}
        confirmText="Yes, Refine Project"
      />

      <ConfirmationModal
        isOpen={isConfirmAuthOpen}
        title="Authorize Execution"
        message="Are you sure you want to authorize execution? This will lock the constitution and strategy, and begin task planning."
        onConfirm={executeAuthorize}
        onCancel={() => setIsConfirmAuthOpen(false)}
        confirmText="Authorize & Begin"
      />

    </>
  );
}

export default ProjectView;
