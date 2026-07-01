import React from 'react';

const renderList = (items) => {
  if (!items || !Array.isArray(items) || items.length === 0) return <span style={{color: 'var(--text-muted)'}}>None specified</span>;
  return (
    <ul style={{ margin: '0.25rem 0 0 1.2rem', padding: 0, color: 'var(--text-secondary)' }}>
      {items.map((item, i) => <li key={i} style={{marginBottom: '0.25rem'}}>{item}</li>)}
    </ul>
  );
};

const ConstitutionView = ({ constitution }) => {
  if (!constitution) return null;
  
  return (
    <div className="glass-panel" style={{marginBottom: '1.5rem'}}>
      <h2 style={{marginBottom: '1rem'}}>Project Constitution</h2>
      
      <div style={{ display: 'grid', gridTemplateColumns: '1fr', gap: '1.2rem' }}>
        
        {/* Primary Definitions */}
        <div style={{ padding: '1rem', background: 'rgba(255,255,255,0.02)', borderRadius: 'var(--border-radius-sm)', border: '1px solid var(--glass-border)' }}>
          <h4 style={{ margin: '0 0 0.5rem 0', color: 'var(--accent-secondary)' }}>Core Objective</h4>
          <p style={{ margin: 0, color: 'var(--text-primary)' }}>{constitution.objective || 'Not specified'}</p>
        </div>

        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
          <div style={{ padding: '1rem', background: 'rgba(255,255,255,0.02)', borderRadius: 'var(--border-radius-sm)', border: '1px solid var(--glass-border)' }}>
            <h4 style={{ margin: '0 0 0.5rem 0', color: 'var(--accent-primary)' }}>Scope</h4>
            <p style={{ margin: 0, color: 'var(--text-secondary)' }}>{constitution.scope || 'Not specified'}</p>
          </div>
          <div style={{ padding: '1rem', background: 'rgba(255,255,255,0.02)', borderRadius: 'var(--border-radius-sm)', border: '1px solid var(--glass-border)' }}>
            <h4 style={{ margin: '0 0 0.5rem 0', color: '#ff8888' }}>Out of Scope</h4>
            <p style={{ margin: 0, color: 'var(--text-secondary)' }}>{constitution.out_of_scope || 'Not specified'}</p>
          </div>
        </div>

        {/* Lists Section */}
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '1rem' }}>
          <div>
            <strong style={{color: 'var(--text-primary)'}}>Assumptions</strong>
            {renderList(constitution.assumptions)}
          </div>
          <div>
            <strong style={{color: 'var(--text-primary)'}}>Constraints</strong>
            {renderList(constitution.constraints)}
          </div>
          <div>
            <strong style={{color: 'var(--text-primary)'}}>Risks</strong>
            {renderList(constitution.risks)}
          </div>
          <div>
            <strong style={{color: 'var(--text-primary)'}}>Success Metrics</strong>
            {renderList(constitution.success_metrics)}
          </div>
        </div>

        {/* Planning Section */}
        {(constitution.milestones_plan?.length > 0 || constitution.staffing_plan?.length > 0) && (
          <div style={{ marginTop: '0.5rem', paddingTop: '1rem', borderTop: '1px solid var(--glass-border)', display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
            {constitution.milestones_plan?.length > 0 && (
              <div>
                <strong style={{color: 'var(--text-primary)'}}>Proposed Milestones</strong>
                {renderList(constitution.milestones_plan)}
              </div>
            )}
            {constitution.staffing_plan?.length > 0 && (
              <div>
                <strong style={{color: 'var(--text-primary)'}}>Required Roles</strong>
                {renderList(constitution.staffing_plan)}
              </div>
            )}
          </div>
        )}

      </div>
    </div>
  );
};

export default ConstitutionView;
