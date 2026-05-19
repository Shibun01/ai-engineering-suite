import { useRef, useEffect } from 'react'
import Editor from '@monaco-editor/react'

const LANGUAGE_MAP = {
  py: 'python', js: 'javascript', ts: 'typescript',
  jsx: 'javascript', tsx: 'typescript', java: 'java',
  go: 'go', rs: 'rust', cpp: 'cpp', c: 'c', cs: 'csharp',
}

function detectLanguage(filename) {
  if (!filename) return 'python'
  const ext = filename.split('.').pop()?.toLowerCase()
  return LANGUAGE_MAP[ext] ?? 'plaintext'
}

export default function CodeEditor({ code, onChange, filename, onFilenameChange }) {
  const language = detectLanguage(filename)

  return (
    <div style={{ display: 'flex', flexDirection: 'column', height: '100%' }}>
      <div style={styles.toolbar}>
        <input
          style={styles.filenameInput}
          value={filename ?? ''}
          onChange={(e) => onFilenameChange?.(e.target.value)}
          placeholder="filename.py"
          spellCheck={false}
        />
        <span style={styles.langBadge}>{language}</span>
      </div>
      <div style={{ flex: 1, overflow: 'hidden' }}>
        <Editor
          height="100%"
          language={language}
          value={code}
          onChange={(val) => onChange?.(val ?? '')}
          theme="vs-dark"
          options={{
            fontSize: 14,
            minimap: { enabled: false },
            scrollBeyondLastLine: false,
            wordWrap: 'on',
            lineNumbers: 'on',
            renderLineHighlight: 'line',
            tabSize: 4,
          }}
        />
      </div>
    </div>
  )
}

const styles = {
  toolbar: {
    display: 'flex',
    alignItems: 'center',
    gap: '8px',
    padding: '6px 12px',
    background: '#1e2030',
    borderBottom: '1px solid #2d3148',
  },
  filenameInput: {
    flex: 1,
    background: 'transparent',
    border: 'none',
    color: '#a9b1d6',
    fontSize: '13px',
    fontFamily: 'monospace',
    outline: 'none',
  },
  langBadge: {
    fontSize: '11px',
    background: '#3d59a1',
    color: '#c0caf5',
    padding: '2px 8px',
    borderRadius: '4px',
    fontFamily: 'monospace',
  },
}
