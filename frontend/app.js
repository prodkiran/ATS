const { useState, useEffect, useCallback } = React;

const API_BASE = window.location.origin.includes('localhost') || window.location.origin.includes('127.0.0.1')
  ? window.location.origin
  : (localStorage.getItem('ats_api_url') || '/api');

const COLORS = { green: '#22C55E', blue: '#3B82F6', yellow: '#F59E0B', red: '#EF4444' };

function useCountUp(target, duration = 1200, active = true) {
  const [value, setValue] = useState(0);
  useEffect(() => {
    if (!active) { setValue(0); return; }
    let start = 0;
    const step = (ts) => {
      if (!start) start = ts;
      const p = Math.min((ts - start) / duration, 1);
      const eased = 1 - Math.pow(1 - p, 3);
      setValue(Math.round(eased * target * 10) / 10);
      if (p < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  }, [target, duration, active]);
  return value;
}

function IconLogo() {
  return (
    <img src="logo.png" alt="ResumeAI Logo" width="32" height="32" style={{ borderRadius: '6px', objectFit: 'contain' }} />
  );
}

function IconUpload() {
  return (
    <svg className="dropzone-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" aria-hidden="true">
      <path d="M12 16V4m0 0l-4 4m4-4l4 4M4 17v2a2 2 0 002 2h12a2 2 0 002-2v-2" strokeLinecap="round" strokeLinejoin="round"/>
    </svg>
  );
}

function Navbar() {
  return (
    <nav className="navbar" role="navigation" aria-label="Main navigation">
      <div className="navbar-inner">
        <div className="navbar-brand">
          <IconLogo />
          <span>ResumeAI</span>
        </div>
      </div>
    </nav>
  );
}

function ScoreRing({ score, color }) {
  const c = COLORS[color] || COLORS.blue;
  const animated = useCountUp(score, 1200);
  const r = 62;
  const circ = 2 * Math.PI * r;
  const offset = circ - (animated / 100) * circ;

  return (
    <div className="score-ring" style={{ borderColor: c }} role="img" aria-label={`ATS score ${score} out of 100`}>
      <svg viewBox="0 0 148 148" aria-hidden="true">
        <circle className="ring-bg" cx="74" cy="74" r={r} />
        <circle className="ring-fill" cx="74" cy="74" r={r} stroke={c}
          strokeDasharray={circ} strokeDashoffset={offset}
          style={{ filter: `drop-shadow(0 0 8px ${c}66)` }} />
      </svg>
      <span className="num" style={{ color: c }}>{animated}</span>
      <span className="lbl">ATS SCORE</span>
    </div>
  );
}

function MetricBar({ label, score }) {
  const c = score >= 70 ? COLORS.green : score >= 50 ? COLORS.yellow : COLORS.red;
  const animated = useCountUp(score, 1000);
  return (
    <div className="metric">
      <div className="name">{label}</div>
      <div className="val" style={{ color: c }}>{animated}%</div>
      <div className="bar" role="progressbar" aria-valuenow={score} aria-valuemin="0" aria-valuemax="100" aria-label={label}>
        <div className="bar-fill" style={{ width: `${animated}%`, background: c, color: c }} />
      </div>
    </div>
  );
}

function RadarChart({ scores }) {
  const labels = ['Keywords', 'Skills', 'Format', 'Experience'];
  const values = [scores.keywords, scores.skills, scores.format, scores.experience];
  const cx = 110, cy = 110, maxR = 80;
  const angleStep = (2 * Math.PI) / labels.length;

  const point = (i, val) => {
    const a = i * angleStep - Math.PI / 2;
    const r = (val / 100) * maxR;
    return { x: cx + r * Math.cos(a), y: cy + r * Math.sin(a) };
  };

  const gridLevels = [0.25, 0.5, 0.75, 1];
  const dataPoints = values.map((v, i) => point(i, v));
  const polygon = dataPoints.map(p => `${p.x},${p.y}`).join(' ');

  return (
    <div className="chart-section">
      <div className="chart-section-title">Performance Overview</div>
      <div className="radar-wrap">
        <svg className="radar-chart" viewBox="0 0 220 220" role="img" aria-label="Score radar chart">
          {gridLevels.map((lv, li) => (
            <polygon key={li} className="radar-axis" fill="none"
              points={labels.map((_, i) => { const p = point(i, lv * 100); return `${p.x},${p.y}`; }).join(' ')} />
          ))}
          {labels.map((_, i) => {
            const p = point(i, 100);
            return <line key={i} className="radar-axis" x1={cx} y1={cy} x2={p.x} y2={p.y} />;
          })}
          <polygon className="radar-polygon" points={polygon} />
          {labels.map((lbl, i) => {
            const p = point(i, 118);
            return <text key={lbl} className="radar-label" x={p.x} y={p.y} textAnchor="middle" dominantBaseline="middle">{lbl}</text>;
          })}
        </svg>
      </div>
    </div>
  );
}

function TagList({ items, type }) {
  if (!items?.length) return null;
  return (
    <div className="tags">
      {items.slice(0, 8).map(t => <span key={t} className={`tag ${type}`}>{t}</span>)}
    </div>
  );
}

function AnalysisCard({ iconClass, title, score, children }) {
  const c = score >= 70 ? COLORS.green : score >= 50 ? COLORS.yellow : COLORS.red;
  return (
    <div className="analysis-card">
      <div className="analysis-card-header">
        <div className={`analysis-card-icon ${iconClass}`}>
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true">
            <circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>
          </svg>
        </div>
        <span className="analysis-card-title">{title}</span>
        {score != null && <span className="analysis-card-score" style={{ color: c }}>{score}%</span>}
      </div>
      {children}
    </div>
  );
}

function FormatChecks({ checks }) {
  if (!checks) return null;
  const labels = {
    has_email: 'Email address',
    has_phone: 'Phone number',
    has_linkedin: 'LinkedIn profile',
    has_bullets: 'Bullet points',
    has_sections: 'Clear sections',
    reasonable_length: 'Optimal length',
    no_tables: 'ATS-friendly layout',
  };
  return (
    <div className="format-checks">
      {Object.entries(checks).map(([key, pass]) => (
        <div key={key} className={`format-check ${pass ? 'pass' : 'fail'}`}>
          <span aria-hidden="true">{pass ? '✓' : '✗'}</span>
          {labels[key] || key.replace(/_/g, ' ')}
        </div>
      ))}
    </div>
  );
}

function AnalyzeTab({ apiBase, onResult }) {
  const [jd, setJd] = useState('');
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [result, setResult] = useState(null);
  const [drag, setDrag] = useState(false);

  const handleFile = (f) => {
    if (f && /\.(pdf|docx|txt)$/i.test(f.name)) { setFile(f); setError(''); }
    else setError('Please upload a PDF, DOCX, or TXT file.');
  };

  const analyze = async () => {
    if (!file) return setError('Please select a resume file.');
    if (!jd.trim()) return setError('Please paste a job description.');
    setLoading(true); setError(''); setResult(null);
    try {
      const base = apiBase || window.location.origin;
      const uploadResp = await fetch(`${base}/upload`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ filename: file.name, content_type: file.type || 'application/pdf' }),
      });
      const uploadData = await uploadResp.json();
      if (!uploadResp.ok) throw new Error(uploadData.error || 'Upload failed');

      await fetch(uploadData.upload_url, { method: 'PUT', body: file, headers: { 'Content-Type': file.type || 'application/pdf' } });

      const analyzeResp = await fetch(`${base}/analyze`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          analysis_id: uploadData.analysis_id,
          s3_key: uploadData.s3_key,
          job_description: jd,
          filename: file.name,
          content_type: file.type || 'application/pdf',
        }),
      });
      const data = await analyzeResp.json();
      if (!analyzeResp.ok) throw new Error(data.error || 'Analysis failed');
      setResult(data);
      onResult?.();
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  };

  const b = result?.breakdown || {};
  const dropClasses = ['dropzone', drag && 'drag', file && 'has-file', loading && 'loading'].filter(Boolean).join(' ');

  return (
    <div className="tab-content">
      <div className="card">
        <div className="card-header">
          <div className="card-header-icon">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true">
              <path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z"/><path d="M14 2v6h6M16 13H8M16 17H8M10 9H8"/>
            </svg>
          </div>
          <div>
            <div className="card-header-text">Job Description</div>
            <div className="card-header-sub">Paste the full job posting for accurate matching</div>
          </div>
        </div>
        <label htmlFor="job-description">Job Description</label>
        <textarea id="job-description" value={jd} onChange={e => setJd(e.target.value)} placeholder="Paste the job posting here..." aria-label="Job description" />
      </div>

      <div className="card">
        <div className="card-header">
          <div className="card-header-icon">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true">
              <path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4M17 8l-5-5-5 5M12 3v12"/>
            </svg>
          </div>
          <div>
            <div className="card-header-text">Resume Upload</div>
            <div className="card-header-sub">PDF, DOCX, or TXT — drag & drop supported</div>
          </div>
        </div>
        <label htmlFor="file-input">Resume</label>
        <div className={dropClasses}
          onDragOver={e => { e.preventDefault(); setDrag(true); }}
          onDragLeave={() => setDrag(false)}
          onDrop={e => { e.preventDefault(); setDrag(false); handleFile(e.dataTransfer.files[0]); }}
          onClick={() => document.getElementById('file-input').click()}
          role="button" tabIndex={0} aria-label="Upload resume"
          onKeyDown={e => { if (e.key === 'Enter' || e.key === ' ') document.getElementById('file-input').click(); }}>
          <input id="file-input" type="file" accept=".pdf,.docx,.txt" onChange={e => handleFile(e.target.files[0])} />
          {file ? (
            <div className="file-name">
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true">
                <path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z"/><path d="M14 2v6h6"/>
              </svg>
              {file.name}
            </div>
          ) : (
            <>
              <IconUpload />
              <p>Drop resume here or click to browse</p>
              <p>PDF, DOCX, or TXT</p>
            </>
          )}
        </div>
      </div>

      <button className={`btn ${loading ? 'loading' : ''}`} onClick={analyze} disabled={loading} aria-busy={loading}>
        {loading && <span className="btn-spinner" aria-hidden="true" />}
        {loading ? 'Analyzing...' : 'Analyze Resume'}
      </button>

      {error && (
        <div className="error" role="alert">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true">
            <circle cx="12" cy="12" r="10"/><path d="M12 8v4M12 16h.01"/>
          </svg>
          {error}
        </div>
      )}

      {result && (
        <div className="card results-dashboard" style={{ marginTop: '1rem' }}>
          <div className="results-header">
            <ScoreRing score={result.overall_score} color={result.verdict_color} />
            <div className="verdict" style={{ color: COLORS[result.verdict_color] }}>{result.verdict}</div>
            <p className="verdict-sub">Based on keyword, skills, format & experience analysis</p>
          </div>

          <div className="breakdown">
            <MetricBar label="Keyword Match" score={b.keyword_match?.score || 0} />
            <MetricBar label="Skills Match" score={b.skills_match?.score || 0} />
            <MetricBar label="Format Score" score={b.format_score?.score || 0} />
            <MetricBar label="Experience" score={b.experience_relevance?.score || 0} />
          </div>

          <RadarChart scores={{
            keywords: b.keyword_match?.score || 0,
            skills: b.skills_match?.score || 0,
            format: b.format_score?.score || 0,
            experience: b.experience_relevance?.score || 0,
          }} />

          <div className="analysis-grid">
            {b.keyword_match?.missing?.length > 0 && (
              <AnalysisCard iconClass="keywords" title="Missing Keywords" score={b.keyword_match?.score}>
                <TagList items={b.keyword_match.missing} type="miss" />
              </AnalysisCard>
            )}
            {b.keyword_match?.matched?.length > 0 && (
              <AnalysisCard iconClass="strength" title="Matched Keywords" score={b.keyword_match?.score}>
                <TagList items={b.keyword_match.matched} type="match" />
              </AnalysisCard>
            )}
            {b.skills_match && (
              <AnalysisCard iconClass="skills" title="Skills Analysis" score={b.skills_match?.score}>
                {b.skills_match.matched?.length > 0 && (
                  <div className="section-block">
                    <label>Matched Skills</label>
                    <TagList items={b.skills_match.matched} type="match" />
                  </div>
                )}
                {b.skills_match.missing?.length > 0 && (
                  <div className="section-block">
                    <label>Missing Skills</label>
                    <TagList items={b.skills_match.missing} type="miss" />
                  </div>
                )}
              </AnalysisCard>
            )}
            {b.format_score && (
              <AnalysisCard iconClass="format" title="Formatting" score={b.format_score?.score}>
                <FormatChecks checks={b.format_score.checks} />
              </AnalysisCard>
            )}
            {b.experience_relevance && (
              <AnalysisCard iconClass="experience" title="Experience Analysis" score={b.experience_relevance?.score}>
                {b.experience_relevance.highlights?.length > 0 ? (
                  <>
                    <label>Relevant Highlights</label>
                    <TagList items={b.experience_relevance.highlights} type="match" />
                  </>
                ) : (
                  <p style={{ fontSize: '0.8125rem', color: '#94A3B8' }}>Tailor your experience section to mirror job requirements.</p>
                )}
              </AnalysisCard>
            )}
          </div>

          {result.suggestions?.length > 0 && (
            <div className="suggestions">
              <div className="suggestions-header">
                <div className="ai-avatar" aria-hidden="true">
                  <svg width="18" height="18" viewBox="0 0 24 24" fill="white">
                    <path d="M12 2a2 2 0 012 2c0 .74-.4 1.39-1 1.73V7h1a7 7 0 017 7h1a2 2 0 110 4h-1.07A7.001 7.001 0 0112 19a7.001 7.001 0 01-6.93-1H4a2 2 0 110-4h1a7 7 0 017-7h1V5.73A2 2 0 0112 2z"/>
                  </svg>
                </div>
                <div>
                  <h3>AI Recommendations</h3>
                  <div className="suggestions-sub">Personalized suggestions to improve your ATS score</div>
                </div>
              </div>
              <ul>{result.suggestions.map((s, i) => <li key={i}>{s}</li>)}</ul>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

function HistoryTab({ apiBase, refreshKey }) {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const base = apiBase || window.location.origin;
      const resp = await fetch(`${base}/history`);
      const data = await resp.json();
      setItems(data.history || []);
    } catch { setItems([]); }
    finally { setLoading(false); }
  }, [apiBase]);

  useEffect(() => { load(); }, [load, refreshKey]);

  if (loading) return (
    <div className="empty tab-content">
      <div className="btn-spinner" style={{ margin: '0 auto 1rem', display: 'block' }} aria-hidden="true" />
      Loading history...
    </div>
  );
  if (!items.length) return (
    <div className="empty tab-content">
      <svg className="empty-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" aria-hidden="true">
        <path d="M12 8v4l3 3M21 12a9 9 0 11-18 0 9 9 0 0118 0z"/>
      </svg>
      No analyses yet. Run your first scan!
    </div>
  );

  return (
    <div className="history-list tab-content">
      {items.map(item => (
        <div key={item.analysis_id} className="history-item" tabIndex={0} role="listitem">
          <div>
            <div className="history-filename">{item.filename || 'Resume'}</div>
            <div className="history-meta">
              {item.verdict} · {new Date(item.timestamp * 1000).toLocaleString()}
            </div>
          </div>
          <div className="history-score" style={{ color: item.overall_score >= 70 ? COLORS.green : item.overall_score >= 50 ? COLORS.yellow : COLORS.red }}>
            {item.overall_score}
          </div>
        </div>
      ))}
    </div>
  );
}

function App() {
  const [tab, setTab] = useState('analyze');
  const [apiBase, setApiBase] = useState(API_BASE);
  const [refreshKey, setRefreshKey] = useState(0);
  const isDemo = !apiBase || apiBase.includes('localhost') || apiBase.includes('127.0.0.1');

  return (
    <>
      <Navbar />
      <div className="app">
        <header className="hero-section">
          <h1>ATS Resume Analyzer</h1>
          <p>Cloud-powered resume scoring against any job description</p>
          <span className="badge">{isDemo ? 'Demo Mode (Local)' : 'AWS Mode'}</span>
        </header>
        {!isDemo && (
          <div className="api-input">
            <input value={apiBase} onChange={e => { setApiBase(e.target.value); localStorage.setItem('ats_api_url', e.target.value); }} placeholder="API Gateway URL" aria-label="API Gateway URL" />
          </div>
        )}
        <div className="tabs" role="tablist" aria-label="Main sections">
          <button className={`tab ${tab === 'analyze' ? 'active' : ''}`} onClick={() => setTab('analyze')} role="tab" aria-selected={tab === 'analyze'}>Analyze</button>
          <button className={`tab ${tab === 'history' ? 'active' : ''}`} onClick={() => setTab('history')} role="tab" aria-selected={tab === 'history'}>History</button>
        </div>
        {tab === 'analyze'
          ? <AnalyzeTab apiBase={apiBase} onResult={() => setRefreshKey(k => k + 1)} />
          : <HistoryTab apiBase={apiBase} refreshKey={refreshKey} />}
      </div>
    </>
  );
}

ReactDOM.createRoot(document.getElementById('root')).render(<App />);
