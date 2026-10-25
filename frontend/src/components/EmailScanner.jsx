import React, { useState } from 'react';
import { scanEmail } from '../services/api';
import { ResultCard } from './ResultCard';

export const EmailScanner = () => {
  const [sender, setSender] = useState('');
  const [subject, setSubject] = useState('');
  const [body, setBody] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!body.trim()) return;

    setLoading(true);
    setError(null);
    try {
      const data = await scanEmail({ sender: sender.trim(), subject: subject.trim(), body });
      setResult(data);
    } catch (err) {
      setError(err.message || 'Failed to scan email.');
    } finally {
      setLoading(false);
    }
  };

  const handleClear = () => {
    setSender('');
    setSubject('');
    setBody('');
    setResult(null);
    setError(null);
  };

  return (
    <div>
      <div className="glass-panel" style={{ padding: '2rem' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '0.5rem' }}>
          <h2 style={{ fontSize: '1.25rem', fontWeight: '600' }}>
            Analyze Suspicious Email
          </h2>
          {(body || subject || sender || result) && (
            <button
              type="button"
              onClick={handleClear}
              style={{
                background: 'transparent',
                border: '1px solid rgba(255, 255, 255, 0.2)',
                color: 'var(--text-secondary)',
                borderRadius: '0.375rem',
                padding: '0.25rem 0.6rem',
                fontSize: '0.75rem',
                cursor: 'pointer'
              }}
            >
              Clear Form
            </button>
          )}
        </div>
        <p style={{ color: 'var(--text-secondary)', fontSize: '0.875rem', marginBottom: '1.5rem' }}>
          Inspect email headers, content body, and embedded hyperlinks without executing malicious remote scripts.
        </p>

        <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 2fr', gap: '1rem' }}>
            <div>
              <label className="input-label" htmlFor="email-sender">Sender Address (Optional)</label>
              <input
                id="email-sender"
                type="text"
                maxLength={320}
                className="text-input"
                placeholder="e.g. alert@suspicious-bank.com"
                value={sender}
                onChange={(e) => setSender(e.target.value)}
              />
            </div>
            <div>
              <label className="input-label" htmlFor="email-subject">Subject Line</label>
              <input
                id="email-subject"
                type="text"
                maxLength={5000}
                className="text-input"
                placeholder="e.g. Urgent: Update your billing credentials immediately"
                value={subject}
                onChange={(e) => setSubject(e.target.value)}
              />
            </div>
          </div>

          <div>
            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.25rem' }}>
              <label className="input-label" htmlFor="email-body">Email Body (Plain Text or Raw HTML)</label>
              <span style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>
                {body.length} / 100,000 chars
              </span>
            </div>
            <textarea
              id="email-body"
              className="text-area"
              rows={8}
              required
              maxLength={100000}
              placeholder="Paste email content here. HTML will be safely sanitized to plain text..."
              value={body}
              onChange={(e) => setBody(e.target.value)}
            />
          </div>

          {error && (
            <div style={{
              background: 'rgba(239, 68, 68, 0.1)',
              border: '1px solid rgba(239, 68, 68, 0.3)',
              color: '#ef4444',
              padding: '0.75rem 1rem',
              borderRadius: '0.5rem',
              fontSize: '0.875rem'
            }}>
              {error}
            </div>
          )}

          <div style={{ display: 'flex', gap: '1rem', alignItems: 'center' }}>
            <button id="scan-email-btn" type="submit" className="btn-primary" disabled={loading || !body.trim()}>
              {loading ? 'Analyzing Email...' : 'Inspect Email with AI'}
            </button>
          </div>
        </form>
      </div>

      <ResultCard result={result} />
    </div>
  );
};
