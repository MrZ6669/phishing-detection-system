import React from 'react';

export const Navbar = () => {
  return (
    <header style={{
      borderBottom: '1px solid var(--border-color)',
      padding: '1.25rem 0',
      marginBottom: '2.5rem',
      backgroundColor: 'rgba(10, 13, 20, 0.8)',
      backdropFilter: 'blur(10px)',
      position: 'sticky',
      top: 0,
      zIndex: 50
    }}>
      <div className="container" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
          <div style={{
            width: '36px',
            height: '36px',
            borderRadius: '8px',
            background: 'linear-gradient(135deg, #3b82f6, #8b5cf6)',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            fontWeight: 'bold',
            fontSize: '1.1rem'
          }}>
            🛡️
          </div>
          <div>
            <h1 style={{ fontSize: '1.2rem', fontWeight: '700', letterSpacing: '-0.02em' }}>
              PhishGuard Sentinel
            </h1>
            <p style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>
              Dual Email & Lexical Link Detection Pipeline
            </p>
          </div>
        </div>
        <div style={{
          fontSize: '0.75rem',
          padding: '0.35rem 0.75rem',
          borderRadius: '999px',
          background: 'rgba(59, 130, 246, 0.15)',
          color: '#60a5fa',
          border: '1px solid rgba(59, 130, 246, 0.3)'
        }}>
          Phase 2 Production ML
        </div>

      </div>
    </header>
  );
};
