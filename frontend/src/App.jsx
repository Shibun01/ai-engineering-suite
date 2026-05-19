import { useState } from 'react'
import CodeEditor from './components/CodeEditor'
import AnalysisPanel from './components/AnalysisPanel'
import RAGSearch from './components/RAGSearch'
import UploadZone from './components/UploadZone'
import { analyzeCodeStream } from './api/client'

const ANALYSIS_TYPES = ['bug', 'quality', 'security', 'docs']

const SAMPLE_CODE = `def divide(a, b):
    result = a / b  # BUG: no zero-division guard
    return result

def get_user(users, id):
    user = users[id]  # BUG: no bounds / key check
    password = "admin123"  # SECRET: hardcoded credential
    return user
`

export default function App() {
  const [code, setCode] = useState(SAMPLE_CODE)
  const [filename, setFilename] = useState('example.py')
  const [results, setResults] = useState(null)
  const [loading, setLoading] = useState(false)
  const [rightPanel, setRightPanel] = useState('analysis') // 'analysis' | 'search' | 'upload'
  const [selectedTypes, setSelectedTypes] = useState(new Set(ANALYSIS_TYPES))

  function toggleType(t) {
    setSelectedTypes((prev) => {
      const next = new Set(prev)
      next.has(t) ? next.delete(t) : next.add(t)
      return next
    })
  }

  function handleAnalyze() {
    if (!code.trim() || loading) return
    setLoading(true)
    setResults({})
    setRightPanel('analysis')

    const lang = filename.split('.').pop()?.toLowerCase() ?? 'python'
    const langMap = { py: 'python', js: 'javascript', ts: 'typescript' }

    const cancelStream = analyzeCodeStream(
      {
        code,
        language: langMap[lang] ?? lang,
        analysis_types: [...selectedTypes],
        filename,
      },
      (chunk) => {
        setResults((prev) => ({ ...(prev ?? {}), ...chunk }))
      },
      () => setLoading(false),
      (err) => {
        console.error('Stream error:', err)
        setLoading(false)
      }
    )
  }

  const language = (() => {
    const ext = filename.split('.').pop()?.toLowerCase()
    const map = { py: 'python', js: 'javascript', ts: 'typescript', jsx: 'javascript', tsx: 'typescript' }
    return map[ext] ?? ext ?? 'python'
  })()

  return (
    <div style={styles.root}>
      {/* Header */}
      <header style={styles.header}>
        <span style={styles.logo}>AI Code Analyzer</span>
        <div style={styles.typeToggles}>
          {ANALYSIS_TYPES.map((t) => (
            <label key={t} style={styles.typeLabel}>
              <input
                type="checkbox"
                checked={selectedTypes.has(t)}
                onChange={() => toggleType(t)}
                style={{ marginRight: '4px' }}
              />
              {t}
            </label>
          ))}
        </div>
        <button
          style={{ ...styles.analyzeBtn, ...(loading ? styles.analyzeBtnDisabled : {}) }}
          onClick={handleAnalyze}
          disabled={loading}
        >
          {loading ? 'Analysing…' : 'Analyze'}
        </button>
      </header>

      {/* Main layout */}
      <div style={styles.main}>
        {/* Left: code editor */}
        <div style={styles.editorPane}>
          <CodeEditor
            code={code}
            onChange={setCode}
            filename={filename}
            onFilenameChange={setFilename}
          />
        </div>

        {/* Right: tabbed results / search / upload */}
        <div style={styles.rightPane}>
          <div style={styles.rightTabBar}>
            {[
              { key: 'analysis', label: 'Results' },
              { key: 'search', label: 'RAG Search' },
              { key: 'upload', label: 'Ingest' },
            ].map((t) => (
              <button
                key={t.key}
                style={{ ...styles.rightTab, ...(rightPanel === t.key ? styles.rightTabActive : {}) }}
                onClick={() => setRightPanel(t.key)}
              >
                {t.label}
              </button>
            ))}
          </div>

          <div style={styles.rightContent}>
            {rightPanel === 'analysis' && (
              <AnalysisPanel results={results} loading={loading} />
            )}
            {rightPanel === 'search' && <RAGSearch />}
            {rightPanel === 'upload' && <UploadZone />}
          </div>
        </div>
      </div>
    </div>
  )
}

const styles = {
  root: { display: 'flex', flexDirection: 'column', height: '100vh', background: '#0f1117' },
  header: {
    display: 'flex', alignItems: 'center', gap: '16px',
    padding: '10px 20px', background: '#1e2030',
    borderBottom: '1px solid #2d3148', flexShrink: 0,
  },
  logo: { fontSize: '15px', fontWeight: 700, color: '#7aa2f7', letterSpacing: '0.5px' },
  typeToggles: { display: 'flex', gap: '12px', marginLeft: '16px' },
  typeLabel: {
    fontSize: '12px', color: '#7a83a6', cursor: 'pointer',
    display: 'flex', alignItems: 'center', textTransform: 'capitalize',
  },
  analyzeBtn: {
    marginLeft: 'auto', background: '#7aa2f7', color: '#1a1d27',
    border: 'none', borderRadius: '6px', padding: '8px 22px',
    fontWeight: 700, fontSize: '13px', cursor: 'pointer',
  },
  analyzeBtnDisabled: { background: '#3d59a1', color: '#7a83a6', cursor: 'not-allowed' },
  main: { display: 'flex', flex: 1, overflow: 'hidden' },
  editorPane: { flex: 1, borderRight: '1px solid #2d3148', overflow: 'hidden' },
  rightPane: { width: '440px', display: 'flex', flexDirection: 'column', overflow: 'hidden' },
  rightTabBar: { display: 'flex', background: '#1e2030', borderBottom: '1px solid #2d3148', flexShrink: 0 },
  rightTab: {
    padding: '9px 16px', background: 'none', border: 'none',
    color: '#7a83a6', cursor: 'pointer', fontSize: '13px',
  },
  rightTabActive: { color: '#c0caf5', borderBottom: '2px solid #7aa2f7' },
  rightContent: { flex: 1, overflow: 'hidden' },
}
