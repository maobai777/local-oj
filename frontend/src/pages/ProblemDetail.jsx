import { useState, useEffect } from 'react'
import Editor from '@monaco-editor/react'

const API = '/api'

const LANGUAGES = [
  { id: 'python', name: 'Python' },
  { id: 'cpp', name: 'C++' },
  { id: 'c', name: 'C' },
  { id: 'java', name: 'Java' },
  { id: 'javascript', name: 'JavaScript' },
]

const DEFAULT_CODE = {
  python: '# write your Python solution here\n',
  cpp: '// write your C++ solution here\n#include <iostream>\nusing namespace std;\n\nint main() {\n    \n    return 0;\n}\n',
  c: '// write your C solution here\n#include <stdio.h>\n\nint main() {\n    \n    return 0;\n}\n',
  java: '// write your Java solution here\nimport java.util.Scanner;\n\npublic class Main {\n    public static void main(String[] args) {\n        Scanner sc = new Scanner(System.in);\n        \n    }\n}\n',
  javascript: '// write your JavaScript solution here\n',
}

function verdictToClass(verdict) {
  return `verdict-${verdict.toLowerCase()
    .replace(/[ _]/g, '-')
    .replace('accepted', 'ac')
    .replace('wrong-answer', 'wa')
    .replace('time-limit-exceeded', 'tle')
    .replace('runtime-error', 're')
    .replace('compilation-error', 'ce')}`
}

const VERDICT_ICONS = {
  'Accepted': '✓',
  'Wrong Answer': '✗',
  'Time Limit Exceeded': '⏱',
  'Runtime Error': '↯',
  'Compilation Error': '⚑',
}

function parseDescription(text) {
  if (!text) return ''
  let html = text
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/\n/g, '<br/>')
    .replace(/## (.+)/g, '<h2>$1</h2>')
    .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
    .replace(/^- (.+)/gm, '· $1')
  return html
}

export default function ProblemDetail({ problemId, onBack }) {
  const [problem, setProblem] = useState(null)
  const [loading, setLoading] = useState(true)
  const [language, setLanguage] = useState('python')
  const [code, setCode] = useState('')
  const [judging, setJudging] = useState(false)
  const [result, setResult] = useState(null)
  const [selectedTc, setSelectedTc] = useState(0)

  useEffect(() => {
    setLoading(true)
    setResult(null)
    setProblem(null)
    fetch(`${API}/problems/${problemId}`)
      .then(res => res.json())
      .then(data => {
        setProblem(data)
        setCode(data.templates?.[language] || DEFAULT_CODE[language])
        setLoading(false)
      })
      .catch(() => setLoading(false))
  }, [problemId])

  useEffect(() => {
    if (problem) {
      setCode(problem.templates?.[language] || DEFAULT_CODE[language])
    }
  }, [language, problem])

  const handleSubmit = async () => {
    setJudging(true)
    setResult(null)
    setSelectedTc(0)
    try {
      const res = await fetch(`${API}/judge`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ problem_id: problem.id, language, code }),
      })
      setResult(await res.json())
    } catch (err) {
      setResult({ verdict: 'System Error', error: err.message, total: 0, passed: 0, details: [] })
    }
    setJudging(false)
  }

  if (loading) {
    return <div className="empty-state"><div className="empty-icon">⌛</div><h2>加载中...</h2></div>
  }

  if (!problem) {
    return (
      <div className="empty-state">
        <div className="empty-icon">⊘</div>
        <h2>题目未找到</h2>
        <p><a href="#" onClick={onBack}>← 返回列表</a></p>
      </div>
    )
  }

  const tcDetail = result?.details?.[selectedTc]
  const vClass = result ? verdictToClass(result.verdict) : ''

  return (
    <div className="problem-detail">
      {/* ===== Description Panel ===== */}
      <div className="desc-panel">
        <button className="back-link" onClick={onBack}>
          <span className="arrow">←</span> 返回列表
        </button>

        <h1 className="prob-title">{problem.title}</h1>

        <div className="prob-meta">
          <span className={`diff-badge diff-${problem.difficulty}`}>
            {problem.difficulty}
          </span>
          <span className="sep" />
          <span>{problem.time_limit_ms}ms</span>
          <span className="sep" />
          <span>{problem.memory_limit_mb}MB</span>
        </div>

        <div
          className="desc-content"
          dangerouslySetInnerHTML={{ __html: parseDescription(problem.description) }}
        />

        <div className="desc-section">
          <h3>输入格式</h3>
          <p>{problem.input_format}</p>
        </div>

        <div className="desc-section">
          <h3>输出格式</h3>
          <p>{problem.output_format}</p>
        </div>

        <div className="desc-section">
          <h3>约束条件</h3>
          {problem.constraints.split('\n').map((line, i) => (
            <p key={i} style={{ marginTop: i > 0 ? 2 : 0 }}>{line}</p>
          ))}
        </div>

        <div className="desc-section">
          <h3>样例</h3>
          {problem.samples?.map((s, i) => (
            <div key={i} style={{ marginBottom: 10 }}>
              <div className="io-block">
                <div className="io-header">输入 #{i + 1}</div>
                <div className="io-body">{s.input}</div>
              </div>
              <div className="io-block" style={{ marginTop: 3 }}>
                <div className="io-header">输出 #{i + 1}</div>
                <div className="io-body">{s.output}</div>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* ===== Editor Panel ===== */}
      <div className="editor-panel">
        <div className="editor-toolbar">
          <div className="lang-select-wrap">
            <select value={language} onChange={e => setLanguage(e.target.value)}>
              {LANGUAGES.map(l => (
                <option key={l.id} value={l.id}>{l.name}</option>
              ))}
            </select>
          </div>
          <button
            className="btn-run"
            onClick={handleSubmit}
            disabled={judging}
          >
            {judging ? (
              <>
                <span className="spinner" />
                JUDGING
              </>
            ) : (
              <>
                <span className="run-icon">▶</span>
                RUN
              </>
            )}
          </button>
        </div>
        <div className="editor-wrapper">
          <Editor
            height="100%"
            language={
              language === 'cpp' ? 'cpp' :
              language === 'javascript' ? 'javascript' :
              language === 'c' ? 'c' :
              language === 'java' ? 'java' : 'python'
            }
            value={code}
            onChange={val => setCode(val || '')}
            theme="vs-dark"
            options={{
              fontSize: 14,
              fontFamily: "'JetBrains Mono', 'Cascadia Code', 'Fira Code', 'Consolas', monospace",
              minimap: { enabled: false },
              scrollBeyondLastLine: false,
              automaticLayout: true,
              tabSize: 4,
              lineNumbers: 'on',
              renderLineHighlight: 'line',
              padding: { top: 12 },
            }}
          />
        </div>
      </div>

      {/* ===== Result Panel ===== */}
      <div className="result-panel">
        {!result && !judging && (
          <div className="result-placeholder">
            ▶ 提交代码以查看判题结果
          </div>
        )}

        {judging && (
          <div className="result-placeholder" style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
            <span className="spinner" />
            判题中...
          </div>
        )}

        {result && (
          <>
            <div className="result-header">
              <span className={`result-verdict ${vClass}`}>
                <span className="verdict-icon">
                  {VERDICT_ICONS[result.verdict] || '●'}
                </span>
                {result.verdict}
              </span>
              <span className="result-summary">
                {result.passed}/{result.total} 通过
              </span>
            </div>

            {result.verdict === 'Compilation Error' && result.error && (
              <div className="ce-error-block">{result.error}</div>
            )}

            {result.details?.length > 0 && (
              <div className="tc-strip">
                {result.details.map((tc, i) => (
                  <div
                    key={i}
                    className={`tc-chip ${verdictToClass(tc.verdict)}`}
                    onClick={() => setSelectedTc(i)}
                    title={`Case #${i + 1}: ${tc.verdict} (${tc.runtime_ms}ms)`}
                  >
                    {i + 1}
                  </div>
                ))}
              </div>
            )}

            {tcDetail && (
              <div className="tc-detail">
                <div className="field">
                  <div className="field-label">
                    测试点 #{selectedTc + 1} &nbsp;·&nbsp; {tcDetail.verdict} &nbsp;·&nbsp; {tcDetail.runtime_ms}ms
                  </div>
                </div>
                <div className="field">
                  <div className="field-label">输入</div>
                  <div className="field-value">{tcDetail.input}</div>
                </div>
                <div className="field">
                  <div className="field-label">期望输出</div>
                  <div className="field-value">{tcDetail.expected}</div>
                </div>
                <div className="field">
                  <div className="field-label">实际输出</div>
                  <div className="field-value" style={{
                    color: tcDetail.verdict === 'Accepted' ? 'var(--success)' : 'var(--danger)'
                  }}>
                    {tcDetail.output || '(空)'}
                  </div>
                </div>
                {tcDetail.error && (
                  <div className="field">
                    <div className="field-label">错误信息</div>
                    <div className="field-value" style={{ color: 'var(--danger)' }}>
                      {tcDetail.error}
                    </div>
                  </div>
                )}
              </div>
            )}
          </>
        )}
      </div>
    </div>
  )
}
