import React, { useState } from 'react';
import { Navbar } from './components/Navbar';
import { EmailScanner } from './components/EmailScanner';
import { UrlScanner } from './components/UrlScanner';
import { NeuralReport } from './components/NeuralReport';

export function App() {
  const [activeTab, setActiveTab] = useState('report');

  return (
    <div style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column' }}>
      <Navbar />

      <main className="container" style={{ flex: 1, paddingBottom: '4rem' }}>
        <div style={{ maxWidth: activeTab === 'report' ? '1200px' : '850px', margin: '0 auto', transition: 'max-width 0.3s ease' }}>
          {/* Tab Selection */}
          <div style={{ display: 'flex', justifyContent: 'center', marginTop: '1.5rem', marginBottom: '2rem' }}>
            <div className="tab-group" style={{ display: 'flex', flexWrap: 'wrap', gap: '0.4rem' }}>
              <button
                id="tab-report-btn"
                className={`tab-btn ${activeTab === 'report' ? 'active' : ''}`}
                onClick={() => setActiveTab('report')}
              >
                🧠 Neural Architecture &amp; Audit
              </button>
              <button
                id="tab-email-btn"
                className={`tab-btn ${activeTab === 'email' ? 'active' : ''}`}
                onClick={() => setActiveTab('email')}
              >
                ✉️ Email Scanner
              </button>
              <button
                id="tab-url-btn"
                className={`tab-btn ${activeTab === 'url' ? 'active' : ''}`}
                onClick={() => setActiveTab('url')}
              >
                🔗 Link / URL Scanner
              </button>
            </div>
          </div>

          {/* Tab Content */}
          {activeTab === 'report' && <NeuralReport />}
          {activeTab === 'email' && <EmailScanner />}
          {activeTab === 'url' && <UrlScanner />}
        </div>
      </main>

      <footer style={{
        borderTop: '1px solid var(--border-color)',
        padding: '1.5rem 0',
        textAlign: 'center',
        color: 'var(--text-secondary)',
        fontSize: '0.8rem'
      }}>
        <div className="container">
          Phishing Email & Link Detection System &bull; Phase 0 Foundation &bull; Internal ML Inference Architecture
        </div>
      </footer>
    </div>
  );
}

export default App;
