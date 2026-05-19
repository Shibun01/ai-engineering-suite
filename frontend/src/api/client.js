import axios from 'axios'

const BASE = import.meta.env.VITE_API_BASE_URL || ''

const api = axios.create({ baseURL: BASE })

/**
 * Analyse code — returns the full AnalysisResponse.
 * @param {object} payload  { code, language, analysis_types, filename? }
 */
export async function analyzeCode(payload) {
  const { data } = await api.post('/analyze', payload)
  return data
}

/**
 * Analyse code via SSE stream.
 * Calls onChunk(key, result) for each analysis type as it arrives.
 * Calls onDone() when complete.
 */
export function analyzeCodeStream(payload, onChunk, onDone, onError) {
  const controller = new AbortController()

  fetch(`${BASE}/analyze/stream`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
    signal: controller.signal,
  })
    .then(async (res) => {
      const reader = res.body.getReader()
      const decoder = new TextDecoder()
      let buffer = ''

      while (true) {
        const { done, value } = await reader.read()
        if (done) break
        buffer += decoder.decode(value, { stream: true })
        const events = buffer.split('\n\n')
        buffer = events.pop() ?? ''
        for (const event of events) {
          const line = event.replace(/^data: /, '').trim()
          if (line === '[DONE]') { onDone?.(); return }
          if (line) {
            try { onChunk(JSON.parse(line)) } catch { /* skip malformed */ }
          }
        }
      }
      onDone?.()
    })
    .catch((err) => {
      if (err.name !== 'AbortError') onError?.(err)
    })

  return () => controller.abort()
}

/**
 * Upload code files for indexing.
 * @param {FileList|File[]} files
 * @param {string} collectionKey
 */
export async function ingestFiles(files, collectionKey = 'codebase') {
  const form = new FormData()
  for (const f of files) form.append('files', f)
  form.append('collection_key', collectionKey)
  const { data } = await api.post('/ingest/files', form)
  return data
}

/**
 * Ingest a documentation URL.
 */
export async function ingestUrl(url, collectionKey = 'public_docs') {
  const { data } = await api.post('/ingest/url', {
    collection_key: collectionKey,
    source_type: 'url',
    source_ref: url,
  })
  return data
}

/**
 * RAG documentation search.
 */
export async function searchDocs(query, collectionKeys) {
  const { data } = await api.post('/search', {
    query,
    collection_keys: collectionKeys,
  })
  return data
}
