import './StrategyDisplay.css'

function StrategyDisplay({ strategy, onReset }) {
  const handleDownload = () => {
    if (!strategy) return

    const content = `# Test Strategy - ${strategy.jira_id}

Generated: ${strategy.created_at}
Generator: ${strategy.metadata.generator}

## JIRA Issue Data
- **Key:** ${strategy.jira_data.key}
- **Summary:** ${strategy.jira_data.summary}
- **Status:** ${strategy.jira_data.status}
- **Assignee:** ${strategy.jira_data.assignee}

## Generated Strategy

${strategy.generated_strategy}

---
Document ID: ${strategy.document_id}
Framework: ${strategy.metadata.framework}
Version: ${strategy.metadata.version}
`

    const element = document.createElement('a')
    element.setAttribute('href', 'data:text/plain;charset=utf-8,' + encodeURIComponent(content))
    element.setAttribute('download', `test_strategy_${strategy.jira_id}.txt`)
    element.style.display = 'none'
    document.body.appendChild(element)
    element.click()
    document.body.removeChild(element)
  }

  return (
    <div className="strategy-display">
      <div className="display-card">
        <div className="header-section">
          <h2>✅ Test Strategy Generated Successfully!</h2>
          <div className="meta-info">
            <span className="badge">ID: {strategy.jira_id}</span>
            <span className="badge">Doc ID: {strategy.document_id.slice(0, 8)}...</span>
          </div>
        </div>

        <div className="jira-section">
          <h3>📌 JIRA Issue Details</h3>
          <div className="info-grid">
            <div className="info-item">
              <strong>Issue Key:</strong>
              <span>{strategy.jira_data.key}</span>
            </div>
            <div className="info-item">
              <strong>Summary:</strong>
              <span>{strategy.jira_data.summary}</span>
            </div>
            <div className="info-item">
              <strong>Status:</strong>
              <span>{strategy.jira_data.status}</span>
            </div>
            <div className="info-item">
              <strong>Assignee:</strong>
              <span>{strategy.jira_data.assignee}</span>
            </div>
            <div className="info-item">
              <strong>Priority:</strong>
              <span>{strategy.jira_data.priority}</span>
            </div>
          </div>
        </div>

        <div className="strategy-section">
          <h3>🎯 Generated Test Strategy</h3>
          <div className="strategy-content">
            {strategy.generated_strategy.split('\n').map((line, idx) => (
              <div key={idx} className="strategy-line">
                {line}
              </div>
            ))}
          </div>
        </div>

        <div className="metadata-section">
          <strong>Metadata:</strong>
          <div className="metadata-grid">
            <span>Generator: {strategy.metadata.generator}</span>
            <span>Framework: {strategy.metadata.framework}</span>
            <span>Created: {new Date(strategy.created_at).toLocaleString()}</span>
            <span>Version: {strategy.metadata.version}</span>
          </div>
        </div>

        <div className="actions">
          <button className="btn btn-primary" onClick={handleDownload}>
            💾 Download as Text File
          </button>
          <button className="btn btn-secondary" onClick={onReset}>
            🔄 Generate Another
          </button>
        </div>
      </div>
    </div>
  )
}

export default StrategyDisplay
