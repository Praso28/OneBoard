import { useState, useRef, useEffect, useCallback } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { LayoutDashboard, Target, FileText, CheckCircle2, Send, Loader2, Play, Plus, Activity, Flag, Download } from 'lucide-react'
import { API_BASE_URL, createProject, submitDiscovery, createConstitution, approveConstitution, getDashboardData, createTask, generatePlan, getArtifact, reviewArtifact, approveMilestone } from './services/api'

const ProjectIntake = ({ onProjectCreated, onRatifySuccess }) => {
  const [goal, setGoal] = useState('')
  const [project, setProject] = useState(null)
  const [messages, setMessages] = useState([])
  const [loading, setLoading] = useState(false)
  const [currentInput, setCurrentInput] = useState('')
  const [report, setReport] = useState(null)
  const chatEndRef = useRef(null)

  const scrollToBottom = () => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages, report])

  const handleInitialSubmit = async () => {
    if (!goal.trim()) return
    setLoading(true)
    try {
      const p = await createProject("New Discovery Project", goal)
      setProject(p)
      onProjectCreated(p.id)
      
      setMessages([{ role: 'board', content: goal }])
      
      const res = await submitDiscovery(p.id, goal)
      handleDiscoveryResponse(res)
    } catch (e) {
      console.error(e)
    }
    setLoading(false)
  }

  const handleDiscoveryResponse = (res) => {
    if (res.action === 'ask_questions') {
      setMessages(prev => [
        ...prev,
        { role: 'system', content: res.message, questions: res.questions }
      ])
    } else if (res.action === 'generate_report') {
      setMessages(prev => [
        ...prev,
        { role: 'system', content: res.message }
      ])
      setReport(res.report)
    }
  }

  const handleChatSubmit = async (e) => {
    e.preventDefault()
    if (!currentInput.trim()) return
    const userMsg = currentInput
    setCurrentInput('')
    
    setMessages(prev => [...prev, { role: 'board', content: userMsg }])
    setLoading(true)
    try {
      const res = await submitDiscovery(project.id, userMsg)
      handleDiscoveryResponse(res)
    } catch (e) {
      console.error(e)
    }
    setLoading(false)
  }

  const handleRatify = async () => {
    if (!report || !project) return
    setLoading(true)
    try {
      const ensureArray = (val) => {
        if (!val) return [];
        if (Array.isArray(val)) return val.map(String);
        return [String(val)];
      };
      
      const ensureString = (val, defaultVal) => {
        if (!val) return defaultVal;
        if (Array.isArray(val)) return val.join("\n");
        if (typeof val === 'object') return JSON.stringify(val);
        return String(val);
      };

      const constitution = await createConstitution({
        project_id: project.id,
        objective: ensureString(report.objective, "Final Objective"),
        scope: ensureString(report.scope, "Determined Scope"),
        out_of_scope: ensureString(report.out_of_scope, "N/A"),
        assumptions: ensureArray(report.assumptions),
        constraints: ensureArray(report.constraints),
        risks: ensureArray(report.risks),
        success_metrics: ["Ratified by Board"],
        milestones_plan: [],
        staffing_plan: []
      })
      await approveConstitution(constitution.id)
      
      if (onRatifySuccess) onRatifySuccess()
    } catch (e) {
      console.error(e)
      alert("Error during ratification: " + e.message + "\nMake sure your backend server is restarted so it picks up the latest endpoints!")
    }
    setLoading(false)
  }

  if (!project) {
    return (
      <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="p-8 bg-surface rounded-2xl border border-white/10 shadow-xl backdrop-blur-md">
        <h2 className="text-3xl font-bold mb-4 text-transparent bg-clip-text bg-gradient-to-r from-primary to-accent">Phase 1: Goal Intake</h2>
        <p className="text-gray-400 mb-6">Define the raw intent for the autonomous project runtime. The Discovery Agent will interrogate your goal.</p>
        <textarea 
          value={goal}
          onChange={(e) => setGoal(e.target.value)}
          className="w-full h-32 bg-background border border-white/10 rounded-xl p-4 text-white focus:outline-none focus:ring-2 focus:ring-primary/50 transition-all resize-none" 
          placeholder="E.g., Build a RAG system for a publishing company..."
        />
        <div className="mt-6 flex justify-end">
          <button 
            onClick={handleInitialSubmit}
            disabled={loading || !goal.trim()}
            className="px-6 py-2 bg-gradient-to-r from-primary to-secondary rounded-lg font-semibold hover:opacity-90 transition-opacity shadow-lg shadow-primary/20 disabled:opacity-50 flex items-center gap-2"
          >
            {loading ? <Loader2 className="animate-spin w-5 h-5"/> : 'Submit to Discovery Layer'}
          </button>
        </div>
      </motion.div>
    )
  }

  return (
    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="flex flex-col h-[80vh] bg-surface rounded-2xl border border-white/10 shadow-xl backdrop-blur-md overflow-hidden">
      <div className="p-4 border-b border-white/10 bg-surface/50 backdrop-blur-md z-10 flex justify-between items-center">
        <div>
          <h2 className="text-xl font-bold text-transparent bg-clip-text bg-gradient-to-r from-primary to-accent">Phase 2: Discovery ("Grill-me" Session)</h2>
          <p className="text-xs text-gray-400">Project ID: {project.id}</p>
        </div>
      </div>
      
      <div className="flex-1 overflow-y-auto p-6 space-y-6">
        {messages.map((msg, idx) => (
          <motion.div 
            key={idx} 
            initial={{ opacity: 0, x: msg.role === 'board' ? 20 : -20 }}
            animate={{ opacity: 1, x: 0 }}
            className={`flex ${msg.role === 'board' ? 'justify-end' : 'justify-start'}`}
          >
            <div className={`max-w-[80%] rounded-2xl p-4 ${msg.role === 'board' ? 'bg-primary/20 text-white border border-primary/30 rounded-tr-none' : 'bg-white/5 border border-white/10 rounded-tl-none'}`}>
              <div className="text-xs text-gray-400 mb-1 capitalize">{msg.role === 'board' ? 'You' : 'Discovery Agent'}</div>
              <p className="whitespace-pre-wrap leading-relaxed text-sm">{msg.content}</p>
              
              {msg.questions && msg.questions.length > 0 && (
                <ul className="mt-4 space-y-2">
                  {msg.questions.map((q, qIdx) => (
                    <li key={qIdx} className="bg-background/50 p-3 rounded-lg border border-white/5 text-sm flex gap-2">
                      <span className="text-primary font-bold">Q:</span> {q}
                    </li>
                  ))}
                </ul>
              )}
            </div>
          </motion.div>
        ))}

        {report && (
          <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="bg-background/80 border border-success/30 rounded-2xl p-6 shadow-xl">
            <h3 className="text-xl font-bold text-success mb-4 flex items-center gap-2"><CheckCircle2/> Final Scope Report</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6 text-sm">
              <div>
                <h4 className="text-gray-400 font-semibold mb-1">Objective</h4>
                <p className="bg-white/5 p-3 rounded-lg">{report.objective}</p>
              </div>
              <div>
                <h4 className="text-gray-400 font-semibold mb-1">Scope</h4>
                <p className="bg-white/5 p-3 rounded-lg">{report.scope}</p>
              </div>
              <div>
                <h4 className="text-gray-400 font-semibold mb-1">Out of Scope</h4>
                <p className="bg-white/5 p-3 rounded-lg">{report.out_of_scope}</p>
              </div>
              <div>
                <h4 className="text-gray-400 font-semibold mb-1">Constraints</h4>
                <ul className="bg-white/5 p-3 rounded-lg space-y-1">
                  {report.constraints?.map((c, i) => <li key={i}>• {c}</li>)}
                </ul>
              </div>
            </div>
            <div className="mt-6 flex justify-end">
              <button onClick={handleRatify} className="px-8 py-3 bg-gradient-to-r from-success to-emerald-500 rounded-xl font-bold text-white shadow-lg hover:shadow-success/20 transition-all flex items-center gap-2">
                Ratify Constitution
              </button>
            </div>
          </motion.div>
        )}
        
        {loading && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="flex justify-start">
            <div className="bg-white/5 border border-white/10 rounded-2xl p-4 rounded-tl-none flex items-center gap-3">
              <Loader2 className="animate-spin text-primary w-5 h-5"/>
              <span className="text-sm text-gray-400">Analyzing intent and checking constraints...</span>
            </div>
          </motion.div>
        )}
        <div ref={chatEndRef} />
      </div>

      {!report && (
        <div className="p-4 bg-background border-t border-white/10">
          <form onSubmit={handleChatSubmit} className="flex gap-3">
            <input 
              type="text" 
              value={currentInput}
              onChange={(e) => setCurrentInput(e.target.value)}
              disabled={loading}
              placeholder="Answer the agent's questions..." 
              className="flex-1 bg-white/5 border border-white/10 rounded-xl px-4 py-3 text-white focus:outline-none focus:ring-2 focus:ring-primary/50 transition-all disabled:opacity-50"
            />
            <button 
              type="submit" 
              disabled={loading || !currentInput.trim()}
              className="bg-primary hover:bg-primary/90 text-background p-3 rounded-xl transition-colors disabled:opacity-50"
            >
              <Send className="w-5 h-5"/>
            </button>
          </form>
        </div>
      )}
    </motion.div>
  )
}

const ArtifactModal = ({ artifact, onClose, onReview }) => {
  const [comments, setComments] = useState('')
  const [loading, setLoading] = useState(false)
  
  if (!artifact) return null;
  
  const handleAction = async (status) => {
    setLoading(true)
    await onReview(artifact.id, status, comments)
    setLoading(false)
  }

  return (
    <div className="fixed inset-0 bg-black/80 backdrop-blur-sm z-50 flex items-center justify-center p-6">
      <motion.div initial={{ opacity: 0, scale: 0.95 }} animate={{ opacity: 1, scale: 1 }} className="bg-surface border border-white/10 rounded-2xl shadow-2xl w-full max-w-4xl max-h-[90vh] flex flex-col overflow-hidden">
        <div className="p-4 border-b border-white/10 flex justify-between items-center bg-white/5">
          <h3 className="font-bold text-lg flex items-center gap-2"><FileText className="text-primary"/> Artifact #{artifact.id} ({artifact.type})</h3>
          <button onClick={onClose} className="text-gray-500 hover:text-white">✕</button>
        </div>
        
        <div className="flex-1 overflow-y-auto p-6 bg-[#0d1117]">
          <div className="mb-4">
            <span className="text-xs font-mono text-gray-500 uppercase tracking-wider block mb-1">Target Path</span>
            <span className="text-sm font-mono text-accent bg-accent/10 px-2 py-1 rounded">{artifact.path_or_uri}</span>
          </div>
          <pre className="text-sm text-gray-300 font-mono whitespace-pre-wrap">{artifact.content}</pre>
        </div>
        
        <div className="p-4 border-t border-white/10 bg-background space-y-4">
          <div>
            <label className="text-xs text-gray-500 uppercase font-bold tracking-wider mb-2 block">Review Comments (for rejection)</label>
            <input type="text" value={comments} onChange={e => setComments(e.target.value)} placeholder="E.g., The logic here is wrong, please use the standard library..." className="w-full bg-white/5 border border-white/10 rounded-lg px-4 py-2 text-sm focus:outline-none focus:ring-1 focus:ring-primary"/>
          </div>
          <div className="flex gap-3 justify-end">
            <button disabled={loading} onClick={() => handleAction('rejected')} className="px-4 py-2 bg-red-500/20 text-red-400 hover:bg-red-500/30 rounded-lg font-bold transition-colors disabled:opacity-50">Reject & Fix</button>
            <button disabled={loading} onClick={() => handleAction('approved')} className="px-4 py-2 bg-success/20 text-success hover:bg-success/30 rounded-lg font-bold transition-colors disabled:opacity-50">Approve</button>
          </div>
        </div>
      </motion.div>
    </div>
  )
}

const DashboardView = ({ projectId }) => {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [planLoading, setPlanLoading] = useState(false)
  const [newTaskInput, setNewTaskInput] = useState('')
  const [viewArtifactId, setViewArtifactId] = useState(null)
  const [viewArtifactData, setViewArtifactData] = useState(null)

  const fetchData = useCallback(async () => {
    if (!projectId) {
      setLoading(false)
      return
    }
    try {
      const res = await getDashboardData(projectId)
      setData(res)
    } catch (e) {
      console.error(e)
    }
    setLoading(false)
  }, [projectId])

  useEffect(() => {
    const first = setTimeout(fetchData, 0)
    const interval = setInterval(fetchData, 3000)
    return () => {
      clearTimeout(first)
      clearInterval(interval)
    }
  }, [fetchData])

  const handleCreateTask = async (e) => {
    e.preventDefault()
    if (!newTaskInput.trim() || !data?.project?.current_milestone_id) return
    try {
      await createTask({
        milestone_id: data.project.current_milestone_id,
        assigned_agent: "worker_01",
        instruction: newTaskInput
      })
      setNewTaskInput('')
      fetchData()
    } catch(e) {
      console.error(e)
    }
  }

  const handleOpenArtifact = async (artifactId) => {
    try {
      const res = await getArtifact(artifactId)
      setViewArtifactData(res)
      setViewArtifactId(artifactId)
    } catch {
      alert("Failed to load artifact")
    }
  }
  
  const handleReviewArtifact = async (artifactId, status, comments) => {
    try {
      await reviewArtifact(artifactId, status, comments)
      setViewArtifactId(null)
      setViewArtifactData(null)
      fetchData()
    } catch {
      alert("Failed to submit review")
    }
  }

  const handleApproveMilestone = async (milestoneId) => {
    try {
      await approveMilestone(milestoneId)
      fetchData()
    } catch (e) {
      console.error(e)
      alert("Failed to approve milestone: " + e.message)
    }
  }

  if (loading && !data) return <div className="p-10 flex items-center gap-2"><Loader2 className="animate-spin text-primary"/> Loading Dashboard...</div>
  if (!projectId) return <div className="p-10 text-gray-400">Complete Goal Intake first to see the dashboard.</div>
  if (!data?.constitution) return <div className="p-10 text-gray-400">Constitution not yet ratified. Please complete the Discovery phase.</div>

  if (data.milestones.length === 0) {
    return (
      <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="space-y-6 pb-20">
        <div className="bg-surface rounded-2xl border border-white/10 shadow-xl overflow-hidden p-6 relative">
          <div className="absolute top-0 right-0 p-4 opacity-10"><Activity size={120} /></div>
          <div className="flex justify-between items-start relative z-10">
            <div>
              <h2 className="text-2xl font-bold text-transparent bg-clip-text bg-gradient-to-r from-primary to-accent mb-3">Project Execution Engine</h2>
              <div className="flex items-center gap-4">
                <p className="text-gray-400">Status: <span className="text-warning uppercase tracking-wider font-bold text-sm bg-warning/10 px-2 py-1 rounded">Approved</span></p>
              </div>
            </div>
            <div className="text-right hidden md:block">
              <p className="text-xs text-gray-500 uppercase tracking-wider font-bold mb-1">Execution Token</p>
              <div className="font-mono text-sm bg-black/30 px-3 py-1 rounded text-primary border border-primary/20">VALID - RATIFIED</div>
            </div>
          </div>
        </div>

        <div className="bg-surface rounded-2xl border border-white/10 p-8 shadow-xl text-center max-w-xl mx-auto mt-12">
          <Flag className="text-primary w-12 h-12 mx-auto mb-4 animate-bounce" />
          <h3 className="text-xl font-bold mb-2">No Milestones Generated</h3>
          <p className="text-gray-400 text-sm mb-6">Your constitution has been ratified. The system needs to generate the initial execution plan (milestones and coding tasks) to begin.</p>
          <button 
            onClick={async () => {
              setPlanLoading(true)
              try {
                await generatePlan(projectId)
                await fetchData()
              } catch(e) {
                alert("Failed to generate plan: " + e.message)
              }
              setPlanLoading(false)
            }}
            disabled={planLoading}
            className="px-6 py-3 bg-gradient-to-r from-primary to-accent rounded-xl font-bold hover:opacity-90 transition-opacity shadow-lg shadow-primary/20 disabled:opacity-50 inline-flex items-center gap-2"
          >
            {planLoading ? <Loader2 className="animate-spin w-5 h-5"/> : <Play className="w-5 h-5"/>}
            Generate Initial Execution Plan
          </button>
        </div>
      </motion.div>
    )
  }

  return (
    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="space-y-6 pb-20">
      
      {/* Overview Card */}
      <div className="bg-surface rounded-2xl border border-white/10 shadow-xl overflow-hidden p-6 relative">
        <div className="absolute top-0 right-0 p-4 opacity-10"><Activity size={120} /></div>
        <div className="flex justify-between items-start relative z-10">
          <div>
            <h2 className="text-2xl font-bold text-transparent bg-clip-text bg-gradient-to-r from-primary to-accent mb-3">Project Execution Engine</h2>
            <div className="flex items-center gap-4">
              <p className="text-gray-400">Status: <span className="text-success uppercase tracking-wider font-bold text-sm bg-success/10 px-2 py-1 rounded">{data.project.status}</span></p>
              <a 
                href={`${API_BASE_URL}/projects/${projectId}/export`} 
                download 
                className="px-3 py-1 bg-white/5 hover:bg-white/10 rounded border border-white/10 text-xs font-bold text-gray-300 hover:text-white transition-colors flex items-center gap-2"
              >
                <Download className="w-3 h-3"/> Export Project Source
              </a>
            </div>
          </div>
          <div className="text-right hidden md:block">
            <p className="text-xs text-gray-500 uppercase tracking-wider font-bold mb-1">Execution Token</p>
            <div className="font-mono text-sm bg-black/30 px-3 py-1 rounded text-primary border border-primary/20">VALID - RATIFIED</div>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        
        {/* Left Col: Milestones */}
        <div className="lg:col-span-1 space-y-6">
          <div className="bg-surface rounded-2xl border border-white/10 shadow-xl p-6">
            <h3 className="text-lg font-bold mb-4 flex items-center gap-2"><Flag className="text-primary w-5 h-5"/> Milestones</h3>
            <div className="space-y-4 relative before:absolute before:inset-0 before:ml-5 before:-translate-x-px md:before:mx-auto md:before:translate-x-0 before:h-full before:w-0.5 before:bg-gradient-to-b before:from-transparent before:via-white/10 before:to-transparent">
              {data.milestones.map((m, idx) => (
                <div key={m.id} className={`relative flex items-center justify-between md:justify-normal md:odd:flex-row-reverse group is-active`}>
                  <div className={`flex items-center justify-center w-10 h-10 rounded-full border-4 shrink-0 md:order-1 md:group-odd:-translate-x-1/2 md:group-even:translate-x-1/2 shadow bg-surface z-10 ${m.status === 'active' ? 'border-primary text-primary shadow-primary/50' : m.status === 'completed' ? 'border-success text-success' : m.status === 'draft' ? 'border-accent text-accent shadow-accent/50 animate-pulse' : 'border-white/10 text-gray-500'}`}>
                    {idx + 1}
                  </div>
                  <div className={`w-[calc(100%-4rem)] md:w-[calc(50%-2.5rem)] p-4 rounded-xl border ${m.status === 'active' ? 'border-primary/50 bg-primary/10' : m.status === 'draft' ? 'border-accent/50 bg-accent/10' : 'border-white/5 bg-white/5'}`}>
                    <div className="flex items-center justify-between mb-1">
                      <h4 className={`font-bold text-sm ${m.status === 'active' ? 'text-primary' : m.status === 'draft' ? 'text-accent' : 'text-gray-300'}`}>{m.title}</h4>
                      <span className={`text-[10px] uppercase font-bold px-2 py-0.5 rounded ${m.status === 'active' ? 'bg-primary/20 text-primary' : m.status === 'draft' ? 'bg-accent/20 text-accent' : 'bg-black/30 text-gray-500'}`}>{m.status}</span>
                    </div>
                    <p className="text-xs text-gray-400 mb-3">{m.description}</p>
                    {m.status === 'draft' && (
                      <button onClick={() => handleApproveMilestone(m.id)} className="w-full px-3 py-1.5 bg-accent hover:bg-accent/90 text-background font-bold text-xs rounded transition-colors flex items-center justify-center gap-2">
                        <Play className="w-3 h-3"/> Approve & Start
                      </button>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Right Col: Tasks & Constitution */}
        <div className="lg:col-span-2 space-y-6">
          <div className="bg-surface rounded-2xl border border-white/10 shadow-xl p-6">
            <h3 className="text-lg font-bold mb-4 flex items-center gap-2"><Activity className="text-accent w-5 h-5"/> Active Tasks</h3>
            
            <form onSubmit={handleCreateTask} className="mb-6 flex gap-3">
              <input 
                type="text" 
                value={newTaskInput}
                onChange={(e) => setNewTaskInput(e.target.value)}
                placeholder="Delegate a task to the worker agent..." 
                className="flex-1 bg-background border border-white/10 rounded-xl px-4 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-accent/50 transition-all"
              />
              <button 
                type="submit" 
                disabled={!newTaskInput.trim()}
                className="bg-accent hover:bg-accent/90 text-background px-4 py-2 rounded-xl transition-colors disabled:opacity-50 font-bold flex items-center gap-2 text-sm"
              >
                <Plus className="w-4 h-4"/> Delegate
              </button>
            </form>

            <div className="space-y-3">
              {data.active_tasks.length === 0 ? (
                <div className="text-center py-8 text-sm text-gray-500 border border-dashed border-white/10 rounded-xl">No active tasks in this milestone.</div>
              ) : (
                data.active_tasks.map(t => (
                  <div key={t.id} className="flex flex-col gap-2 p-4 bg-white/5 border border-white/10 rounded-xl">
                    <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-4">
                      <span className="text-sm font-semibold text-gray-200 flex-1 leading-relaxed">{t.instruction}</span>
                      <span className={`text-xs px-2 py-1 rounded font-bold uppercase tracking-wider flex items-center gap-1 shrink-0 ${t.status === 'completed' ? 'bg-success/20 text-success' : t.status === 'running' ? 'bg-accent/20 text-accent animate-pulse' : 'bg-gray-500/20 text-gray-400'}`}>
                        {t.status === 'running' && <Loader2 className="w-3 h-3 animate-spin" />}
                        {t.status}
                      </span>
                    </div>
                    <div className="flex justify-between items-center text-xs text-gray-500 mt-2">
                      <span>Assigned to: <span className="font-mono text-primary">{t.assigned_agent}</span></span>
                      {t.output_artifact_id && (
                        <button onClick={() => handleOpenArtifact(t.output_artifact_id)} className="text-success hover:text-white hover:bg-success/20 px-2 py-1 rounded transition-colors flex items-center gap-1">
                          <FileText className="w-3 h-3"/> View Artifact #{t.output_artifact_id}
                        </button>
                      )}
                    </div>
                  </div>
                ))
              )}
            </div>
          </div>
          
          <div className="bg-surface rounded-2xl border border-white/10 shadow-xl p-6">
            <h3 className="text-lg font-bold mb-4 flex items-center gap-2"><FileText className="text-primary w-5 h-5"/> Constitution Summary</h3>
            <div className="bg-background rounded-xl p-4 border border-white/5 text-sm space-y-4">
              <div>
                <span className="text-gray-500 uppercase tracking-wider text-xs font-bold block mb-1">Objective</span>
                <p className="text-gray-300">{data.constitution.objective}</p>
              </div>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <span className="text-gray-500 uppercase tracking-wider text-xs font-bold block mb-1">Scope</span>
                  <p className="text-gray-400">{data.constitution.scope}</p>
                </div>
                <div>
                  <span className="text-gray-500 uppercase tracking-wider text-xs font-bold block mb-1">Constraints</span>
                  <ul className="text-gray-400 list-disc list-inside">
                    {data.constitution.constraints.map((c, i) => <li key={i}>{c}</li>)}
                  </ul>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <AnimatePresence>
        {viewArtifactId && <ArtifactModal artifact={viewArtifactData} onClose={() => setViewArtifactId(null)} onReview={handleReviewArtifact} />}
      </AnimatePresence>
    </motion.div>
  )
}

function App() {
  const [activeTab, setActiveTab] = useState(() => localStorage.getItem('activeTab') || 'intake')
  const [projectId, setProjectId] = useState(() => {
    const saved = localStorage.getItem('projectId')
    return saved ? parseInt(saved) : null
  })

  useEffect(() => {
    localStorage.setItem('activeTab', activeTab)
  }, [activeTab])

  useEffect(() => {
    if (projectId) {
      localStorage.setItem('projectId', projectId)
    } else {
      localStorage.removeItem('projectId')
    }
  }, [projectId])

  return (
    <div className="min-h-screen bg-background flex text-white font-sans selection:bg-primary/30">
      <div className="w-64 border-r border-white/10 p-6 flex flex-col gap-8 bg-surface/50 backdrop-blur-xl z-20">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-primary to-accent flex items-center justify-center font-bold text-lg shadow-lg shadow-primary/30">O</div>
          <h1 className="text-xl font-bold tracking-tight">OneBoard</h1>
        </div>
        <nav className="flex flex-col gap-2">
          <button onClick={() => setActiveTab('intake')} className={`flex items-center gap-3 px-4 py-3 rounded-xl transition-all ${activeTab === 'intake' ? 'bg-primary/20 text-primary font-medium' : 'text-gray-400 hover:text-white hover:bg-white/5'}`}>
            <Target className="w-5 h-5" /> Goal Intake
          </button>
          <button onClick={() => setActiveTab('dashboard')} className={`flex items-center gap-3 px-4 py-3 rounded-xl transition-all ${activeTab === 'dashboard' ? 'bg-primary/20 text-primary font-medium' : 'text-gray-400 hover:text-white hover:bg-white/5'}`}>
            <LayoutDashboard className="w-5 h-5" /> Runtime Dashboard
          </button>
        </nav>
      </div>

      <div className="flex-1 p-10 overflow-y-auto h-screen relative z-10">
        <div className="max-w-6xl mx-auto pt-8">
          <AnimatePresence mode="wait">
            {activeTab === 'intake' ? <ProjectIntake key="intake" onProjectCreated={setProjectId} onRatifySuccess={() => setActiveTab('dashboard')} /> : <DashboardView key="dashboard" projectId={projectId} />}
          </AnimatePresence>
        </div>
      </div>
    </div>
  )
}

export default App
