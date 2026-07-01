import { useState, useEffect, useRef } from 'react';
import { getProjectEvents } from '../services/api';
import { API_BASE_URL } from '../services/api';

// Derive WebSocket URL from the HTTP API base URL
const WS_BASE_URL = API_BASE_URL.replace(/^http/, 'ws');

const AgentFeed = ({ projectId }) => {
  const [messages, setMessages] = useState([]);
  const [connected, setConnected] = useState(false);
  const ws = useRef(null);
  const feedEndRef = useRef(null);

  useEffect(() => {
    let reconnectTimeout;
    
    // Load history first
    getProjectEvents(projectId).then(data => {
      if (data && data.events) {
         setMessages(data.events);
      }
    }).catch(err => console.error("Failed to load event history", err));
    
    const connectWS = () => {
      ws.current = new WebSocket(`${WS_BASE_URL}/ws/project/${projectId}`);
      
      ws.current.onopen = () => {
        setConnected(true);
        setMessages(prev => [...prev, {
          id: 'sys-connect',
          agent_id: 'System',
          content: 'Connected to NATS event bus. Awaiting agent activity...',
          timestamp: new Date().toISOString()
        }]);
      };

      ws.current.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);
          setMessages(prev => [...prev, {
            id: data.id || Math.random().toString(),
            agent_id: data.agent_id || data.role || 'Unknown Agent',
            content: data.message || data.content || JSON.stringify(data),
            timestamp: data.timestamp || new Date().toISOString(),
            type: data.type || 'info'
          }]);
        } catch (err) {
          // Ignore unparseable messages silently
        }
      };

      ws.current.onclose = () => {
        setConnected(false);
        reconnectTimeout = setTimeout(connectWS, 3000);
      };
      
      ws.current.onerror = () => {
        setConnected(false);
      };
    };

    connectWS();

    return () => {
      clearTimeout(reconnectTimeout);
      if (ws.current) {
        ws.current.onclose = null; // Prevent reconnect loop on unmount
        ws.current.close();
      }
    };
  }, [projectId]);

  useEffect(() => {
    feedEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  return (
    <div className="glass-panel" style={{display: 'flex', flexDirection: 'column', height: '100%', maxHeight: '600px'}}>
      <div style={{borderBottom: '1px solid var(--glass-border)', paddingBottom: '1rem', marginBottom: '1rem', display: 'flex', justifyContent: 'space-between', alignItems: 'center'}}>
        <h3 style={{display: 'flex', alignItems: 'center', gap: '0.5rem'}}>
          <span className={`status-indicator ${connected ? 'status-live' : 'status-offline'}`}></span>
          {connected ? 'Live Agent Feed' : 'Agent Feed (Reconnecting...)'}
        </h3>
        <span style={{fontSize: '0.8rem', color: 'var(--text-secondary)'}}>{messages.length} Events</span>
      </div>
      
      <div className="agent-feed" style={{flex: 1}}>
        {messages.map((msg, idx) => (
          <div key={idx} className="feed-item" style={{
            borderLeftColor: msg.type === 'error' ? 'var(--accent-secondary)' : 'var(--accent-primary)'
          }}>
            <div className="feed-meta">
              <span style={{fontWeight: 600, color: 'var(--text-primary)'}}>{msg.agent_id}</span>
              <span>{new Date(msg.timestamp).toLocaleTimeString()}</span>
            </div>
            <div className="feed-content" style={{fontFamily: 'monospace', whiteSpace: 'pre-wrap'}}>
              {msg.content}
            </div>
          </div>
        ))}
        <div ref={feedEndRef} />
      </div>
    </div>
  );
};

export default AgentFeed;
