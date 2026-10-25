import React, { useState, useEffect, useRef } from 'react';

export function NeuralReport() {
  const canvasRef = useRef(null);

  const systems = [
    {
      id: 'link', label: 'link/', sub: 'URL Detection Service', x: 0.22, y: 0.35, color: '#00f5d4', glow: 'rgba(0, 245, 212, 0.45)',
      what: 'Autonomous Zero-Fetch URL inspection engine. Extracts 25 purely lexical Category A features in-memory. Houses the full-scale Random Forest estimator trained on 235,795 PhiUSIIL URLs.',
      files: 'extractor.py, classifier.py, verifier.py, loader.py, link_model.joblib, link_metadata.json, link_feature_config.json'
    },
    {
      id: 'mail', label: 'mail/', sub: 'Email NLP Pipeline', x: 0.22, y: 0.68, color: '#a855f7', glow: 'rgba(168, 85, 247, 0.45)',
      what: 'End-to-end natural language processing pipeline. Cleans HTML, unescapes entities, computes 5,000 sublinear TF-IDF word n-grams, and scores threat via calibrated Logistic Regression.',
      files: 'cleaner.py, extractor.py, classifier.py, mail_model.joblib, mail_vectorizer.joblib, mail_metadata.json'
    },
    {
      id: 'ml_service', label: 'ml_service/', sub: 'FastAPI Gateway (Port 8001)', x: 0.50, y: 0.50, color: '#38bdf8', glow: 'rgba(56, 189, 248, 0.5)',
      what: 'Dedicated high-performance Python inference microservice. Exposes /predict/email and /predict/url endpoints with lifespan singleton model loading in an isolated Docker network.',
      files: 'main.py, config.py, model_loader.py, mail_service.py, link_service.py, schemas/email.py, schemas/url.py'
    },
    {
      id: 'backend', label: 'backend/', sub: 'Laravel API Gateway (Port 8000)', x: 0.78, y: 0.35, color: '#f59e0b', glow: 'rgba(245, 158, 11, 0.45)',
      what: 'Enterprise gateway managing client routing, rate limiting, token authentication, MySQL persistence, and asynchronous orchestration to ml_service:8001.',
      files: 'EmailScanController.php, UrlScanController.php, MlInferenceClient.php, ScanRecord.php, api.php, create_scan_records_table.php'
    },
    {
      id: 'frontend', label: 'frontend/', sub: 'Reactive UI (Vite + React)', x: 0.78, y: 0.65, color: '#10b981', glow: 'rgba(168, 85, 129, 0.45)',
      what: 'Cybersecurity dashboard featuring email paste inspection, URL scanning, visual risk gauges, and this interactive academic report.',
      files: 'App.jsx, EmailScanner.jsx, UrlScanner.jsx, ResultCard.jsx, NeuralReport.jsx, api.js, index.css'
    },
    {
      id: 'docs', label: 'docs/ & scripts/', sub: 'Contracts & Provenance', x: 0.50, y: 0.18, color: '#f43f5e', glow: 'rgba(244, 63, 94, 0.45)',
      what: 'Authoritative architectural decision records (ADR-001 through ADR-010), deployment contracts, dataset download logs, and update scripts.',
      files: 'decisions.md, model-artifacts.md, model-evaluation.md, dataset_checksums.json, update_notebooks.py'
    }
  ];

  const synapses = [
    { from: 'link', to: 'ml_service', speed: 0.012 },
    { from: 'mail', to: 'ml_service', speed: 0.010 },
    { from: 'docs', to: 'link', speed: 0.008 },
    { from: 'docs', to: 'mail', speed: 0.008 },
    { from: 'ml_service', to: 'backend', speed: 0.015 },
    { from: 'backend', to: 'frontend', speed: 0.015 },
    { from: 'frontend', to: 'backend', speed: 0.012 }
  ];

  const [activeTab, setActiveTab] = useState('overview');
  const [currentSystem, setCurrentSystem] = useState(systems[0]);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    let animationFrameId;

    const handleResize = () => {
      if (canvas.parentElement) {
        canvas.width = canvas.parentElement.clientWidth;
        canvas.height = canvas.parentElement.clientHeight || 480;
      }
    };
    handleResize();
    window.addEventListener('resize', handleResize);

    const particles = [];
    for (let i = 0; i < 35; i++) {
      const syn = synapses[Math.floor(Math.random() * synapses.length)];
      particles.push({
        syn,
        progress: Math.random(),
        size: Math.random() * 2 + 1.5,
        speed: syn.speed * (0.8 + Math.random() * 0.4)
      });
    }

    const render = () => {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      const w = canvas.width;
      const h = canvas.height;

      // Draw Synapses
      synapses.forEach(syn => {
        const fromNode = systems.find(n => n.id === syn.from);
        const toNode = systems.find(n => n.id === syn.to);
        if (!fromNode || !toNode) return;

        const x1 = fromNode.x * w;
        const y1 = fromNode.y * h;
        const x2 = toNode.x * w;
        const y2 = toNode.y * h;

        ctx.beginPath();
        ctx.moveTo(x1, y1);
        ctx.lineTo(x2, y2);
        ctx.strokeStyle = (fromNode.id === currentSystem.id || toNode.id === currentSystem.id)
          ? currentSystem.glow
          : 'rgba(255, 255, 255, 0.08)';
        ctx.lineWidth = (fromNode.id === currentSystem.id || toNode.id === currentSystem.id) ? 2.5 : 1.5;
        ctx.stroke();
      });

      // Pulse particles
      particles.forEach(p => {
        p.progress += p.speed;
        if (p.progress > 1) p.progress = 0;

        const fromNode = systems.find(n => n.id === p.syn.from);
        const toNode = systems.find(n => n.id === p.syn.to);
        if (!fromNode || !toNode) return;

        const curX = fromNode.x * w + (toNode.x * w - fromNode.x * w) * p.progress;
        const curY = fromNode.y * h + (toNode.y * h - fromNode.y * h) * p.progress;

        ctx.beginPath();
        ctx.arc(curX, curY, p.size, 0, Math.PI * 2);
        ctx.fillStyle = fromNode.color;
        ctx.shadowColor = fromNode.color;
        ctx.shadowBlur = 8;
        ctx.fill();
        ctx.shadowBlur = 0;
      });

      // Draw Nodes
      systems.forEach(node => {
        const nx = node.x * w;
        const ny = node.y * h;
        const isSelected = node.id === currentSystem.id;
        const radius = isSelected ? 34 : 26;

        ctx.beginPath();
        ctx.arc(nx, ny, radius + (isSelected ? 8 : 4), 0, Math.PI * 2);
        ctx.fillStyle = isSelected ? node.glow : 'rgba(255,255,255,0.03)';
        ctx.fill();

        ctx.beginPath();
        ctx.arc(nx, ny, radius, 0, Math.PI * 2);
        ctx.fillStyle = '#0c121e';
        ctx.strokeStyle = isSelected ? node.color : 'rgba(255,255,255,0.18)';
        ctx.lineWidth = isSelected ? 3.5 : 1.5;
        ctx.shadowColor = node.color;
        ctx.shadowBlur = isSelected ? 16 : 4;
        ctx.fill();
        ctx.stroke();
        ctx.shadowBlur = 0;

        ctx.beginPath();
        ctx.arc(nx, ny, isSelected ? 5.5 : 3.5, 0, Math.PI * 2);
        ctx.fillStyle = node.color;
        ctx.fill();

        ctx.font = isSelected ? 'bold 12px Outfit' : '500 11px Outfit';
        ctx.fillStyle = isSelected ? '#ffffff' : '#cbd5e1';
        ctx.textAlign = 'center';
        ctx.fillText(node.label, nx, ny + radius + 16);

        ctx.font = '10px JetBrains Mono';
        ctx.fillStyle = isSelected ? node.color : '#64748b';
        ctx.fillText(node.sub, nx, ny + radius + 28);
      });

      animationFrameId = requestAnimationFrame(render);
    };

    render();

    const handleClick = (e) => {
      const rect = canvas.getBoundingClientRect();
      const clickX = e.clientX - rect.left;
      const clickY = e.clientY - rect.top;
      const w = canvas.width;
      const h = canvas.height;

      systems.forEach(node => {
        const nx = node.x * w;
        const ny = node.y * h;
        if (Math.hypot(clickX - nx, clickY - ny) < 42) {
          setCurrentSystem(node);
        }
      });
    };

    canvas.addEventListener('click', handleClick);

    return () => {
      window.removeEventListener('resize', handleResize);
      canvas.removeEventListener('click', handleClick);
      cancelAnimationFrame(animationFrameId);
    };
  }, [currentSystem]);

  return (
    <div style={{ marginTop: '1.5rem', width: '100%' }}>
      {/* Presentation Header */}
      <div style={{ textAlign: 'center', marginBottom: '2.5rem' }}>
        <div style={{
          display: 'inline-block',
          fontFamily: 'var(--font-mono)',
          fontSize: '0.8rem',
          textTransform: 'uppercase',
          letterSpacing: '0.12em',
          color: '#00f5d4',
          background: 'rgba(0, 245, 212, 0.08)',
          padding: '0.35rem 0.9rem',
          borderRadius: '6px',
          border: '1px solid rgba(0, 245, 212, 0.25)',
          marginBottom: '1rem'
        }}>
          Pedagogical Report for Professor / Supervisor Review
        </div>
        <h2 style={{ fontSize: '2.4rem', fontWeight: '800', letterSpacing: '-0.03em', marginBottom: '0.75rem' }}>
          Step-by-Step Project Validation Dossier
        </h2>
        <p style={{ color: 'var(--text-secondary)', maxWidth: '800px', margin: '0 auto', fontSize: '1.05rem', lineHeight: '1.6' }}>
          Organized in simple, direct language detailing each academic milestone: 
          Dataset Provenance &rarr; Quality Audit &rarr; Cleaning &rarr; Zero-Fetch Features &rarr; Model Evaluation &rarr; Folder Map.
        </p>
      </div>

      {/* Verified Metrics Cards */}
      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
        gap: '1rem',
        marginBottom: '2.5rem'
      }}>
        <div className="glass-panel" style={{ padding: '1.25rem' }}>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', textTransform: 'uppercase', fontFamily: 'var(--font-mono)' }}>
            URL Model (Random Forest)
          </div>
          <div style={{ fontSize: '1.85rem', fontWeight: '700', color: '#00f5d4' }}>99.46% F1</div>
          <div style={{ fontSize: '0.8rem', color: '#10b981', marginTop: '0.2rem' }}>✓ 235k PhiUSIIL Records</div>
        </div>

        <div className="glass-panel" style={{ padding: '1.25rem' }}>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', textTransform: 'uppercase', fontFamily: 'var(--font-mono)' }}>
            Email Model (Logistic Reg)
          </div>
          <div style={{ fontSize: '1.85rem', fontWeight: '700', color: '#a855f7' }}>98.52% F1</div>
          <div style={{ fontSize: '0.8rem', color: '#10b981', marginTop: '0.2rem' }}>✓ 70k Zenodo Emails</div>
        </div>

        <div className="glass-panel" style={{ padding: '1.25rem' }}>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', textTransform: 'uppercase', fontFamily: 'var(--font-mono)' }}>
            Automated Tests
          </div>
          <div style={{ fontSize: '1.85rem', fontWeight: '700', color: '#38bdf8' }}>44 / 44 PASSED</div>
          <div style={{ fontSize: '0.8rem', color: '#10b981', marginTop: '0.2rem' }}>✓ 100% Pass Across Full Suite</div>
        </div>

        <div className="glass-panel" style={{ padding: '1.25rem' }}>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', textTransform: 'uppercase', fontFamily: 'var(--font-mono)' }}>
            Scoring Latency
          </div>
          <div style={{ fontSize: '1.85rem', fontWeight: '700', color: '#10b981' }}>0.75 ms</div>
          <div style={{ fontSize: '0.8rem', color: '#10b981', marginTop: '0.2rem' }}>✓ Real-Time SLA Met (&lt;10ms)</div>
        </div>
      </div>

      {/* Step Pills Switcher */}
      <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap', justifyContent: 'center', marginBottom: '2.5rem' }}>
        {[
          { id: 'step1', label: '1️⃣ Data Acquisition' },
          { id: 'step2', label: '2️⃣ Inspection & 404 Fix' },
          { id: 'step3', label: '3️⃣ Cleaning & Deduplication' },
          { id: 'step4', label: '4️⃣ Zero-Fetch Features' },
          { id: 'step5', label: '5️⃣ Model Selection' },
          { id: 'step6', label: '6️⃣ Test Results' },
          { id: 'neural', label: '7️⃣ Neural Folder Map' },
          { id: 'checklist', label: '✅ Professor Sign-Off' }
        ].map(tab => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            style={{
              padding: '0.5rem 1rem',
              borderRadius: '8px',
              border: activeTab === tab.id ? '1px solid #00f5d4' : '1px solid var(--border-color)',
              background: activeTab === tab.id ? 'rgba(0, 245, 212, 0.15)' : 'rgba(255, 255, 255, 0.03)',
              color: activeTab === tab.id ? '#ffffff' : 'var(--text-secondary)',
              fontFamily: 'var(--font-sans)',
              fontSize: '0.875rem',
              fontWeight: '600',
              cursor: 'pointer'
            }}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {/* STEP 1 */}
      {activeTab === 'step1' && (
        <div className="glass-panel" style={{ padding: '2rem', marginBottom: '2.5rem' }}>
          <div style={{ fontSize: '0.8rem', fontFamily: 'var(--font-mono)', color: '#00f5d4', textTransform: 'uppercase' }}>STEP 01</div>
          <h3 style={{ fontSize: '1.6rem', fontWeight: '700', margin: '0.4rem 0 1rem' }}>Dataset Acquisition &amp; Cryptographic Provenance</h3>
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.95rem', lineHeight: '1.6', marginBottom: '1.5rem' }}>
            We chose peer-reviewed, recognized benchmarks totaling over 305,000 combined records to reflect modern real-world attacks:
          </p>

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '1.25rem' }}>
            <div style={{ background: 'rgba(0,0,0,0.3)', border: '1px solid var(--border-color)', borderRadius: '8px', padding: '1.25rem' }}>
              <h4 style={{ color: '#00f5d4', marginBottom: '0.5rem' }}>🔗 URL Benchmark: PhiUSIIL (UCI ID: 967)</h4>
              <p style={{ fontSize: '0.9rem', color: 'var(--text-secondary)', lineHeight: '1.5' }}>
                Contains <strong>235,795 URLs</strong> (134,850 legitimate + 100,945 phishing) from Alexa, Tranco, PhishTank, and OpenPhish.
                <br /><strong>SHA-256:</strong> <code style={{ color: '#ffffff', fontSize: '0.8rem' }}>a236549cd369cd80bd478ff8e1779cbf44c58d5c3f79f7a51a1adbed7d06d1c6</code>
              </p>
            </div>

            <div style={{ background: 'rgba(0,0,0,0.3)', border: '1px solid var(--border-color)', borderRadius: '8px', padding: '1.25rem' }}>
              <h4 style={{ color: '#a855f7', marginBottom: '0.5rem' }}>✉️ Email Benchmark: Curated Zenodo Corpus</h4>
              <p style={{ fontSize: '0.9rem', color: 'var(--text-secondary)', lineHeight: '1.5' }}>
                Combines CEAS_08, Enron, and Nazario archives totaling <strong>69,938 emails</strong> (DOI: 10.5281/zenodo.8339691).
                <br /><strong>SHA-256:</strong> <code style={{ color: '#ffffff', fontSize: '0.8rem' }}>818fc26720e20f01b14e561e6c15f5662eeae329882af6a290f0c01d372e8928</code>
              </p>
            </div>
          </div>
        </div>
      )}

      {/* STEP 2 */}
      {activeTab === 'step2' && (
        <div className="glass-panel" style={{ padding: '2rem', marginBottom: '2.5rem' }}>
          <div style={{ fontSize: '0.8rem', fontFamily: 'var(--font-mono)', color: '#00f5d4', textTransform: 'uppercase' }}>STEP 02</div>
          <h3 style={{ fontSize: '1.6rem', fontWeight: '700', margin: '0.4rem 0 1rem' }}>Data Inspection &amp; The 404 Silent Fallback Resolution</h3>
          
          <div style={{ background: 'rgba(239, 68, 68, 0.1)', border: '1px solid rgba(239, 68, 68, 0.3)', borderRadius: '8px', padding: '1rem', marginBottom: '1.25rem' }}>
            <h4 style={{ color: '#ef4444', marginBottom: '0.4rem' }}>⚠️ The Critical Flaw We Discovered:</h4>
            <p style={{ fontSize: '0.9rem', color: '#f8fafc', lineHeight: '1.5' }}>
              The UCI download link had a single-letter typo: <code>phiusil</code> instead of <code>phiusiil</code>. The server returned an HTTP 404 text string <code>b'NOT FOUND'</code> (9 bytes).
              The old notebook caught the extraction error and <strong>silently fell back to 100 synthetic rows</strong>, training on 70 rows and reporting artificial 100% metrics.
            </p>
          </div>

          <div style={{ background: 'rgba(16, 185, 129, 0.1)', border: '1px solid rgba(16, 185, 129, 0.3)', borderRadius: '8px', padding: '1rem' }}>
            <h4 style={{ color: '#10b981', marginBottom: '0.4rem' }}>🛡️ How We Fixed It (Strict Fail-Closed Policy):</h4>
            <p style={{ fontSize: '0.9rem', color: '#f8fafc', lineHeight: '1.5' }}>
              We removed all synthetic fallbacks. We fixed the URL spelling and added pre-training assertions: 
              the pipeline now <strong>crashes immediately</strong> if rows &lt; 100,000 for URLs or &lt; 30,000 for emails. 
              Unit tests in <code>link/tests/test_dataset_acquisition_fail_closed.py</code> prove that corrupted downloads never pass.
            </p>
          </div>
        </div>
      )}

      {/* STEP 3 */}
      {activeTab === 'step3' && (
        <div className="glass-panel" style={{ padding: '2rem', marginBottom: '2.5rem' }}>
          <div style={{ fontSize: '0.8rem', fontFamily: 'var(--font-mono)', color: '#00f5d4', textTransform: 'uppercase' }}>STEP 03</div>
          <h3 style={{ fontSize: '1.6rem', fontWeight: '700', margin: '0.4rem 0 1rem' }}>Data Cleaning &amp; Leak-Free Deduplication</h3>
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.95rem', lineHeight: '1.6', marginBottom: '1.25rem' }}>
            Raw internet text contains noise, obfuscated HTML tags, and duplicate newsletter templates that can distort ML evaluations.
          </p>

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '1.25rem' }}>
            <div style={{ background: 'rgba(0,0,0,0.3)', border: '1px solid var(--border-color)', borderRadius: '8px', padding: '1.25rem' }}>
              <h4 style={{ color: '#38bdf8', marginBottom: '0.5rem' }}>1. HTML &amp; Entity Sanitization</h4>
              <p style={{ fontSize: '0.9rem', color: 'var(--text-secondary)', lineHeight: '1.5' }}>
                <code>EmailCleaner</code> strips <code>&lt;script&gt;</code> and <code>&lt;style&gt;</code> tags, unescapes HTML entities (e.g., <code>&amp;amp;</code> &rarr; <code>&amp;</code>), 
                and extracts embedded hyperlinks for separate URL inspection.
              </p>
            </div>

            <div style={{ background: 'rgba(0,0,0,0.3)', border: '1px solid var(--border-color)', borderRadius: '8px', padding: '1.25rem' }}>
              <h4 style={{ color: '#10b981', marginBottom: '0.5rem' }}>2. SHA-256 Deduplication (Leakage Prevention)</h4>
              <p style={{ fontSize: '0.9rem', color: 'var(--text-secondary)', lineHeight: '1.5' }}>
                We hash the cleaned content <strong>before</strong> the train/test split. 
                Conflicting labels on identical text are removed, and duplicates are dropped. 
                This guarantees <strong>zero data leakage</strong> between Train (70%), Val (15%), and Test (15%) splits.
              </p>
            </div>
          </div>
        </div>
      )}

      {/* STEP 4 */}
      {activeTab === 'step4' && (
        <div className="glass-panel" style={{ padding: '2rem', marginBottom: '2.5rem' }}>
          <div style={{ fontSize: '0.8rem', fontFamily: 'var(--font-mono)', color: '#00f5d4', textTransform: 'uppercase' }}>STEP 04</div>
          <h3 style={{ fontSize: '1.6rem', fontWeight: '700', margin: '0.4rem 0 1rem' }}>Zero-Fetch Lexical Feature Engineering</h3>
          
          <div style={{ background: 'rgba(0, 245, 212, 0.05)', border: '1px solid rgba(0, 245, 212, 0.25)', borderRadius: '8px', padding: '1rem', marginBottom: '1.25rem' }}>
            <h4 style={{ color: '#00f5d4', marginBottom: '0.3rem' }}>Why the "Zero-Fetch" Principle is Critical:</h4>
            <p style={{ fontSize: '0.9rem', color: '#e2e8f0', lineHeight: '1.5' }}>
              Standard URL scanners query external DNS or HTTP servers. This alerts attackers that their phishing link is detected, leaks honeypot visits, and introduces SSRF vulnerabilities. 
              Our <strong>25 Category A features</strong> execute purely in memory in <strong>0.65 milliseconds</strong> with zero network footprint.
            </p>
          </div>

          <div style={{ fontSize: '0.9rem', color: 'var(--text-secondary)', lineHeight: '1.6' }}>
            <strong>Key Features Computed:</strong>
            <ul style={{ paddingLeft: '1.5rem', marginTop: '0.5rem', display: 'flex', flexDirection: 'column', gap: '0.4rem' }}>
              <li><code>URLCharProb</code>: Shannon character entropy to detect algorithmic Domain Generation (DGA).</li>
              <li><code>CharContinuationRate</code>: Repeated character sequences used in typosquatting (e.g. <code>paaaypal.com</code>).</li>
              <li><code>URLSimilarityIndex</code>: Levenshtein distance against high-value spoofed brands (Google, PayPal, Microsoft).</li>
              <li><code>IsDomainIP</code>: Direct numeric IP addresses (highest individual phishing risk factor).</li>
              <li><code>TF-IDF Word n-grams</code>: 5,000 sublinear word n-grams (1-2) capturing coercive urgency ("account suspended").</li>
            </ul>
          </div>
        </div>
      )}

      {/* STEP 5 */}
      {activeTab === 'step5' && (
        <div className="glass-panel" style={{ padding: '2rem', marginBottom: '2.5rem' }}>
          <div style={{ fontSize: '0.8rem', fontFamily: 'var(--font-mono)', color: '#00f5d4', textTransform: 'uppercase' }}>STEP 05</div>
          <h3 style={{ fontSize: '1.6rem', fontWeight: '700', margin: '0.4rem 0 1rem' }}>Model Training, Comparison &amp; Threshold Calibration</h3>

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))', gap: '1.25rem', marginBottom: '1.25rem' }}>
            <div style={{ background: 'rgba(0,0,0,0.3)', border: '1px solid var(--border-color)', borderRadius: '8px', padding: '1.25rem' }}>
              <h4 style={{ color: '#00f5d4', marginBottom: '0.5rem' }}>URL Architecture: Random Forest (Selected)</h4>
              <p style={{ fontSize: '0.9rem', color: 'var(--text-secondary)', lineHeight: '1.5' }}>
                Trained 50 estimators with <code>max_depth=12</code>. 
                Outperformed Logistic Regression (F1 = 0.9122 vs <strong>0.9946</strong>) because decision trees effectively capture non-linear interactions between high entropy, numeric IPs, and TLD probabilities.
              </p>
            </div>

            <div style={{ background: 'rgba(0,0,0,0.3)', border: '1px solid var(--border-color)', borderRadius: '8px', padding: '1.25rem' }}>
              <h4 style={{ color: '#a855f7', marginBottom: '0.5rem' }}>Email Architecture: Logistic Regression (Selected)</h4>
              <p style={{ fontSize: '0.9rem', color: 'var(--text-secondary)', lineHeight: '1.5' }}>
                Trained with $C=1.0$ on 5,000 TF-IDF features. 
                Achieved <strong>98.52% F1</strong> with sub-millisecond latency. 
                Provides calibrated posterior probabilities for our 3-tier risk system and direct token coefficient explainability.
              </p>
            </div>
          </div>
        </div>
      )}

      {/* STEP 6 */}
      {activeTab === 'step6' && (
        <div className="glass-panel" style={{ padding: '2rem', marginBottom: '2.5rem' }}>
          <div style={{ fontSize: '0.8rem', fontFamily: 'var(--font-mono)', color: '#00f5d4', textTransform: 'uppercase' }}>STEP 06</div>
          <h3 style={{ fontSize: '1.6rem', fontWeight: '700', margin: '0.4rem 0 1rem' }}>Held-Out Test Results &amp; Latency SLAs</h3>

          <div style={{ overflowX: 'auto', marginBottom: '1.25rem' }}>
            <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.9rem', textAlign: 'left' }}>
              <thead>
                <tr style={{ borderBottom: '1px solid var(--border-color)', background: 'rgba(0,0,0,0.2)' }}>
                  <th style={{ padding: '0.75rem', color: 'var(--text-secondary)' }}>Model</th>
                  <th style={{ padding: '0.75rem', color: 'var(--text-secondary)' }}>Test Split</th>
                  <th style={{ padding: '0.75rem', color: 'var(--text-secondary)' }}>Accuracy</th>
                  <th style={{ padding: '0.75rem', color: 'var(--text-secondary)' }}>Precision</th>
                  <th style={{ padding: '0.75rem', color: 'var(--text-secondary)' }}>Recall</th>
                  <th style={{ padding: '0.75rem', color: 'var(--text-secondary)' }}>F1-Score</th>
                  <th style={{ padding: '0.75rem', color: 'var(--text-secondary)' }}>Scoring Time</th>
                </tr>
              </thead>
              <tbody>
                <tr style={{ borderBottom: '1px solid rgba(255,255,255,0.05)' }}>
                  <td style={{ padding: '0.85rem 0.75rem', fontWeight: '700', color: '#ffffff' }}>URL Random Forest</td>
                  <td style={{ padding: '0.85rem 0.75rem', fontFamily: 'var(--font-mono)' }}>35,370 URLs</td>
                  <td style={{ padding: '0.85rem 0.75rem', color: '#00f5d4', fontWeight: '700' }}>99.54%</td>
                  <td style={{ padding: '0.85rem 0.75rem', color: '#00f5d4', fontWeight: '700' }}>99.89%</td>
                  <td style={{ padding: '0.85rem 0.75rem', color: '#00f5d4', fontWeight: '700' }}>99.04%</td>
                  <td style={{ padding: '0.85rem 0.75rem', color: '#00f5d4', fontWeight: '700' }}>99.46%</td>
                  <td style={{ padding: '0.85rem 0.75rem', color: '#10b981', fontWeight: '600' }}>~0.65 ms</td>
                </tr>
                <tr>
                  <td style={{ padding: '0.85rem 0.75rem', fontWeight: '700', color: '#ffffff' }}>Email Logistic Reg</td>
                  <td style={{ padding: '0.85rem 0.75rem', fontFamily: 'var(--font-mono)' }}>10,491 Emails</td>
                  <td style={{ padding: '0.85rem 0.75rem', color: '#a855f7', fontWeight: '700' }}>98.42%</td>
                  <td style={{ padding: '0.85rem 0.75rem', color: '#a855f7', fontWeight: '700' }}>98.22%</td>
                  <td style={{ padding: '0.85rem 0.75rem', color: '#a855f7', fontWeight: '700' }}>98.82%</td>
                  <td style={{ padding: '0.85rem 0.75rem', color: '#a855f7', fontWeight: '700' }}>98.52%</td>
                  <td style={{ padding: '0.85rem 0.75rem', color: '#10b981', fontWeight: '600' }}>~0.85 ms</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* STEP 7: NEURAL CANVAS */}
      {activeTab === 'neural' && (
        <div className="glass-panel" style={{ padding: '1.5rem', marginBottom: '2.5rem' }}>
          <div style={{ fontSize: '0.8rem', fontFamily: 'var(--font-mono)', color: '#00f5d4', textTransform: 'uppercase' }}>STEP 07</div>
          <h3 style={{ fontSize: '1.6rem', fontWeight: '700', margin: '0.4rem 0 1rem' }}>Interactive Neural Directory Map</h3>
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.95rem', marginBottom: '1rem' }}>
            Click any system hub in the canvas to inspect its role, files, and engineering purpose:
          </p>

          <div style={{ position: 'relative', background: '#06080d', borderRadius: '10px', height: '480px', overflow: 'hidden' }}>
            <canvas ref={canvasRef} style={{ width: '100%', height: '100%', display: 'block', cursor: 'pointer' }} />
          </div>

          <div style={{ marginTop: '1.25rem', padding: '1rem', background: 'rgba(0,0,0,0.3)', borderRadius: '8px', border: '1px solid var(--border-color)' }}>
            <div style={{ fontSize: '0.75rem', fontFamily: 'var(--font-mono)', color: '#00f5d4', textTransform: 'uppercase' }}>
              SELECTED DIRECTORY: <span style={{ color: '#ffffff', fontWeight: '700' }}>{currentSystem.label} ({currentSystem.sub})</span>
            </div>
            <div style={{ fontSize: '0.9rem', color: '#e2e8f0', margin: '0.4rem 0' }}>
              {currentSystem.what}
            </div>
            <div style={{ fontSize: '0.8rem', fontFamily: 'var(--font-mono)', color: currentSystem.color }}>
              FILES: {currentSystem.files}
            </div>
          </div>
        </div>
      )}

      {/* CHECKLIST */}
      {activeTab === 'checklist' && (
        <div className="glass-panel" style={{ padding: '2rem', marginBottom: '2.5rem', border: '1px solid rgba(16, 185, 129, 0.3)' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '1rem' }}>
            <span style={{ fontSize: '1.5rem' }}>✅</span>
            <h3 style={{ fontSize: '1.5rem', fontWeight: '700', color: '#ffffff' }}>Supervisor Validation Sign-Off Checklist</h3>
          </div>
          <p style={{ color: 'var(--text-secondary)', fontSize: '0.95rem', marginBottom: '1.25rem' }}>
            All project milestones verified and passing in local automated tests:
          </p>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '0.75rem' }}>
            {[
              { title: '1. Dataset Integrity & SHA-256 Hashes', desc: 'Verified 235,795 URLs (UCI 967) and 69,938 Emails (Zenodo DOI: 8339691).' },
              { title: '2. Fail-Closed Acquisition Enforced', desc: 'Zero synthetic data fallbacks. Notebooks halt safely if dataset thresholds are unmet.' },
              { title: '3. Zero-Fetch Lexical Parity', desc: 'Zero remote DNS/HTTP requests. 100% vector parity between Colab training and FastAPI inference.' },
              { title: '4. Leak-Free Data Partitioning', desc: 'SHA-256 deduplication applied prior to 70/15/15 train/val/test splitting.' },
              { title: '5. Empirical Metrics & Latency SLAs', desc: '99.46% URL F1, 98.52% Mail F1, sub-millisecond inference time. All 44 tests pass.' },
              { title: '6. Docker Microservice Isolation', desc: 'FastAPI ML inference runs on an internal Docker bridge with zero public port exposure.' }
            ].map((item, idx) => (
              <div key={idx} style={{ display: 'flex', gap: '0.75rem', alignItems: 'flex-start', padding: '0.65rem 0', borderBottom: '1px solid rgba(255,255,255,0.05)' }}>
                <span style={{ background: 'rgba(16, 185, 129, 0.2)', border: '1px solid #10b981', color: '#10b981', borderRadius: '50%', width: '20px', height: '20px', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.75rem', fontWeight: '700', flexShrink: 0 }}>✓</span>
                <div>
                  <div style={{ fontSize: '0.925rem', fontWeight: '600', color: '#ffffff' }}>{item.title}</div>
                  <div style={{ fontSize: '0.825rem', color: 'var(--text-secondary)' }}>{item.desc}</div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Standalone Button */}
      <div style={{ textAlign: 'center', marginTop: '1.5rem', marginBottom: '2rem' }}>
        <a
          href="/docs/neural_architecture_report.html"
          target="_blank"
          rel="noopener noreferrer"
          style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: '0.5rem',
            padding: '0.85rem 1.75rem',
            borderRadius: '8px',
            background: 'linear-gradient(135deg, rgba(0,245,212,0.18), rgba(168,85,247,0.18))',
            border: '1px solid rgba(0,245,212,0.35)',
            color: '#00f5d4',
            textDecoration: 'none',
            fontSize: '0.95rem',
            fontWeight: '600',
            boxShadow: '0 0 20px rgba(0, 245, 212, 0.2)'
          }}
        >
          <span>🖥️</span> Open Fullscreen Standalone Academic Report
        </a>
      </div>
    </div>
  );
}
export default NeuralReport;
