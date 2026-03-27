import { useMemo, useState } from "react";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:5000";

function scoreTone(score) {
  if (score >= 85) return "good";
  if (score >= 65) return "warn";
  return "bad";
}

function ContactValue({ label, value }) {
  return (
    <div className="contact-item">
      <span>{label}</span>
      <strong className={value ? "contact-yes" : "contact-no"}>{value ? "Detected" : "Missing"}</strong>
    </div>
  );
}

function App() {
  const [resumeFile, setResumeFile] = useState(null);
  const [result, setResult] = useState(null);
  const [activeCategory, setActiveCategory] = useState("parse_rate");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();

    if (!resumeFile) {
      setError("Choose a resume file first.");
      return;
    }

    const formData = new FormData();
    formData.append("resume", resumeFile);

    setLoading(true);
    setError("");

    try {
      const response = await fetch(`${API_BASE_URL}/api/analyze`, {
        method: "POST",
        body: formData,
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.error || "Analysis failed.");
      setResult(data);
      setActiveCategory(data.categories?.[0]?.key || "parse_rate");
    } catch (requestError) {
      setError(requestError.message);
      setResult(null);
    } finally {
      setLoading(false);
    }
  }

  const currentCategory = useMemo(
    () => result?.categories?.find((item) => item.key === activeCategory) || result?.categories?.[0],
    [result, activeCategory]
  );

  return (
    <main className="page-shell app-layout">
      <section className="hero hero-wide">
        <p className="eyebrow">Resume Analyzer</p>
        <h1>ATS score, issue breakdown, and parser visibility from your resume.</h1>
        <p className="hero-copy">
          Upload the resume and check both the ATS analysis and the exact extracted text the backend read from your file.
        </p>
      </section>

      <section className="upload-card">
        <form className="analyzer-form" onSubmit={handleSubmit}>
          <label className="field">
            <span>Resume file</span>
            <input
              type="file"
              accept=".txt,.pdf,.docx"
              onChange={(event) => setResumeFile(event.target.files?.[0] || null)}
            />
          </label>
          <button className="primary-button" type="submit" disabled={loading}>
            {loading ? "Analyzing..." : "Analyze Resume"}
          </button>
        </form>
        {error ? <p className="error-banner">{error}</p> : null}
      </section>

      {result ? (
        <section className="dashboard-layout">
          <aside className="sidebar-panel">
            <div className="overall-box">
              <p className="sidebar-label">Your Score</p>
              <div className={`overall-score ${scoreTone(result.ats_score)}`}>{result.ats_score}/100</div>
              <div className="issue-count">{result.total_issues} issues</div>
            </div>

            <div className="panel-card contact-panel">
              <h3>Contacts Detected</h3>
              <div className="contact-list">
                <ContactValue label="Email" value={result.contacts_detected?.has_email} />
                <ContactValue label="Phone" value={result.contacts_detected?.has_phone} />
                <ContactValue label="LinkedIn" value={result.contacts_detected?.has_linkedin} />
                <ContactValue label="GitHub" value={result.contacts_detected?.has_github} />
                <ContactValue label="Portfolio" value={result.contacts_detected?.has_portfolio} />
              </div>
            </div>

            <div className="category-list">
              {result.categories.map((category) => (
                <button
                  key={category.key}
                  type="button"
                  className={`category-row ${activeCategory === category.key ? "active" : ""}`}
                  onClick={() => setActiveCategory(category.key)}
                >
                  <span className="category-name">{category.label}</span>
                  <span className={`category-badge ${scoreTone(category.score)}`}>{category.score}%</span>
                  <span className="category-issues">
                    {category.issue_count === 0 ? "No issues" : `${category.issue_count} issue${category.issue_count > 1 ? "s" : ""}`}
                  </span>
                </button>
              ))}
            </div>
          </aside>

          <section className="content-panel">
            {currentCategory ? (
              <div className="detail-card">
                <div className="detail-header">
                  <div>
                    <p className="section-tag">Content</p>
                    <h2>{currentCategory.label}</h2>
                  </div>
                  <span className="pill">{currentCategory.issue_count} issues found</span>
                </div>
                <p className="detail-copy">{currentCategory.explanation}</p>
                <div className="progress-shell">
                  <div className="progress-track">
                    <div className={`progress-fill ${scoreTone(currentCategory.score)}`} style={{ width: `${currentCategory.score}%` }} />
                  </div>
                  <div className="progress-caption">{currentCategory.score}%</div>
                </div>
                <div className="detail-grid">
                  <div className="panel-card">
                    <h3>Highlights</h3>
                    <ul>
                      {currentCategory.highlights.length ? currentCategory.highlights.map((item) => <li key={item}>{item}</li>) : <li>No strong highlights detected here yet.</li>}
                    </ul>
                  </div>
                  <div className="panel-card">
                    <h3>Issues</h3>
                    <ul>
                      {currentCategory.issues.length ? currentCategory.issues.map((item) => <li key={item}>{item}</li>) : <li>No issues found in this category.</li>}
                    </ul>
                  </div>
                </div>
              </div>
            ) : null}

            <div className="result-grid wide-grid">
              <div className="panel-card">
                <h3>Recommended Jobs</h3>
                <ul className="job-list">
                  {result.recommended_roles.map((role) => (
                    <li key={role.role}>
                      <strong>{role.role}</strong> ({role.match_score}%)
                      <div>Matched skills: {role.matched_skills.join(", ") || "None"}</div>
                    </li>
                  ))}
                </ul>
              </div>
              <div className="panel-card">
                <h3>Recommended Changes</h3>
                <ul>
                  {result.recommended_changes.map((item) => <li key={item}>{item}</li>)}
                </ul>
              </div>
              <div className="panel-card">
                <h3>Detected Skills</h3>
                <ul>
                  {result.detected_skills.map((item) => <li key={item}>{item}</li>)}
                </ul>
              </div>
            </div>

            <div className="preview-panel">
              <h2>Summary</h2>
              <p>{result.summary}</p>
            </div>

            <div className="preview-panel extracted-panel">
              <h2>Extracted Text</h2>
              <p>{result.extracted_text || result.resume_preview}</p>
            </div>
          </section>
        </section>
      ) : null}
    </main>
  );
}

export default App;

