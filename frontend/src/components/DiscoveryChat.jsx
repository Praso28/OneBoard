import { useState, useRef, useEffect } from 'react';
import { submitDiscovery, createConstitution, approveConstitution as apiApproveConstitution, submitStrategyAudit } from '../services/api';
import ConfirmationModal from './ConfirmationModal';

const DiscoveryChat = ({ projectId, onStatusChange, initialHistory = [] }) => {
  const [messages, setMessages] = useState(initialHistory);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  
  // New States for Approval Flow
  const [currentReport, setCurrentReport] = useState(null);
  const [awaitingApproval, setAwaitingApproval] = useState(false);
  const [approvalLoading, setApprovalLoading] = useState(false);
  const [isConfirmOpen, setIsConfirmOpen] = useState(false);

  const feedEndRef = useRef(null);

  useEffect(() => {
    feedEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, currentReport, awaitingApproval]);

  const sendMessage = async (e) => {
    e.preventDefault();
    if (!input.trim()) return;

    const userMessage = { role: 'user', content: input };
    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setLoading(true);
    setAwaitingApproval(false); // Reset if user typed something new
    setCurrentReport(null);

    try {
      const data = await submitDiscovery(projectId, userMessage.content);
      
      let systemContent = data.message || '';
      let isReport = false;
      let reportData = null;

      if (data.action === 'ask_questions' && data.questions) {
        systemContent += '\n\nQuestions:\n' + data.questions.map(q => `• ${q}`).join('\n');
      } else if (data.action === 'generate_report' && data.report) {
        isReport = true;
        reportData = data.report;
      }

      setMessages(prev => [...prev, { role: 'system', content: systemContent, isReport, reportData }]);

      if (isReport) {
        setCurrentReport(reportData);
        setAwaitingApproval(true);
      }
    } catch (err) {
      setMessages(prev => [...prev, { role: 'system', content: 'Error connecting to Discovery Agent.' }]);
    } finally {
      setLoading(false);
    }
  };

  const handleApproveClick = () => {
    if (!currentReport) return;
    setIsConfirmOpen(true);
  };

  const executeApproval = async () => {
    setIsConfirmOpen(false);
    
    setApprovalLoading(true);
    try {
      const ensureArray = (val) => Array.isArray(val) ? val : (val ? [String(val)] : []);
      const ensureString = (val) => typeof val === 'string' ? val : (val ? JSON.stringify(val) : "");

      // 1. Create the Constitution
      const createRes = await createConstitution({
        project_id: parseInt(projectId, 10),
        objective: ensureString(currentReport.objective),
        scope: ensureString(currentReport.scope),
        out_of_scope: ensureString(currentReport.out_of_scope),
        assumptions: ensureArray(currentReport.assumptions),
        constraints: ensureArray(currentReport.constraints),
        risks: ensureArray(currentReport.risks),
        success_metrics: ensureArray(currentReport.success_metrics),
        milestones_plan: Array.isArray(currentReport.milestones_plan) ? currentReport.milestones_plan : [],
        staffing_plan: Array.isArray(currentReport.staffing_plan) ? currentReport.staffing_plan : []
      });
      
      const constitutionId = createRes.id;
      
      // 2. Approve the Constitution
      await apiApproveConstitution(constitutionId);
      
      // 3. Run Strategy and Audit
      const auditRes = await submitStrategyAudit(projectId);
      
      if (auditRes && auditRes.audit && auditRes.audit.approved === false) {
         alert("The Auditor Agent has rejected the proposed strategy. Please check the Artifacts tab for details and redefine the scope.");
         setApprovalLoading(false);
         return; // Halt approval flow
      }
      
      // 4. We DO NOT generate the plan here anymore. We wait for board ratification.
      // Notify parent to change state to Planning (which will show the Ratification screen)
      onStatusChange(); 
    } catch (err) {
      console.error('Failed to approve/plan', err);
      const errorMsg = err.message;
      alert("Error approving plan: " + errorMsg);
    } finally {
      setApprovalLoading(false);
    }
  };

  const handleRedefine = () => {
    setAwaitingApproval(false);
    setInput("I need to change some parts of the scope. ");
  };

  return (
    <div className="glass-panel" style={{display: 'flex', flexDirection: 'column', height: '100%', maxHeight: '600px'}}>
      <div style={{borderBottom: '1px solid var(--glass-border)', paddingBottom: '1rem', marginBottom: '1rem'}}>
        <h3 style={{display: 'flex', alignItems: 'center', gap: '0.5rem', margin: 0}}>
          <span style={{color: 'var(--accent-primary)'}}>💡</span>
          Discovery Agent Chat
        </h3>
      </div>
      
      <div className="agent-feed" style={{flex: 1, padding: '1rem', overflowY: 'auto'}}>
        {messages.map((msg, idx) => (
          <div key={idx} style={{
            display: 'flex',
            flexDirection: 'column',
            alignItems: msg.role === 'user' ? 'flex-end' : 'flex-start',
            marginBottom: '1rem'
          }}>
            <span style={{fontSize: '0.8rem', color: 'var(--text-secondary)', marginBottom: '0.2rem'}}>
              {msg.role === 'user' ? 'You' : 'Discovery Agent'}
            </span>
            <div style={{
              background: msg.role === 'user' ? 'var(--accent-primary)' : 'rgba(255,255,255,0.05)',
              padding: '0.75rem 1rem',
              borderRadius: 'var(--border-radius-md)',
              maxWidth: '85%',
            }}>
              <div style={{whiteSpace: 'pre-wrap', marginBottom: msg.isReport ? '1rem' : 0}}>
                {msg.content}
              </div>
              
              {/* Report Formatting */}
              {msg.isReport && msg.reportData && (
                <div style={{
                  background: 'rgba(0,0,0,0.2)',
                  border: '1px solid var(--glass-border)',
                  borderRadius: 'var(--border-radius-sm)',
                  padding: '1rem',
                  display: 'flex',
                  flexDirection: 'column',
                  gap: '0.75rem',
                  fontSize: '0.9rem',
                  marginTop: '0.5rem'
                }}>
                  <h4 style={{margin: 0, color: 'var(--accent-secondary)'}}>Proposed Scope Report</h4>
                  
                  {msg.reportData.objective && (
                    <div><strong style={{color: 'var(--text-primary)'}}>Objective:</strong> <span style={{color: 'var(--text-secondary)'}}>{msg.reportData.objective}</span></div>
                  )}
                  {msg.reportData.scope && (
                    <div><strong style={{color: 'var(--text-primary)'}}>Scope:</strong> <span style={{color: 'var(--text-secondary)'}}>{msg.reportData.scope}</span></div>
                  )}
                  {msg.reportData.out_of_scope && (
                    <div><strong style={{color: 'var(--text-primary)'}}>Out of Scope:</strong> <span style={{color: 'var(--text-secondary)'}}>{msg.reportData.out_of_scope}</span></div>
                  )}
                  
                  <div style={{display: 'flex', gap: '1rem', flexWrap: 'wrap'}}>
                    {msg.reportData.assumptions?.length > 0 && (
                      <div style={{flex: 1, minWidth: '200px'}}>
                        <strong style={{color: 'var(--text-primary)'}}>Assumptions:</strong>
                        <ul style={{margin: '0.25rem 0 0 1rem', padding: 0, color: 'var(--text-secondary)'}}>
                          {msg.reportData.assumptions.map((a, i) => <li key={i}>{a}</li>)}
                        </ul>
                      </div>
                    )}
                    {msg.reportData.constraints?.length > 0 && (
                      <div style={{flex: 1, minWidth: '200px'}}>
                        <strong style={{color: 'var(--text-primary)'}}>Constraints:</strong>
                        <ul style={{margin: '0.25rem 0 0 1rem', padding: 0, color: 'var(--text-secondary)'}}>
                          {msg.reportData.constraints.map((c, i) => <li key={i}>{c}</li>)}
                        </ul>
                      </div>
                    )}
                    {msg.reportData.risks?.length > 0 && (
                      <div style={{flex: 1, minWidth: '200px'}}>
                        <strong style={{color: 'var(--text-primary)'}}>Risks:</strong>
                        <ul style={{margin: '0.25rem 0 0 1rem', padding: 0, color: 'var(--text-secondary)'}}>
                          {msg.reportData.risks.map((r, i) => <li key={i}>{r}</li>)}
                        </ul>
                      </div>
                    )}
                  </div>
                </div>
              )}
            </div>
          </div>
        ))}
        {loading && <div style={{color: 'var(--text-secondary)'}}>Discovery Agent is thinking...</div>}
        
        {/* Approve / Redefine Action Buttons */}
        {awaitingApproval && !loading && (
           <div style={{
             display: 'flex', 
             gap: '1rem', 
             marginTop: '1rem', 
             padding: '1rem', 
             background: 'rgba(255,255,255,0.05)', 
             borderRadius: 'var(--border-radius-md)',
             border: '1px solid var(--accent-secondary)',
             alignItems: 'center',
             justifyContent: 'space-between',
             flexWrap: 'wrap'
           }}>
             <span style={{fontSize: '0.9rem', color: 'var(--text-primary)'}}>
               The scope report is ready. Do you want to approve it and proceed to the strategy architecture phase?
             </span>
             <div style={{display: 'flex', gap: '0.5rem'}}>
               <button className="btn btn-secondary" onClick={handleRedefine} disabled={approvalLoading}>
                 Redefine Scope
               </button>
               <button className="btn btn-primary" onClick={handleApproveClick} disabled={approvalLoading}>
                 {approvalLoading ? 'Processing...' : 'Approve Scope & Generate Strategy'}
               </button>
             </div>
           </div>
        )}
        
        <div ref={feedEndRef} />
      </div>

      <form onSubmit={sendMessage} style={{display: 'flex', gap: '0.5rem', marginTop: '1rem', borderTop: '1px solid var(--glass-border)', paddingTop: '1rem'}}>
        <textarea 
          value={input}
          onChange={e => setInput(e.target.value)}
          placeholder={awaitingApproval ? "Type here to redefine..." : "Describe your project requirements..."}
          style={{
            flex: 1, padding: '0.75rem', borderRadius: 'var(--border-radius-sm)',
            background: 'rgba(20,20,30,0.8)', border: '1px solid var(--glass-border)',
            color: 'white', outline: 'none', resize: 'vertical', minHeight: '60px'
          }}
          onKeyDown={(e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
              e.preventDefault();
              sendMessage(e);
            }
          }}
          disabled={approvalLoading}
        />
        <button type="submit" className="btn btn-secondary" disabled={loading || approvalLoading || !input.trim()} style={{alignSelf: 'flex-end'}}>Send</button>
      </form>

      <ConfirmationModal
        isOpen={isConfirmOpen}
        title="Approve Scope Report"
        message="Are you sure you want to approve this scope report? The Strategy Agent will begin drafting the architectural implementation immediately."
        onConfirm={executeApproval}
        onCancel={() => setIsConfirmOpen(false)}
        confirmText="Approve & Generate Strategy"
      />
    </div>
  );
};

export default DiscoveryChat;
