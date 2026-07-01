import React, { useState } from 'react';

const ConfirmationModal = ({ isOpen, title, message, isPrompt, onConfirm, onCancel, confirmText = "Confirm", cancelText = "Cancel" }) => {
  const [inputValue, setInputValue] = useState('');

  if (!isOpen) return null;

  const handleConfirm = () => {
    onConfirm(isPrompt ? inputValue : true);
    setInputValue('');
  };

  const handleCancel = () => {
    onCancel();
    setInputValue('');
  };

  return (
    <div style={{
      position: 'fixed',
      top: 0, left: 0, right: 0, bottom: 0,
      backgroundColor: 'rgba(0, 0, 0, 0.7)',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      zIndex: 1000,
      backdropFilter: 'blur(5px)'
    }}>
      <div className="glass-panel" style={{
        width: '400px',
        maxWidth: '90%',
        display: 'flex',
        flexDirection: 'column',
        gap: '1rem',
        boxShadow: '0 10px 30px rgba(0,0,0,0.5)'
      }}>
        <h3 style={{ margin: 0, color: 'var(--accent-primary)' }}>{title}</h3>
        <p style={{ margin: 0, color: 'var(--text-secondary)', fontSize: '0.95rem', whiteSpace: 'pre-wrap' }}>
          {message}
        </p>

        {isPrompt && (
          <textarea
            autoFocus
            value={inputValue}
            onChange={(e) => setInputValue(e.target.value)}
            placeholder="Enter details..."
            style={{
              width: '100%', padding: '0.75rem', borderRadius: 'var(--border-radius-sm)',
              background: 'rgba(20,20,30,0.8)', border: '1px solid var(--glass-border)',
              color: 'white', outline: 'none', resize: 'vertical', minHeight: '80px'
            }}
          />
        )}

        <div style={{ display: 'flex', justifyContent: 'flex-end', gap: '0.75rem', marginTop: '0.5rem' }}>
          <button className="btn btn-secondary" onClick={handleCancel}>
            {cancelText}
          </button>
          <button 
            className="btn btn-primary" 
            onClick={handleConfirm}
            disabled={isPrompt && !inputValue.trim()}
          >
            {confirmText}
          </button>
        </div>
      </div>
    </div>
  );
};

export default ConfirmationModal;
