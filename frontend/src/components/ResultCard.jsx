import React from 'react';

export const ResultCard = ({ result }) => {
  if (!result) return null;

  const isPhishing = result.label === 'phishing';
  const scorePercent = Math.round(result.score * 100);

  const getTheme = () => {
    if (result.level === 'high') {
      return {
        bg: 'linear-gradient(135deg, rgba(239, 68, 68, 0.15), rgba(185, 28, 28, 0.25))',
        border: 'rgba(239, 68, 68, 0.45)',
        text: '#f87171',
        tag: 'HIGH RISK THREAT',
        icon: '🚨',
        gaugeColor: '#ef4444'
      };
    }
    if (result.level === 'medium') {
      return {
        bg: 'linear-gradient(135deg, rgba(245, 158, 11, 0.15), rgba(180, 83, 9, 0.25))',
        border: 'rgba(245, 158, 11, 0.45)',
        text: '#fbbf24',
        tag: 'SUSPICIOUS / ELEVATED RISK',
        icon: '⚠️',
        gaugeColor: '#f59e0b'
      };
    }
    return {
      bg: 'linear-gradient(135deg, rgba(16, 185, 129, 0.15), rgba(5, 150, 105, 0.25))',
      border: 'rgba(16, 185, 129, 0.45)',
      text: '#34d399',
      tag: 'VERIFIED BENIGN / SAFE',
      icon: '🛡️',
      gaugeColor: '#10b981'
    };
  };

  const theme = getTheme();

  return (
    <div style={{ marginTop: '2rem' }}>
      {/* 1. Main Visual Verdict Banner */}
      <div style={{
        background: theme.bg,
        border: `1px solid ${theme.border}`,
        borderRadius: '16px',
        padding: '2rem',
        marginBottom: '1.5rem',
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        flexWrap: 'wrap',
        gap: '1.5rem',
        boxShadow: `0 8px 32px ${isPhishing ? 'rgba(239, 68, 68, 0.15)' : 'rgba(16, 185, 129, 0.15)'}`
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '1.25rem' }}>
          <div style={{
            width: '64px',
            height: '64px',
            borderRadius: '16px',
            background: 'rgba(0, 0, 0, 0.25)',
            border: `1px solid ${theme.border}`,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            fontSize: '2rem'
          }}>
            {theme.icon}
          </div>
          <div>
            <div style={{
              fontSize: '0.75rem',
              fontWeight: '700',
              textTransform: 'uppercase',
              letterSpacing: '0.08em',
              color: theme.text
            }}>
              {theme.tag}
            </div>
            <h2 style={{
              fontSize: '1.75rem',
              fontWeight: '800',
              color: '#ffffff',
              marginTop: '0.2rem'
            }}>
              {isPhishing ? 'MALICIOUS PHISHING DETECTED' : 'SAFE / LEGITIMATE'}
            </h2>
            {result.model_version && (
              <span style={{
                fontSize: '0.7rem',
                color: 'var(--text-secondary)',
                background: 'rgba(255, 255, 255, 0.08)',
                padding: '0.15rem 0.5rem',
                borderRadius: '0.25rem'
              }}>
                Model v{result.model_version}
              </span>
            )}
          </div>
        </div>

        {/* Threat Meter Gauge */}
        <div style={{
          display: 'flex',
          alignItems: 'center',
          gap: '1.25rem',
          background: 'rgba(0, 0, 0, 0.35)',
          padding: '1rem 1.4rem',
          borderRadius: '14px',
          border: '1px solid rgba(255, 255, 255, 0.08)'
        }}>
          <div style={{
            width: '68px',
            height: '68px',
            borderRadius: '50%',
            background: `conic-gradient(${theme.gaugeColor} ${scorePercent * 3.6}deg, rgba(255,255,255,0.06) 0deg)`,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center'
          }}>
            <div style={{
              width: '52px',
              height: '52px',
              background: '#0f172a',
              borderRadius: '50%',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              fontWeight: '800',
              fontSize: '0.85rem',
              color: '#ffffff'
            }}>
              {scorePercent}%
            </div>
          </div>
          <div style={{ textAlign: 'right' }}>
            <div style={{
              display: 'inline-block',
              background: theme.gaugeColor,
              color: '#ffffff',
              padding: '0.2rem 0.65rem',
              borderRadius: '6px',
              fontSize: '0.75rem',
              fontWeight: '700',
              textTransform: 'uppercase',
              letterSpacing: '0.05em'
            }}>
              {result.level.toUpperCase()} RISK
            </div>
            <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', marginTop: '0.25rem' }}>
              Phishing Probability
            </div>
          </div>
        </div>
      </div>

      {/* 2. Insights Grid */}
      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))',
        gap: '1.25rem',
        marginBottom: '1.5rem'
      }}>
        {/* Plain Language Explanation */}
        <div className="glass-panel" style={{ padding: '1.5rem' }}>
          <h3 style={{ fontSize: '0.95rem', fontWeight: '700', marginBottom: '0.75rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <span>💡</span>
            <span>Plain-Language Explanation</span>
          </h3>
          <p style={{ fontSize: '0.9rem', color: '#cbd5e1', lineHeight: '1.6' }}>
            {isPhishing ? (
              <>
                <strong style={{ color: '#f87171' }}>Warning:</strong> Our Machine Learning classifier detected patterns strongly associated with phishing campaigns. Cyber attackers use these indicators to create artificial panic, bypass security filters, or impersonate legitimate financial institutions.
              </>
            ) : (
              <>
                <strong style={{ color: '#34d399' }}>Clean:</strong> This payload exhibits benign lexical and structural characteristics. No anomalous URL manipulation, high-risk credential keywords, or psychological pressure heuristics were found.
              </>
            )}
          </p>
        </div>

        {/* Security Recommendations */}
        <div className="glass-panel" style={{ padding: '1.5rem' }}>
          <h3 style={{ fontSize: '0.95rem', fontWeight: '700', marginBottom: '0.75rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <span>🛡️</span>
            <span>Recommended Security Actions</span>
          </h3>
          <ul style={{ listStyleType: 'none', display: 'flex', flexDirection: 'column', gap: '0.5rem', fontSize: '0.85rem' }}>
            {isPhishing ? (
              <>
                <li style={{ color: '#ef4444' }}>❌ <strong>Do NOT click</strong> any links or download attachments.</li>
                <li style={{ color: '#ef4444' }}>❌ Never provide passwords, OTPs, or credit card details.</li>
                <li style={{ color: '#f59e0b' }}>⚠️ Report this communication to your security / IT team.</li>
                <li style={{ color: '#93c5fd' }}>ℹ️ Verify legitimate account status by calling the official phone number.</li>
              </>
            ) : (
              <>
                <li style={{ color: '#10b981' }}>✅ Safe to open and review.</li>
                <li style={{ color: '#10b981' }}>✅ No deceptive redirect or harvesting behavior detected.</li>
                <li style={{ color: '#93c5fd' }}>ℹ️ Continue practicing standard cyber hygiene.</li>
              </>
            )}
          </ul>
        </div>
      </div>

      {/* 3. Technical Heuristics & Signals */}
      <div className="glass-panel" style={{ padding: '1.5rem', marginBottom: '1.5rem' }}>
        <h3 style={{ fontSize: '0.95rem', fontWeight: '700', marginBottom: '0.75rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
          <span>🔍</span>
          <span>Technical Machine Learning Signals</span>
        </h3>
        <ul style={{ listStyleType: 'none', display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
          {result.reasons && result.reasons.map((reason, idx) => (
            <li key={idx} style={{
              background: 'rgba(255, 255, 255, 0.03)',
              padding: '0.65rem 0.9rem',
              borderRadius: '8px',
              fontSize: '0.85rem',
              borderLeft: `3px solid ${theme.gaugeColor}`,
              display: 'flex',
              alignItems: 'center',
              gap: '0.6rem'
            }}>
              <span>{isPhishing ? '⚠️' : '✓'}</span>
              <span>{reason}</span>
            </li>
          ))}
        </ul>
      </div>

      {/* 4. Extracted Links (Inert Plain Text) */}
      {result.extracted_urls && result.extracted_urls.length > 0 && (
        <div className="glass-panel" style={{ padding: '1.5rem', marginBottom: '1.5rem' }}>
          <h3 style={{ fontSize: '0.95rem', fontWeight: '700', marginBottom: '0.5rem', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <span>🔗</span>
            <span>Extracted Hyperlinks ({result.extracted_urls.length})</span>
          </h3>
          <p style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', marginBottom: '0.75rem' }}>
            Rendered as inert plain-text to prevent accidental browser navigation (Zero-Fetch enforced).
          </p>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.4rem' }}>
            {result.extracted_urls.map((u, i) => (
              <div key={i} style={{
                fontFamily: 'var(--font-mono)',
                fontSize: '0.8rem',
                color: '#93c5fd',
                background: 'rgba(0, 0, 0, 0.35)',
                padding: '0.45rem 0.75rem',
                borderRadius: '6px',
                wordBreak: 'break-all',
                userSelect: 'all'
              }}>
                {u}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* 5. Footer Disclaimer */}
      <div style={{
        fontSize: '0.75rem',
        color: 'var(--text-secondary)',
        textAlign: 'center',
        paddingTop: '0.5rem'
      }}>
        🔒 <strong>Zero-Fetch Policy</strong>: All statistical inferences were computed entirely in-memory without making outbound network connections. Automated risk assessments do not guarantee safety.
      </div>
    </div>
  );
};
