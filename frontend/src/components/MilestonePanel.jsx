import { useState } from 'react';
import { approveMilestone, getTasks } from '../services/api';
import ConfirmationModal from './ConfirmationModal';

const STATUS_COLORS = {
  active:    { bg: 'rgba(0, 255, 204, 0.1)',  text: 'var(--accent-tertiary)' },
  completed: { bg: 'rgba(0, 200, 100, 0.12)', text: '#00c864' },
  blocked:   { bg: 'rgba(255, 80,  80, 0.1)', text: '#ff5050' },
  rejected:  { bg: 'rgba(255, 80,  80, 0.1)', text: '#ff5050' },
  draft:     { bg: 'rgba(255,255,255,0.05)',   text: 'var(--text-secondary)' },
  approved:  { bg: 'rgba(100,160,255, 0.1)',   text: '#64a0ff' },
  archived:  { bg: 'rgba(255,255,255,0.04)',   text: 'var(--text-muted)' },
};

const MilestonePanel = ({ milestones, onRefine, onMilestoneApproved }) => {
  const [approving, setApproving] = useState(null);
  const [expanded, setExpanded]   = useState(null);
  const [error, setError]         = useState(null);
  const [confirmApproveId, setConfirmApproveId] = useState(null);
  const [tasksByMilestone, setTasksByMilestone] = useState({}); // milestoneId -> Task[]

  const handleExpand = async (milestoneId) => {
    const isExpanded = expanded === milestoneId;
    setExpanded(isExpanded ? null : milestoneId);
    if (!isExpanded && !tasksByMilestone[milestoneId]) {
      try {
        const tasks = await getTasks(milestoneId);
        setTasksByMilestone(prev => ({ ...prev, [milestoneId]: tasks }));
      } catch (e) {
        console.error('Failed to fetch tasks for milestone', milestoneId, e);
      }
    }
  };

  if (!milestones || milestones.length === 0) return null;

  const handleApprove = async () => {
    if (!confirmApproveId) return;
    const milestoneId = confirmApproveId;
    setConfirmApproveId(null);
    setApproving(milestoneId);
    setError(null);
    try {
      await approveMilestone(milestoneId);
      if (onMilestoneApproved) onMilestoneApproved(milestoneId);
    } catch (err) {
      setError(`Failed to approve milestone: ${err.message}`);
    } finally {
      setApproving(null);
    }
  };

  return (
    <div className="glass-panel" style={{ marginBottom: '1.5rem' }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
        <h2 style={{ margin: 0 }}>Milestones</h2>
        {onRefine && (
          <button
            className="btn btn-secondary"
            onClick={onRefine}
            style={{ padding: '0.4rem 1rem', fontSize: '0.8rem' }}
          >
            ↩ Refine (Back to Discovery)
          </button>
        )}
      </div>

      {error && (
        <div style={{ color: '#ff5050', fontSize: '0.85rem', marginBottom: '0.75rem', padding: '0.5rem 0.75rem', background: 'rgba(255,80,80,0.08)', borderRadius: '6px' }}>
          {error}
        </div>
      )}

      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
        {milestones.map((m) => {
          const colors = STATUS_COLORS[m.status] || STATUS_COLORS.draft;
          const isExpanded = expanded === m.id;
          const isDraft = m.status === 'draft';
          const isApprovingThis = approving === m.id;

          return (
            <div
              key={m.id}
              style={{
                border: '1px solid var(--glass-border)',
                borderRadius: 'var(--border-radius-sm)',
                background: 'rgba(255,255,255,0.02)',
                overflow: 'hidden',
              }}
            >
              {/* Milestone row */}
              <div
                style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '0.75rem 1rem', cursor: 'pointer' }}
                onClick={() => handleExpand(m.id)}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem', flex: 1, minWidth: 0 }}>
                  <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)', userSelect: 'none' }}>
                    {isExpanded ? '▾' : '▸'}
                  </span>
                  <span style={{ fontWeight: 600, color: 'var(--text-primary)', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>
                    {m.title}
                  </span>
                </div>

                <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem', flexShrink: 0 }}>
                  <span style={{
                    fontSize: '0.75rem', padding: '2px 10px', borderRadius: '10px',
                    background: colors.bg, color: colors.text, fontWeight: 600, letterSpacing: '0.03em'
                  }}>
                    {(m.status || 'draft').toUpperCase()}
                  </span>

                  {/* Activate button now inside the expanded area to ensure criteria is read, but we can keep a badge here */}
                  {isDraft && !isExpanded && (
                    <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>(Click to review)</span>
                  )}
                </div>
              </div>

              {/* Expanded detail */}
              {isExpanded && (
                <div style={{ padding: '0 1rem 0.9rem', borderTop: '1px solid var(--glass-border)', paddingTop: '0.75rem' }}>
                  {m.description && (
                    <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', margin: '0 0 0.5rem' }}>
                      {m.description}
                    </p>
                  )}
                  {m.completion_criteria && (
                    <div style={{ fontSize: '0.85rem', color: 'var(--text-primary)', background: 'rgba(255, 215, 0, 0.05)', border: '1px solid rgba(255, 215, 0, 0.2)', borderRadius: '6px', padding: '0.75rem 1rem', marginTop: '0.5rem' }}>
                      <strong style={{ color: 'var(--accent-primary)', display: 'block', marginBottom: '0.25rem' }}>Expected Outcomes (Completion Criteria): </strong>
                      {m.completion_criteria}
                    </div>
                  )}

                  {/* Task list for board review before approving */}
                  {tasksByMilestone[m.id] && tasksByMilestone[m.id].length > 0 && (
                    <div style={{ marginTop: '0.75rem' }}>
                      <strong style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', textTransform: 'uppercase', letterSpacing: '0.05em' }}>Planned Tasks</strong>
                      <div style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem', marginTop: '0.4rem' }}>
                        {tasksByMilestone[m.id].map(task => (
                          <div key={task.id} style={{ display: 'flex', alignItems: 'flex-start', gap: '0.5rem', padding: '0.5rem 0.75rem', background: 'rgba(255,255,255,0.02)', border: '1px solid var(--glass-border)', borderRadius: '6px' }}>
                            <span style={{ fontSize: '0.75rem', padding: '1px 6px', borderRadius: '8px', flexShrink: 0, background: task.status === 'completed' ? 'rgba(0,200,100,0.15)' : task.status === 'running' ? 'rgba(0,255,204,0.15)' : 'rgba(255,255,255,0.07)', color: task.status === 'completed' ? '#00c864' : task.status === 'running' ? 'var(--accent-tertiary)' : 'var(--text-muted)' }}>
                              {task.status}
                            </span>
                            <span style={{ fontSize: '0.82rem', color: 'var(--text-primary)' }}>{task.instruction}</span>
                            <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)', flexShrink: 0, marginLeft: 'auto' }}>{task.assigned_agent}</span>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}

                  {isDraft && (
                    <div style={{ marginTop: '1rem', display: 'flex', justifyContent: 'flex-end', borderTop: '1px solid var(--glass-border)', paddingTop: '1rem' }}>
                       <button
                         className="btn btn-primary"
                         disabled={isApprovingThis}
                         onClick={() => setConfirmApproveId(m.id)}
                         style={{ padding: '0.6rem 1.5rem', fontSize: '0.9rem', fontWeight: 'bold' }}
                       >
                         {isApprovingThis ? 'Activating…' : '✓ Approve & Start Cycle'}
                       </button>
                    </div>
                  )}
                </div>
              )}
            </div>
          );
        })}
      </div>

      <ConfirmationModal
        isOpen={!!confirmApproveId}
        title="Approve Milestone Cycle"
        message="Are you sure you want to approve this milestone? The Orchestrator will instantly deploy agents to begin execution against the specified completion criteria."
        onConfirm={handleApprove}
        onCancel={() => setConfirmApproveId(null)}
        confirmText="Yes, Start Cycle"
      />
    </div>
  );
};

export default MilestonePanel;
