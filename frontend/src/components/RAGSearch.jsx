import { useState } from 'react'
import { searchDocs } from '../api/client'

export default function RAGSearch({ onChunkSelect }) {
  const [query, setQuery] = useState('')
  const [results, setResults] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)

  const collections = ['codebase', 'public_docs', 'wikis', 'github']
  const [selectedCols, setSelectedCols] = useState(new Set(collections))

  function toggleCollection(col) {
    setSelectedCols((prev) => {
      const next = new Set(prev)
      next.has(col) ? next.delete(col) : next.add(col)
      return next
    })
  }

  async function handleSearch(e) {
    e.preventDefault()
    if (!query.trim()) return
    setLoading(true)
    setError(null)
    try {
      const data = await searchDocs(query, [...selectedCols])
      setResults(data)
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div style={styles.container}>
      <form onSubmit={handleSearch} style={styles.form}>
        <input
          style={styles.input}
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Search documentation / codebase…"
        />
        <button style={styles.btn} type="submit" disabled={loading}>
          {loading ? '…' : 'Search'}
        </button>
      </form>

      <div style={styles.collectionRow}>
        {collections.map((col) => (
          <label key={col} style={styles.collLabel}>
            <input
              type="checkbox"
              checked={selectedCols.has(col)}
              onChange={() => toggleCollection(col)}
              style={{ marginRight: '4px' }}
            />
            {col}
          </label>
        ))}
      </div>

      {error && <p style={styles.error}>{error}</p>}

      {results && (
        <div style={styles.results}>
          <p style={styles.meta}>
            {results.chunks.length} chunks · {results.total_tokens} tokens
          </p>
          {results.chunks.map((chunk) => (
            <div
              key={chunk.chunk_id}
              style={styles.chunk}
              onClick={() => onChunkSelect?.(chunk)}
            >
              <div style={styles.chunkHeader}>
                <span style={styles.colBadge}>{chunk.collection}</span>
                <span style={styles.source}>{chunk.source}</span>
                <span style={styles.score}>{(chunk.score * 100).toFixed(0)}%</span>
              </div>
              <p style={styles.content}>{chunk.content.slice(0, 220)}{chunk.content.length > 220 ? '…' : ''}</p>
              <span style={styles.chunkId}>{chunk.chunk_id}</span>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

const styles = {
  container: { display: 'flex', flexDirection: 'column', height: '100%', background: '#1a1d27', overflow: 'hidden' },
  form: { display: 'flex', gap: '6px', padding: '10px' },
  input: {
    flex: 1, background: '#1e2030', border: '1px solid #2d3148', borderRadius: '5px',
    color: '#cdd6f4', padding: '7px 10px', fontSize: '13px', outline: 'none',
  },
  btn: {
    background: '#3d59a1', color: '#c0caf5', border: 'none',
    borderRadius: '5px', padding: '7px 14px', cursor: 'pointer', fontSize: '13px',
  },
  collectionRow: { display: 'flex', gap: '12px', padding: '0 10px 8px', flexWrap: 'wrap' },
  collLabel: { fontSize: '12px', color: '#7a83a6', cursor: 'pointer', display: 'flex', alignItems: 'center' },
  results: { flex: 1, overflowY: 'auto', padding: '0 10px 10px' },
  meta: { fontSize: '11px', color: '#3d59a1', marginBottom: '8px' },
  chunk: {
    background: '#1e2030', border: '1px solid #2d3148', borderRadius: '5px',
    padding: '10px', marginBottom: '8px', cursor: 'pointer',
  },
  chunkHeader: { display: 'flex', alignItems: 'center', gap: '6px', marginBottom: '5px' },
  colBadge: {
    fontSize: '10px', background: '#3d59a122', color: '#7aa2f7',
    padding: '2px 6px', borderRadius: '3px',
  },
  source: { fontSize: '11px', color: '#7a83a6', flex: 1, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' },
  score: { fontSize: '11px', color: '#9ece6a' },
  content: { fontSize: '12px', color: '#a9b1d6', lineHeight: 1.5 },
  chunkId: { fontSize: '10px', color: '#3d4255', fontFamily: 'monospace' },
  error: { color: '#f7768e', fontSize: '12px', padding: '0 10px' },
}
