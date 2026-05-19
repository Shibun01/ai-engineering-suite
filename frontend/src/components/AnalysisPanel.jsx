import { useState } from 'react'

const TABS = [
  { key: 'bugs', label: 'Bugs' },
  { key: 'quality', label: 'Quality' },
  { key: 'security', label: 'Security' },
  { key: 'docs', label: 'Docs' },
]

const SEVERITY_COLOR = {
  critical: '#f7768e',
  high: '#ff9e64',
  medium: '#e0af68',
  low: '#9ece6a',
  info: '#7dcfff',
}

function SeverityBadge({ severity }) {
  return (
    <span style={{
      fontSize: '11px',
      fontWeight: 700,
      padding: '2px 7px',
      borderRadius: '4px',
      background: SEVERITY_COLOR[severity] + '22',
      color: SEVERITY_COLOR[severity] ?? '#ccc',
      textTransform: 'uppercase',
    }}>
      {severity}
    </span>
  )
}

function LowConfidenceWarning() {
  return (
    <div style={styles.warning}>
      ⚠ Low confidence — results are indicative only. Manual review recommended.
    </div>
  )
}

function BugTab({ result }) {
  if (!result) return <Empty />
  return (
    <div>
      {result.low_confidence_warning && <LowConfidenceWarning />}
      <ConfidenceBar value={result.confidence} />
      {result.findings.length === 0
        ? <p style={styles.noFindings}>No bugs detected.</p>
        : result.findings.map((f, i) => (
          <div key={i} style={styles.card}>
            <div style={styles.cardHeader}>
              <SeverityBadge severity={f.severity} />
              <span style={styles.bugType}>{f.bug_type}</span>
              {f.line != null && <span style={styles.lineRef}>line {f.line}</span>}
            </div>
            <p style={styles.message}>{f.message}</p>
            {f.fix && (
              <pre style={styles.fixBlock}>{f.fix}</pre>
            )}
            <span style={styles.citation}>source: {f.source_chunk_id}</span>
          </div>
        ))
      }
    </div>
  )
}

function QualityTab({ result }) {
  if (!result) return <Empty />
  return (
    <div>
      {result.low_confidence_warning && <LowConfidenceWarning />}
      <ConfidenceBar value={result.confidence} />
      <div style={styles.scoreGrid}>
        {Object.entries(result.score ?? {}).map(([k, v]) => (
          <div key={k} style={styles.scoreCard}>
            <div style={styles.scoreValue}>{Number(v).toFixed(1)}</div>
            <div style={styles.scoreLabel}>{k}</div>
          </div>
        ))}
      </div>
      {result.issues?.map((issue, i) => (
        <div key={i} style={styles.card}>
          <div style={styles.cardHeader}>
            <SeverityBadge severity={issue.severity} />
            <span style={styles.bugType}>{issue.rule}</span>
          </div>
          <p style={styles.message}>{issue.message}</p>
          <span style={styles.citation}>source: {issue.source_chunk_id}</span>
        </div>
      ))}
    </div>
  )
}

function SecurityTab({ result }) {
  if (!result) return <Empty />
  return (
    <div>
      {result.low_confidence_warning && <LowConfidenceWarning />}
      <ConfidenceBar value={result.confidence} />
      {result.secrets_detected?.length > 0 && (
        <div style={{ ...styles.warning, color: '#f7768e' }}>
          Secrets detected (pre-scan): {result.secrets_detected.join(', ')}
        </div>
      )}
      {result.findings.length === 0
        ? <p style={styles.noFindings}>No security issues detected.</p>
        : result.findings.map((f, i) => (
          <div key={i} style={styles.card}>
            <div style={styles.cardHeader}>
              <SeverityBadge severity={f.severity} />
              <span style={styles.bugType}>{f.owasp_category}</span>
              {f.line != null && <span style={styles.lineRef}>line {f.line}</span>}
            </div>
            <p style={styles.message}>{f.message}</p>
            <p style={{ ...styles.message, color: '#9ece6a' }}>→ {f.recommendation}</p>
            <span style={styles.citation}>source: {f.source_chunk_id}</span>
          </div>
        ))
      }
    </div>
  )
}

function DocsTab({ result }) {
  if (!result) return <Empty />
  return (
    <div>
      {result.low_confidence_warning && <LowConfidenceWarning />}
      <ConfidenceBar value={result.confidence} />
      {result.result && (
        <>
          <h4 style={styles.sectionTitle}>Docstring</h4>
          <pre style={styles.fixBlock}>{result.result.docstring}</pre>
          <h4 style={styles.sectionTitle}>README Section</h4>
          <pre style={styles.fixBlock}>{result.result.readme_section}</pre>
          <span style={styles.citation}>source: {result.result.source_chunk_id}</span>
        </>
      )}
    </div>
  )
}

function ConfidenceBar({ value }) {
  const pct = Math.round((value ?? 0) * 100)
  const color = pct >= 80 ? '#9ece6a' : pct >= 60 ? '#e0af68' : '#f7768e'
  return (
    <div style={styles.confRow}>
      <span style={{ color: '#7a83a6', fontSize: '12px' }}>Confidence</span>
      <div style={styles.confTrack}>
        <div style={{ ...styles.confFill, width: `${pct}%`, background: color }} />
      </div>
      <span style={{ color, fontSize: '12px', fontWeight: 700 }}>{pct}%</span>
    </div>
  )
}

function Empty() {
  return <p style={styles.noFindings}>Run analysis to see results.</p>
}

export default function AnalysisPanel({ results, loading }) {
  const [activeTab, setActiveTab] = useState('bugs')

  const tabContent = {
    bugs: <BugTab result={results?.bugs} />,
    quality: <QualityTab result={results?.quality} />,
    security: <SecurityTab result={results?.security} />,
    docs: <DocsTab result={results?.docs} />,
  }

  return (
    <div style={styles.container}>
      <div style={styles.tabBar}>
        {TABS.map((t) => (
          <button
            key={t.key}
            style={{ ...styles.tab, ...(activeTab === t.key ? styles.tabActive : {}) }}
            onClick={() => setActiveTab(t.key)}
          >
            {t.label}
          </button>
        ))}
      </div>
      <div style={styles.body}>
        {loading
          ? <p style={styles.noFindings}>Analysing…</p>
          : tabContent[activeTab]
        }
      </div>
    </div>
  )
}

const styles = {
  container: { display: 'flex', flexDirection: 'column', height: '100%', background: '#1a1d27' },
  tabBar: { display: 'flex', borderBottom: '1px solid #2d3148', background: '#1e2030' },
  tab: {
    padding: '10px 18px', background: 'none', border: 'none',
    color: '#7a83a6', cursor: 'pointer', fontSize: '13px', fontWeight: 500,
  },
  tabActive: { color: '#c0caf5', borderBottom: '2px solid #7aa2f7' },
  body: { flex: 1, overflowY: 'auto', padding: '14px' },
  card: {
    background: '#1e2030', border: '1px solid #2d3148',
    borderRadius: '6px', padding: '12px', marginBottom: '10px',
  },
  cardHeader: { display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '6px' },
  bugType: { fontSize: '13px', color: '#a9b1d6', fontFamily: 'monospace' },
  lineRef: { fontSize: '11px', color: '#7a83a6', marginLeft: 'auto' },
  message: { fontSize: '13px', color: '#cdd6f4', lineHeight: 1.5, marginBottom: '6px' },
  fixBlock: {
    background: '#16161e', border: '1px solid #2d3148', borderRadius: '4px',
    padding: '10px', fontSize: '12px', fontFamily: 'monospace',
    color: '#9ece6a', overflowX: 'auto', marginBottom: '6px',
    whiteSpace: 'pre-wrap',
  },
  citation: { fontSize: '11px', color: '#3d59a1', fontFamily: 'monospace' },
  warning: {
    background: '#e0af6822', border: '1px solid #e0af6844',
    borderRadius: '4px', padding: '8px 12px',
    fontSize: '12px', color: '#e0af68', marginBottom: '10px',
  },
  noFindings: { color: '#7a83a6', fontSize: '13px', paddingTop: '20px', textAlign: 'center' },
  scoreGrid: { display: 'flex', gap: '10px', marginBottom: '14px', flexWrap: 'wrap' },
  scoreCard: {
    background: '#1e2030', border: '1px solid #2d3148', borderRadius: '6px',
    padding: '10px 16px', textAlign: 'center', minWidth: '80px',
  },
  scoreValue: { fontSize: '22px', fontWeight: 700, color: '#7aa2f7' },
  scoreLabel: { fontSize: '11px', color: '#7a83a6', marginTop: '2px', textTransform: 'capitalize' },
  sectionTitle: { color: '#a9b1d6', fontSize: '13px', marginBottom: '6px', marginTop: '10px' },
  confRow: { display: 'flex', alignItems: 'center', gap: '8px', marginBottom: '12px' },
  confTrack: { flex: 1, height: '5px', background: '#2d3148', borderRadius: '3px', overflow: 'hidden' },
  confFill: { height: '100%', borderRadius: '3px', transition: 'width 0.4s' },
}
