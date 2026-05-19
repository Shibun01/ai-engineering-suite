import { useCallback, useState } from 'react'
import { useDropzone } from 'react-dropzone'
import { ingestFiles, ingestUrl } from '../api/client'

export default function UploadZone({ onIngestComplete }) {
  const [status, setStatus] = useState(null) // { loading, message, error }
  const [urlInput, setUrlInput] = useState('')
  const [activeTab, setActiveTab] = useState('file') // 'file' | 'url'

  const onDrop = useCallback(async (acceptedFiles) => {
    if (!acceptedFiles.length) return
    setStatus({ loading: true, message: `Uploading ${acceptedFiles.length} file(s)…` })
    try {
      const result = await ingestFiles(acceptedFiles, 'codebase')
      setStatus({ loading: false, message: result.message })
      onIngestComplete?.(result)
    } catch (err) {
      setStatus({ loading: false, error: err.message })
    }
  }, [onIngestComplete])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    multiple: true,
    accept: {
      'text/plain': ['.py', '.js', '.ts', '.jsx', '.tsx', '.java', '.go', '.rs', '.cpp', '.c', '.h', '.cs', '.rb', '.php'],
    },
  })

  async function handleUrlIngest(e) {
    e.preventDefault()
    if (!urlInput.trim()) return
    setStatus({ loading: true, message: `Crawling ${urlInput}…` })
    try {
      const result = await ingestUrl(urlInput, 'public_docs')
      setStatus({ loading: false, message: result.message })
      onIngestComplete?.(result)
      setUrlInput('')
    } catch (err) {
      setStatus({ loading: false, error: err.message })
    }
  }

  return (
    <div style={styles.container}>
      <div style={styles.tabRow}>
        {['file', 'url'].map((t) => (
          <button
            key={t}
            style={{ ...styles.tabBtn, ...(activeTab === t ? styles.tabActive : {}) }}
            onClick={() => setActiveTab(t)}
          >
            {t === 'file' ? 'Upload Files' : 'Index URL'}
          </button>
        ))}
      </div>

      {activeTab === 'file' && (
        <div
          {...getRootProps()}
          style={{ ...styles.dropzone, ...(isDragActive ? styles.dropzoneActive : {}) }}
        >
          <input {...getInputProps()} />
          <p style={styles.dropText}>
            {isDragActive ? 'Drop files here…' : 'Drag & drop code files, or click to browse'}
          </p>
          <p style={styles.dropHint}>.py .js .ts .java .go .rs .cpp and more</p>
        </div>
      )}

      {activeTab === 'url' && (
        <form onSubmit={handleUrlIngest} style={styles.urlForm}>
          <input
            style={styles.urlInput}
            value={urlInput}
            onChange={(e) => setUrlInput(e.target.value)}
            placeholder="https://docs.example.com/..."
          />
          <button style={styles.urlBtn} type="submit" disabled={status?.loading}>
            Index
          </button>
        </form>
      )}

      {status && (
        <div style={status.error ? styles.statusError : styles.statusOk}>
          {status.loading ? '…' : ''}{status.error ?? status.message}
        </div>
      )}
    </div>
  )
}

const styles = {
  container: { padding: '10px' },
  tabRow: { display: 'flex', gap: '6px', marginBottom: '10px' },
  tabBtn: {
    background: 'none', border: '1px solid #2d3148', borderRadius: '4px',
    color: '#7a83a6', cursor: 'pointer', padding: '5px 12px', fontSize: '12px',
  },
  tabActive: { background: '#3d59a122', color: '#7aa2f7', borderColor: '#3d59a1' },
  dropzone: {
    border: '2px dashed #2d3148', borderRadius: '8px',
    padding: '28px 20px', textAlign: 'center', cursor: 'pointer',
    transition: 'border-color 0.2s',
  },
  dropzoneActive: { borderColor: '#7aa2f7', background: '#3d59a111' },
  dropText: { color: '#a9b1d6', fontSize: '13px', marginBottom: '6px' },
  dropHint: { color: '#4a5280', fontSize: '11px', fontFamily: 'monospace' },
  urlForm: { display: 'flex', gap: '6px' },
  urlInput: {
    flex: 1, background: '#1e2030', border: '1px solid #2d3148',
    borderRadius: '5px', color: '#cdd6f4', padding: '7px 10px', fontSize: '13px', outline: 'none',
  },
  urlBtn: {
    background: '#3d59a1', color: '#c0caf5', border: 'none',
    borderRadius: '5px', padding: '7px 14px', cursor: 'pointer', fontSize: '13px',
  },
  statusOk: { marginTop: '8px', fontSize: '12px', color: '#9ece6a' },
  statusError: { marginTop: '8px', fontSize: '12px', color: '#f7768e' },
}
