
import { useEffect, useState } from 'react'
import './App.css'

function App() {
  const [fileName, setFileName] = useState('example.py')
  const [sourceText, setSourceText] = useState('')
  const [review, setReview] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [reviewHistory, setReviewHistory] = useState([])
  const [historyLoading, setHistoryLoading] = useState(false)
  const [selectedHistoryReview, setSelectedHistoryReview] = useState(null)

  const [selectedSource, setSelectedSource] = useState(null);
  const [sourceLoading, setSourceLoading] = useState(false);
  const [sourceError, setSourceError] = useState('');

  const [olderReviewId, setOlderReviewId] = useState('');
  const [newerReviewId, setNewerReviewId] = useState('');
  const [comparison, setComparison] = useState(null);
  const [comparisonLoading, setComparisonLoading] = useState(false);
  const [comparisonError, setComparisonError] = useState('');

  async function loadReviewHistory() {
    setHistoryLoading(true)
  
    try {
      const response = await fetch('http://127.0.0.1:8000/reviews')
  
      if (!response.ok) {
        throw new Error('Failed to load review history')
      }
  
      const data = await response.json()
      setReviewHistory(data)
    } catch (err) {
      console.error(err.message)
    } finally {
      setHistoryLoading(false)
    }
  }


const loadReviewSource = async (reviewId) => {
  setSelectedSource(null);
  setSourceError('');
  setSourceLoading(true);

  try {
    const response = await fetch(
      `http://127.0.0.1:8000/reviews/${reviewId}/source`
    );

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || 'Failed to load source code');
    }

    setSelectedSource(data);
  } catch (err) {
    setSourceError(err.message);
  } finally {
    setSourceLoading(false);
  }
};

async function handleCompareReviews() {
  setComparisonLoading(true);
  setComparisonError('');
  setComparison(null);

  try {
    const response = await fetch(
      `http://127.0.0.1:8000/reviews/${newerReviewId}/compare/${olderReviewId}`
    );

    const data = await response.json();

    if (!response.ok) {
      throw new Error(data.detail || 'Failed to compare reviews');
    }

    setComparison(data);
  } catch (err) {
    setComparisonError(err.message);
  } finally {
    setComparisonLoading(false);
  }
}


  useEffect(() => {
    loadReviewHistory()
  }, [])

  async function handleReview() {
    setLoading(true)
    setError('')
    setReview(null)

    try {
      const response = await fetch('http://127.0.0.1:8000/review', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          file_name: fileName,
          source_text: sourceText,
        }),
      })

      if (!response.ok) {
        const errorData = await response.json()
        throw new Error(errorData.detail || 'Review request failed')
      }

      const data = await response.json()
      setReview(data)
      await loadReviewHistory()
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="app">
      <header className="header">
        <div>
          <h1>Developer Assistant</h1>
          <p>AI-powered code review</p>
        </div>
        <span className="status">● AI Reviewer</span>
      </header>

      <section className="editor-section">
        <h2>Review your code</h2>
        <p className="description">
          Submit your source code to identify potential issues and
          receive actionable feedback.
        </p>

        <label htmlFor="fileName">File name</label>
        <input
          id="fileName"
          type="text"
          value={fileName}
          onChange={(event) => setFileName(event.target.value)}
          placeholder="example.py"
        />

        <label htmlFor="sourceText">Source code</label>
        <textarea
          id="sourceText"
          value={sourceText}
          onChange={(event) => setSourceText(event.target.value)}
          placeholder="Paste your source code here..."
          rows={14}
          spellCheck={false}
        />

        <button
          onClick={handleReview}
          disabled={loading || !fileName.trim() || !sourceText.trim()}
        >
          {loading ? 'Reviewing...' : 'Review Code'}
        </button>
        <section className="comparison-section">
          <h2>Compare Reviews</h2>

          <p className="description">
            Compare two code reviews to identify resolved, new, and unchanged issues.
          </p>

          <div className="comparison-selectors">
            <div>
              <label htmlFor="olderReview">Older Review</label>
              <select
                id="olderReview"
                value={olderReviewId}
                onChange={(event) => setOlderReviewId(event.target.value)}
              >
                <option value="">Select older review</option>

                {reviewHistory.map((item) => (
                  <option key={item.id} value={item.id}>
                    #{item.id} - {item.file_name}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label htmlFor="newerReview">Newer Review</label>
              <select
                id="newerReview"
                value={newerReviewId}
                onChange={(event) => setNewerReviewId(event.target.value)}
              >
                <option value="">Select newer review</option>

                {reviewHistory.map((item) => (
                  <option key={item.id} value={item.id}>
                    #{item.id} - {item.file_name}
                  </option>
                ))}
              </select>
            </div>
          </div>

          <button
            onClick={handleCompareReviews}
            disabled={
              !olderReviewId ||
              !newerReviewId ||
              olderReviewId === newerReviewId ||
              comparisonLoading
            }
          >
            {comparisonLoading ? 'Comparing...' : 'Compare Reviews'}
          </button>
        </section>
        {comparisonError && (
        <section className="result-section error">
          <h2>Comparison Failed</h2>
          <p>{comparisonError}</p>
        </section>
      )}

      {comparison && (
        <section className="result-section">
          <h2>Comparison Results</h2>

          <p className="description">
            Comparing Review #{comparison.older_review_id} with
            Review #{comparison.newer_review_id}
          </p>

          <div className="comparison-summary">
            <div>
              <h3>{comparison.resolved_count}</h3>
              <p>Resolved</p>
            </div>

            <div>
              <h3>{comparison.new_count}</h3>
              <p>New</p>
            </div>

            <div>
              <h3>{comparison.unchanged_count}</h3>
              <p>Unchanged</p>
            </div>
          </div>

          {comparison.findings.length === 0 ? (
            <p>No findings were identified in either review.</p>
          ) : (
            comparison.findings.map((finding) => (
              <article className="finding" key={finding.finding_id}>
                <div className="finding-header">
                  <h3>{finding.finding_id}</h3>

                  <span className={`comparison-status ${finding.status}`}>
                    {finding.status}
                  </span>
                </div>

                <p><strong>Category:</strong> {finding.category}</p>
                <p><strong>Severity:</strong> {finding.severity}</p>
                <p><strong>Issue:</strong> {finding.claim}</p>
                <p>{finding.explanation}</p>

                <pre><code>{finding.evidence}</code></pre>
              </article>
            ))
          )}
        </section>
      )}
        <section className="history-section">
          <h2>Review History</h2>

          {historyLoading ? (
            <p>Loading review history...</p>
          ) : reviewHistory.length === 0 ? (
            <p>No previous reviews yet.</p>
          ) : (
            <table>
              <thead>
                <tr>
                  <th>File Name</th>
                  <th>Date</th>
                  <th>Assessment</th>
                  <th>Findings</th>
                </tr>
              </thead>

              <tbody>
                {reviewHistory.map((item) => (
                  <tr 
                    key={item.id}
                    onClick={() => {
                      setSelectedHistoryReview(item);
                      loadReviewSource(item.id);
                    }}
                    className={`history-row ${
                      selectedHistoryReview?.id === item.id ? 'selected' : ''
                    }`}>
                    <td>{item.file_name}</td>
                    <td>{new Date(item.created_at).toLocaleString()}</td>
                    <td>{item.overall_assessment}</td>
                    <td>{item.findings.length}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
          {selectedHistoryReview && (
            <section className="result-section">
              <h2>Previous Review: {selectedHistoryReview.file_name}</h2>

              <p className="assessment">
                {selectedHistoryReview.overall_assessment}
              </p>

              <p className="finding-count">
                {selectedHistoryReview.findings.length} finding(s) identified
              </p>

              {selectedHistoryReview.findings.length === 0 ? (
                <p>No findings were identified in this review.</p>
              ) : (
                selectedHistoryReview.findings.map((finding) => (
                  <article className="finding" key={finding.id}>
                    <div className="finding-header">
                      <h3>{finding.finding_id}</h3>
                      <span className={`severity ${finding.severity}`}>
                        {finding.severity}
                      </span>
                    </div>

                    <p><strong>Category:</strong> {finding.category}</p>
                    <p><strong>Issue:</strong> {finding.claim}</p>
                    <p>{finding.explanation}</p>

                    <pre><code>{finding.evidence}</code></pre>
                  </article>
                ))
              )}
              {sourceLoading && <p>Loading original source code...</p>}

              {sourceError && (
                <p className="source-error">
                  {sourceError.includes('Source code is not available') ||
                  sourceError.includes('Stored source file was not found')
                    ? 'Original source code is unavailable for this review.'
                    : sourceError}
                </p>
              )}

              {selectedSource?.review_id === selectedHistoryReview.id && (
                <div className="source-code">
                  <h3>Original Source Code</h3>
                  <pre>
                    <code>{selectedSource.source_text}</code>
                  </pre>
                </div>
              )}
            </section>
          )}

        </section>

      </section>

      {error && (
        <section className="result-section error">
          <h2>Something went wrong</h2>
          <p>{error}</p>
        </section>
      )}

      {review && (
        <section className="result-section">
          <h2>Review Results</h2>
          <p className="assessment">{review.overall_assessment}</p>

          <p className="finding-count">
            {review.findings.length} finding(s) identified
          </p>

          {review.findings.map((finding, index) => (
            <article className="finding" key={finding.id || index}>
              <div className="finding-header">
                <h3>{finding.id}</h3>
                <span className={`severity ${finding.severity}`}>
                  {finding.severity}
                </span>
              </div>

              <p><strong>Category:</strong> {finding.category}</p>
              <p><strong>Issue:</strong> {finding.claim}</p>
              <p>{finding.explanation}</p>

              <pre><code>{finding.evidence}</code></pre>
            </article>
          ))}
        </section>
      )}
    </main>
  )
}

export default App
