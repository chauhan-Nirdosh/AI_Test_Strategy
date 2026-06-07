import { useState } from 'react'
import './ConfigForm.css'

function ConfigForm({ onSubmit, loading, error }) {
  const [formData, setFormData] = useState({
    jira_email: '',
    jira_token: '',
    jira_url: '',
    groq_api_key: '',
    jira_issue_id: 'VWO-048'
  })

  const handleChange = (e) => {
    const { name, value } = e.target
    setFormData(prev => ({
      ...prev,
      [name]: value
    }))
  }

  const handleSubmit = (e) => {
    e.preventDefault()
    
    if (!formData.jira_email || !formData.jira_token || !formData.jira_url || !formData.groq_api_key) {
      alert('Please fill in all required fields')
      return
    }

    onSubmit(formData)
  }

  return (
    <div className="config-form">
      <h2 className="form-title">⚙️ Configure Credentials</h2>
      <p className="form-subtitle">Provide JIRA and GROQ API credentials to generate test strategies</p>

      {error && (
        <div className="error-banner">
          ❌ {error}
        </div>
      )}

      <form onSubmit={handleSubmit}>
        {/* JIRA Configuration */}
        <fieldset className="fieldset">
          <legend>JIRA Configuration</legend>
          
          <div className="form-fields-grid">
            <div className="form-group">
              <label htmlFor="jira_email">Email *</label>
              <input
                id="jira_email"
                type="email"
                name="jira_email"
                value={formData.jira_email}
                onChange={handleChange}
                placeholder="your-email@company.com"
                required
              />
              <small className="help-text">Your JIRA account email</small>
            </div>

            <div className="form-group">
              <label htmlFor="jira_token">API Token *</label>
              <input
                id="jira_token"
                type="password"
                name="jira_token"
                value={formData.jira_token}
                onChange={handleChange}
                placeholder="Your JIRA API token"
                required
              />
              <small className="help-text">Generate from Account Settings → Security</small>
            </div>
          </div>

          <div className="form-fields-grid">
            <div className="form-group">
              <label htmlFor="jira_url">Base URL *</label>
              <input
                id="jira_url"
                type="url"
                name="jira_url"
                value={formData.jira_url}
                onChange={handleChange}
                placeholder="https://your-domain.atlassian.net"
                required
              />
              <small className="help-text">Your JIRA instance URL</small>
            </div>

            <div className="form-group">
              <label htmlFor="jira_issue_id">Issue ID</label>
              <input
                id="jira_issue_id"
                type="text"
                name="jira_issue_id"
                value={formData.jira_issue_id}
                onChange={handleChange}
                placeholder="VWO-048"
              />
              <small className="help-text">Default: VWO-048</small>
            </div>
          </div>
        </fieldset>

        {/* GROQ Configuration */}
        <fieldset className="fieldset">
          <legend>GROQ AI Configuration</legend>
          
          <div className="form-group">
            <label htmlFor="groq_api_key">API Key *</label>
            <input
              id="groq_api_key"
              type="password"
              name="groq_api_key"
              value={formData.groq_api_key}
              onChange={handleChange}
              placeholder="Your GROQ API key"
              required
            />
            <small className="help-text">Get free API key from console.groq.com (openai/gpt-oss-120b model)</small>
          </div>

          <div className="info-box">
            <strong>Free Tier:</strong> GROQ's openai/gpt-oss-120b model is completely free with no charges for reasonable usage.
          </div>
        </fieldset>

        {/* Submit Button */}
        <div className="button-group">
          <button 
            type="submit" 
            className="submit-button"
            disabled={loading}
          >
            {loading ? (
              <>
                <span className="spinner"></span> Generating...
              </>
            ) : (
              <>🚀 Generate Test Strategy</>
            )}
          </button>
        </div>
      </form>

      <p style={{ textAlign: 'center', fontSize: '0.75rem', color: '#999', marginTop: '10px' }}>
        ✓ Your credentials are sent to your local backend only. Never stored or logged.
      </p>
    </div>
  )
}

export default ConfigForm
