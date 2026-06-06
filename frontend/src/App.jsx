import { useState } from 'react'
import './App.css'
import ProblemList from './pages/ProblemList'
import ProblemDetail from './pages/ProblemDetail'

function App() {
  const [selectedId, setSelectedId] = useState(null)

  const handleBack = () => setSelectedId(null)

  return (
    <div className="app-container">
      <header className="header">
        <div className="header-logo" onClick={handleBack}>
          <span className="mark">◈ JUDGE</span>
          <span className="divider" />
          <span className="subtitle">local</span>
        </div>
        <div className="header-status">
          <span className="dot" />
          <span>ONLINE</span>
        </div>
      </header>

      {selectedId ? (
        <ProblemDetail problemId={selectedId} onBack={handleBack} />
      ) : (
        <ProblemList onSelect={setSelectedId} />
      )}
    </div>
  )
}

export default App
