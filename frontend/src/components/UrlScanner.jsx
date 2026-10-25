import React, { useState } from 'react';
import { scanUrl } from '../services/api';
import { ResultCard } from './ResultCard';

export const UrlScanner = () => {
  const [url, setUrl] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!url.trim()) return;

    setLoading(true);
    setError(null);
    try {
      const data = await scanUrl(url.trim());
      setResult(data);
    } catch (err) {
      setError(err.message || 'Failed to scan URL.');
    } finally {
      setLoading(false);
    }
  };

  const handleClear = () => {
    setUrl('');
    setResult(null);
    setError(null);
  };

  return (
    <div>
      <div className="glass-panel" style={{ padding: '2rem' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '0.5rem' }}>
          <h2 style={{ fontSize: '1.25rem', fontWeight: '600' }}>
            Analyze Suspicious Link / URL
          </h2>
          {(url || result) && (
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
              Clear
            </button>
          )}
        </div>
        <p style={{ color: 'var(--text-secondary)', fontSize: '0.875rem', marginBottom: '1.5rem' }}>
          Lexical & statistical structural evaluation. The server strictly does <strong>NOT visit or fetch</strong> the URL, protecting against SSRF and drive-by malware.
        </p>

        <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
          <div>
            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '0.25rem' }}>
              <label className="input-label" htmlFor="url-input">Target URL</label>
              <span style={{ fontSize: '0.75rem', color: 'var(--text-secondary)' }}>
                {url.length} / 4,096 chars
              </span>
            </div>
            <input
              id="url-input"
              type="text"
              maxLength={4096}
              className="text-input"
              required
              placeholder="e.g. http://192.168.1.1/secure-update/login or https://bit.ly/3xSample"
              value={url}
              onChange={(e) => setUrl(e.target.value)}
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

          <div>
            <button id="scan-url-btn" type="submit" className="btn-primary" disabled={loading || !url.trim()}>
              {loading ? 'Evaluating Lexical Features...' : 'Inspect Link with AI'}
            </button>
          </div>
        </form>
      </div>

      <ResultCard result={result} />
    </div>
  );
};
