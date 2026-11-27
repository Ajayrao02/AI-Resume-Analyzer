import { useEffect, useRef, useState } from 'react'
import {
  AlertIcon,
  CheckCircleIcon,
  FileTextIcon,
  SparklesIcon,
  TargetIcon,
  UploadIcon,
} from './components/Icons'
import { ScoreGauge } from './components/ScoreGauge'

const API_BASE = '/api'

export default function App() {
  const [backendStatus, setBackendStatus] = useState('checking')
  const [roles, setRoles] = useState({})
  const [sampleResume, setSampleResume] = useState('')

  const [inputMode, setInputMode] = useState('upload') // 'upload' | 'paste'
  const [selectedFile, setSelectedFile] = useState(null)
  const [resumeText, setResumeText] = useState('')
  const [presetRole, setPresetRole] = useState('fullstack_developer')
  const [jobDescription, setJobDescription] = useState('')
  const [dragging, setDragging] = useState(false)

  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [result, setResult] = useState(null)
  const [activeTab, setActiveTab] = useState('overview')

  const fileInputRef = useRef(null)

  const checkBackend = async () => {
    try {
      const [healthRes, rolesRes] = await Promise.all([
        fetch(`${API_BASE}/health`),
        fetch(`${API_BASE}/roles`),
      ])
      if (!healthRes.ok) throw new Error('Health check failed')
      setBackendStatus('online')
      if (rolesRes.ok) {
        const data = await rolesRes.json()
        setRoles(data.roles || {})
        setSampleResume(data.sample_resume || '')
        const firstKey = Object.keys(data.roles || {})[0]
        if (firstKey && !jobDescription) {
          setPresetRole(firstKey)
          setJobDescription(data.roles[firstKey].description)
        }
      }
    } catch {
      setBackendStatus('offline')
    }
  }

  useEffect(() => {
    checkBackend()
  }, [])

  const handlePresetChange = (key) => {
    setPresetRole(key)
    if (key && roles[key]) {
      setJobDescription(roles[key].description)
    } else if (!key) {
      setJobDescription('')
    }
  }

  const handleLoadSample = () => {
    setInputMode('paste')
    setSelectedFile(null)
    setResumeText(sampleResume)
    setError('')
  }

  const handleFilePick = (file) => {
    if (!file) return
    setSelectedFile(file)
    setError('')
  }

  const handleAnalyze = async (e) => {
    e.preventDefault()
    setError('')

    if (inputMode === 'upload' && !selectedFile) {
      setError('Please select a PDF, DOCX, or TXT resume file, or switch to Paste Text.')
      return
    }
    if (inputMode === 'paste' && resumeText.trim().length < 40) {
      setError('Please paste at least 40 characters of resume text.')
      return
    }

    setLoading(true)
    try {
      const formData = new FormData()
      if (inputMode === 'upload' && selectedFile) {
        formData.append('file', selectedFile)
      } else {
        formData.append('resume_text', resumeText)
      }
      formData.append('job_description', jobDescription)
      formData.append('preset_role', presetRole)

      const response = await fetch(`${API_BASE}/analyze`, {
        method: 'POST',
        body: formData,
      })

      const payload = await response.json()
      if (!response.ok) {
        throw new Error(payload.detail || 'Analysis failed.')
      }

      setResult(payload)
      setActiveTab('overview')
    } catch (err) {
      setError(err.message || 'Could not reach the Python NLP backend.')
    } finally {
      setLoading(false)
    }
  }

  const jdMatch = result?.jd_match
  const skillRecs = result?.skill_recommendations || []
  const breakdownItems = result
    ? [
        { label: 'Contact Info', value: result.score_breakdown.contact, max: 15 },
        { label: 'Sections', value: result.score_breakdown.structure, max: 25 },
        { label: 'Tech Skills', value: result.score_breakdown.skills, max: 25 },
        { label: 'Impact & Verbs', value: result.score_breakdown.impact, max: 25 },
        { label: 'JD Alignment', value: result.score_breakdown.alignment, max: 10 },
      ]
    : []

  return (
    <>
      <div className="ambient-bg" aria-hidden="true">
        <div className="orb orb-1" />
        <div className="orb orb-2" />
        <div className="orb orb-3" />
      </div>

      <div className="app-shell">
        <header className="topbar">
          <div className="brand">
            <div className="brand-badge">
              <SparklesIcon size={22} />
            </div>
            <div>
              <h1>ResumeIQ</h1>
              <p>AI Resume Analyzer powered by Python NLP (NLTK + TF-IDF) &amp; React</p>
            </div>
          </div>

          <div className="status-pill">
            <span className={`dot ${backendStatus}`} />
            <span>
              NLP API:{' '}
              {backendStatus === 'online'
                ? 'Connected (FastAPI)'
                : backendStatus === 'checking'
                ? 'Connecting...'
                : 'Offline (Start backend on :8000)'}
            </span>
            {backendStatus === 'offline' && (
              <button type="button" className="btn-ghost" onClick={checkBackend}>
                Retry
              </button>
            )}
          </div>
        </header>

        <main className="workspace-grid">
          {/* Left Control Column */}
          <section className="card">
            <div className="panel-title">
              <span>1. Resume Input</span>
              {sampleResume && (
                <button type="button" className="btn-ghost" onClick={handleLoadSample}>
                  Load Sample
                </button>
              )}
            </div>

            <form onSubmit={handleAnalyze}>
              <div className="segmented">
                <button
                  type="button"
                  className={inputMode === 'upload' ? 'active' : ''}
                  onClick={() => setInputMode('upload')}
                >
                  Upload File
                </button>
                <button
                  type="button"
                  className={inputMode === 'paste' ? 'active' : ''}
                  onClick={() => setInputMode('paste')}
                >
                  Paste Text
                </button>
              </div>

              {inputMode === 'upload' ? (
                <div
                  className={`dropzone ${dragging ? 'dragging' : ''}`}
                  onClick={() => fileInputRef.current?.click()}
                  onDragOver={(e) => {
                    e.preventDefault()
                    setDragging(true)
                  }}
                  onDragLeave={() => setDragging(false)}
                  onDrop={(e) => {
                    e.preventDefault()
                    setDragging(false)
                    handleFilePick(e.dataTransfer.files?.[0])
                  }}
                >
                  <UploadIcon size={28} />
                  <p>Drop your resume here or click to browse</p>
                  <small>Supports PDF, DOCX, and TXT resumes</small>
                  <input
                    ref={fileInputRef}
                    type="file"
                    accept=".pdf,.docx,.txt,.md"
                    hidden
                    onChange={(e) => handleFilePick(e.target.files?.[0])}
                  />
                  {selectedFile && (
                    <div className="file-chip">
                      <FileTextIcon size={14} />
                      <span>{selectedFile.name}</span>
                    </div>
                  )}
                </div>
              ) : (
                <textarea
                  rows={9}
                  placeholder="Paste your full resume text here..."
                  value={resumeText}
                  onChange={(e) => setResumeText(e.target.value)}
                />
              )}

              <label className="field-label" htmlFor="preset-role">
                2. Target Job Role (Optional Preset)
              </label>
              <select
                id="preset-role"
                value={presetRole}
                onChange={(e) => handlePresetChange(e.target.value)}
              >
                <option value="">Custom / No Role Selected</option>
                {Object.entries(roles).map(([key, info]) => (
                  <option key={key} value={key}>
                    {info.title}
                  </option>
                ))}
              </select>

              <label className="field-label" htmlFor="jd-input">
                Target Job Description (TF-IDF + Skill Match)
              </label>
              <textarea
                id="jd-input"
                rows={5}
                placeholder="Paste a job description to compute TF-IDF similarity & required skill recommendations..."
                value={jobDescription}
                onChange={(e) => setJobDescription(e.target.value)}
              />

              {error && <div className="error-banner">{error}</div>}

              <div className="actions-row">
                <button type="submit" className="btn-primary" disabled={loading}>
                  <SparklesIcon size={17} />
                  {loading ? 'Running NLP Pipeline...' : 'Analyze Resume'}
                </button>
              </div>
            </form>
          </section>

          {/* Right Analytics Dashboard */}
          <section className="results-stack">
            {!result ? (
              <div className="card empty-state">
                <TargetIcon size={44} />
                <h2>Ready to Analyze Your Resume</h2>
                <p>
                  Upload a PDF/DOCX/TXT resume or click <strong>Load Sample</strong> on the left to run
                  entity extraction, skill taxonomy matching, ATS scoring, and required skill recommendations.
                </p>
                {sampleResume && (
                  <button type="button" className="btn-ghost" onClick={handleLoadSample}>
                    Try with Sample Resume
                  </button>
                )}
              </div>
            ) : (
              <>
                {/* Score Hero Card */}
                <div className="card hero-metrics">
                  <div className="gauges-pair">
                    <ScoreGauge score={result.ats_score} label="ATS Readiness" />
                    {jdMatch?.has_job_description && (
                      <ScoreGauge score={jdMatch.match_percentage} label="JD Match" />
                    )}
                  </div>

                  <div>
                    <div className="panel-title" style={{ marginBottom: 10 }}>
                      <span>{result.contact.name || result.filename}</span>
                      <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
                        {result.estimated_experience_years !== null && (
                          <span className="chip">~{result.estimated_experience_years} yrs exp</span>
                        )}
                        {jdMatch?.skill_match_percentage !== null && (
                          <span className="chip green">
                            {jdMatch.skill_match_percentage}% JD Skills Covered
                          </span>
                        )}
                      </div>
                    </div>

                    <div className="breakdown-list">
                      {breakdownItems.map((item) => (
                        <div key={item.label} className="breakdown-row">
                          <span style={{ color: 'var(--muted)' }}>{item.label}</span>
                          <div className="bar-track">
                            <div
                              className="bar-fill"
                              style={{ width: `${Math.round((item.value / item.max) * 100)}%` }}
                            />
                          </div>
                          <span style={{ textAlign: 'right', fontWeight: 600 }}>
                            {item.value}/{item.max}
                          </span>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>

                {/* Navigation Tabs */}
                <div className="tabs">
                  {[
                    ['overview', 'Overview & Feedback'],
                    ['recommended', `Required Skills (${skillRecs.length})`],
                    ['skills', `Detected Skills (${result.skills_count})`],
                    ['jd', 'JD Match & Keywords'],
                    ['audit', 'Structure & Preview'],
                  ].map(([id, label]) => (
                    <button
                      key={id}
                      type="button"
                      className={`tab-btn ${activeTab === id ? 'active' : ''}`}
                      onClick={() => setActiveTab(id)}
                    >
                      {label}
                    </button>
                  ))}
                </div>

                {activeTab === 'overview' && (
                  <>
                    <div className="kpi-grid">
                      <div className="kpi-box">
                        <span>Detected Skills</span>
                        <strong>{result.skills_count}</strong>
                      </div>
                      <div className="kpi-box">
                        <span>Skills to Add</span>
                        <strong>{skillRecs.length}</strong>
                      </div>
                      <div className="kpi-box">
                        <span>Quantified Metrics</span>
                        <strong>{result.writing_quality.quantified_metrics_count}</strong>
                      </div>
                      <div className="kpi-box">
                        <span>Action Verbs</span>
                        <strong>{result.writing_quality.action_verbs_count}</strong>
                      </div>
                    </div>

                    {/* Required Skill Recommendations Highlight */}
                    <div className="card">
                      <div className="panel-title">
                        <span>Recommended Required Skills to Add</span>
                        <span style={{ fontSize: '0.8rem', color: 'var(--muted)' }}>
                          {skillRecs.length} tailored suggestions
                        </span>
                      </div>
                      {skillRecs.length === 0 ? (
                        <p style={{ color: 'var(--green)', margin: 0 }}>
                          Awesome — your resume already covers all detected required skills!
                        </p>
                      ) : (
                        <div className="skill-rec-grid">
                          {skillRecs.slice(0, 6).map((item) => (
                            <div key={item.skill} className={`skill-rec-card ${item.priority}`}>
                              <div className="skill-rec-top">
                                <span className="skill-rec-name">{item.skill}</span>
                                <span className={`chip ${item.priority === 'high' ? 'red' : 'amber'}`}>
                                  {item.priority === 'high' ? 'Required' : 'Recommended'}
                                </span>
                              </div>
                              <div className="skill-rec-meta">
                                {item.category} · {item.source}
                              </div>
                              <p className="skill-rec-reason">{item.reason}</p>
                              <p className="skill-rec-tip">
                                <strong>How to add:</strong> {item.how_to_add}
                              </p>
                            </div>
                          ))}
                        </div>
                      )}
                    </div>

                    <div className="card">
                      <div className="panel-title">
                        <span>ATS &amp; Writing Recommendations</span>
                        <span style={{ fontSize: '0.8rem', color: 'var(--muted)' }}>
                          {result.recommendations.length} suggestions
                        </span>
                      </div>
                      {result.recommendations.length === 0 ? (
                        <p style={{ color: 'var(--green)', margin: 0 }}>
                          Great job! No critical ATS issues detected.
                        </p>
                      ) : (
                        <div className="rec-list">
                          {result.recommendations.map((rec, idx) => (
                            <div key={idx} className={`rec-item ${rec.priority}`}>
                              <div className="rec-head">
                                <strong>{rec.title}</strong>
                                <span className="rec-badge">
                                  {rec.priority} · {rec.category}
                                </span>
                              </div>
                              <p>{rec.detail}</p>
                            </div>
                          ))}
                        </div>
                      )}
                    </div>

                    <div className="card">
                      <div className="panel-title">Best-Fit Role Signals</div>
                      <div className="breakdown-list">
                        {result.role_fits.map((rf) => (
                          <div key={rf.role} className="breakdown-row" style={{ gridTemplateColumns: '175px 1fr 56px' }}>
                            <span>{rf.role}</span>
                            <div className="bar-track">
                              <div className="bar-fill" style={{ width: `${rf.fit_score}%` }} />
                            </div>
                            <span style={{ textAlign: 'right', fontWeight: 600 }}>{rf.fit_score}%</span>
                          </div>
                        ))}
                      </div>
                    </div>
                  </>
                )}

                {activeTab === 'recommended' && (
                  <div className="card">
                    <div className="panel-title">
                      <span>Required Skill Recommendations &amp; Action Plan</span>
                      <span style={{ fontSize: '0.8rem', color: 'var(--muted)' }}>
                        Based on JD + top role fit
                      </span>
                    </div>
                    {skillRecs.length === 0 ? (
                      <p style={{ color: 'var(--green)', margin: 0 }}>
                        All required skills from the job description and best-fit role are already present.
                      </p>
                    ) : (
                      <div className="skill-rec-grid">
                        {skillRecs.map((item) => (
                          <div key={item.skill} className={`skill-rec-card ${item.priority}`}>
                            <div className="skill-rec-top">
                              <span className="skill-rec-name">{item.skill}</span>
                              <span className={`chip ${item.priority === 'high' ? 'red' : 'amber'}`}>
                                {item.priority === 'high' ? 'High Priority' : 'Recommended'}
                              </span>
                            </div>
                            <div className="skill-rec-meta">
                              {item.category} · {item.source}
                            </div>
                            <p className="skill-rec-reason">{item.reason}</p>
                            <p className="skill-rec-tip">
                              <strong>Resume Tip:</strong> {item.how_to_add}
                            </p>
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                )}

                {activeTab === 'skills' && (
                  <div className="card">
                    <div className="panel-title">
                      <span>Extracted Skills by Domain</span>
                      <span style={{ fontSize: '0.8rem', color: 'var(--muted)' }}>
                        {result.skills_count} total
                      </span>
                    </div>
                    {Object.keys(result.skills_by_category).length === 0 ? (
                      <p style={{ color: 'var(--muted)' }}>No taxonomy skills detected.</p>
                    ) : (
                      <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
                        {Object.entries(result.skills_by_category).map(([cat, skills]) => (
                          <div key={cat}>
                            <div style={{ fontSize: '0.82rem', color: 'var(--muted)', marginBottom: 8, fontWeight: 600 }}>
                              {cat}
                            </div>
                            <div className="chips">
                              {skills.map((s) => (
                                <span key={s} className="chip">{s}</span>
                              ))}
                            </div>
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                )}

                {activeTab === 'jd' && (
                  <div className="card">
                    <div className="panel-title">
                      <span>Job Description NLP Match (TF-IDF + Skill Overlap)</span>
                    </div>
                    {!jdMatch?.has_job_description ? (
                      <p style={{ color: 'var(--muted)' }}>
                        Select a preset role or paste a job description on the left to see keyword and skill gaps.
                      </p>
                    ) : (
                      <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
                        <div className="kpi-grid">
                          <div className="kpi-box">
                            <span>Overall Match</span>
                            <strong>{jdMatch.match_percentage}%</strong>
                          </div>
                          <div className="kpi-box">
                            <span>TF-IDF Cosine Similarity</span>
                            <strong>{jdMatch.tfidf_similarity}%</strong>
                          </div>
                          <div className="kpi-box">
                            <span>JD Skill Coverage</span>
                            <strong>
                              {jdMatch.skill_match_percentage !== null
                                ? `${jdMatch.skill_match_percentage}%`
                                : 'N/A'}
                            </strong>
                          </div>
                        </div>

                        <div>
                          <div style={{ fontSize: '0.82rem', color: 'var(--muted)', marginBottom: 8, fontWeight: 600 }}>
                            Matched Skills ({jdMatch.matched_skills.length})
                          </div>
                          <div className="chips">
                            {jdMatch.matched_skills.length > 0 ? (
                              jdMatch.matched_skills.map((s) => (
                                <span key={s} className="chip green">{s}</span>
                              ))
                            ) : (
                              <span style={{ color: 'var(--muted)', fontSize: '0.84rem' }}>None matched</span>
                            )}
                          </div>
                        </div>

                        <div>
                          <div style={{ fontSize: '0.82rem', color: 'var(--muted)', marginBottom: 8, fontWeight: 600 }}>
                            Missing Skills from JD ({jdMatch.missing_skills.length})
                          </div>
                          <div className="chips">
                            {jdMatch.missing_skills.length > 0 ? (
                              jdMatch.missing_skills.map((s) => (
                                <span key={s} className="chip red">{s}</span>
                              ))
                            ) : (
                              <span style={{ color: 'var(--green)', fontSize: '0.84rem' }}>All detected JD skills covered!</span>
                            )}
                          </div>
                        </div>

                        <div>
                          <div style={{ fontSize: '0.82rem', color: 'var(--muted)', marginBottom: 8, fontWeight: 600 }}>
                            Missing JD Keywords (Token Analysis)
                          </div>
                          <div className="chips">
                            {jdMatch.missing_keywords.map((kw) => (
                              <span key={kw} className="chip neutral">{kw}</span>
                            ))}
                          </div>
                        </div>
                      </div>
                    )}
                  </div>
                )}

                {activeTab === 'audit' && (
                  <>
                    <div className="card">
                      <div className="panel-title">Extracted Candidate Entities</div>
                      <div className="contact-grid">
                        <div className="contact-item">
                          <small>Name</small>
                          <span>{result.contact.name || 'Not detected'}</span>
                        </div>
                        <div className="contact-item">
                          <small>Email</small>
                          <span>{result.contact.email || 'Not detected'}</span>
                        </div>
                        <div className="contact-item">
                          <small>Phone</small>
                          <span>{result.contact.phone || 'Not detected'}</span>
                        </div>
                        <div className="contact-item">
                          <small>GitHub / LinkedIn</small>
                          <span>{result.contact.github || result.contact.linkedin || 'Not detected'}</span>
                        </div>
                      </div>
                    </div>

                    <div className="card">
                      <div className="panel-title">Resume Section Detection</div>
                      <div className="section-grid">
                        {Object.entries(result.sections).map(([sec, found]) => (
                          <div key={sec} className={`section-pill ${found ? 'ok' : 'miss'}`}>
                            {found ? <CheckCircleIcon /> : <AlertIcon />}
                            <span>{sec}</span>
                          </div>
                        ))}
                      </div>
                    </div>

                    <div className="card">
                      <div className="panel-title">Top NLP Terms &amp; Extracted Text Preview</div>
                      <div className="chips" style={{ marginBottom: 14 }}>
                        {result.top_terms.map((item) => (
                          <span key={item.term} className="chip neutral">
                            {item.term} ({item.count})
                          </span>
                        ))}
                      </div>
                      <div className="preview-box">{result.extracted_text_preview}</div>
                    </div>
                  </>
                )}
              </>
            )}
          </section>
        </main>
      </div>
    </>
  )
}
