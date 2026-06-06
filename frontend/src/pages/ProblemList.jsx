import { useState, useEffect } from 'react'

const API = '/api'

const LANGS = ['C', 'C++', 'Java', 'Python', 'JS']

export default function ProblemList({ onSelect }) {
  const [problems, setProblems] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    fetch(`${API}/problems`)
      .then(res => res.json())
      .then(data => {
        setProblems(data)
        setLoading(false)
      })
      .catch(err => {
        setError(err.message)
        setLoading(false)
      })
  }, [])

  if (loading) {
    return (
      <div className="empty-state">
        <div className="empty-icon">⌛</div>
        <h2>Loading problems...</h2>
      </div>
    )
  }

  if (error) {
    return (
      <div className="empty-state">
        <div className="empty-icon">⚠</div>
        <h2>Connection Failed</h2>
        <p>Make sure the backend is running:<br /><code>python backend/main.py</code></p>
      </div>
    )
  }

  return (
    <div>
      <div className="list-page-header">
        <h2>Problems</h2>
        <span className="count">{problems.length} total</span>
      </div>

      <div className="problem-list">
        {problems.map(p => (
          <div
            key={p.id}
            className="problem-card"
            onClick={() => onSelect(p.id)}
          >
            <span className="card-number">#{p.display_id || p.id}</span>
            <div className="card-body">
              <div className="card-title">{p.title}</div>
              <div className="card-langs">
                {LANGS.map(l => <span key={l}>{l}</span>)}
              </div>
            </div>
            <span className={`diff-badge diff-${p.difficulty}`}>
              {p.difficulty}
            </span>
          </div>
        ))}
      </div>

      {problems.length === 0 && (
        <div className="empty-state">
          <div className="empty-icon">📁</div>
          <h2>No Problems</h2>
          <p>Add problems to the problems/ directory to get started.</p>
        </div>
      )}
    </div>
  )
}
