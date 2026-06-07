import { useState } from 'react'
import axios from 'axios'
import ConfigForm from './components/ConfigForm'
import StrategyDisplay from './components/StrategyDisplay'
import './App.css'

function App() {
  const [credentials, setCredentials] = useState(null)
  const [strategy, setStrategy] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [step, setStep] = useState('config') // 'config' or 'result'

  const handleConfigSubmit = async (formData) => {
    setLoading(true)
    setError(null)

    try {
      // Store credentials
      setCredentials(formData)

      // Call backend API
      const response = await axios.post('/api/generate', {
        jira_email: formData.jira_email,
        jira_token: formData.jira_token,
        jira_url: formData.jira_url,
        groq_api_key: formData.groq_api_key,
        jira_issue_id: formData.jira_issue_id || 'VWO-048'
      })

      if (response.data.success) {
        setStrategy(response.data.document)
        setStep('result')
      } else {
        setError(response.data.error)
      }
    } catch (err) {
      setError(err.response?.data?.error || err.message)
    } finally {
      setLoading(false)
    }
  }

  const handleReset = () => {
    setStrategy(null)
    setError(null)
    setStep('config')
    setCredentials(null)
  }

  return (
    <div className="app">
      <header className="header">
        <h1>🚀 Test Strategy Generator</h1>
        <p>BLAST Framework - Automated Test Strategy Creation</p>
      </header>

      <main className="main">
        {step === 'config' ? (
          <ConfigForm 
            onSubmit={handleConfigSubmit}
            loading={loading}
            error={error}
          />
        ) : (
          <StrategyDisplay 
            strategy={strategy}
            onReset={handleReset}
          />
        )}
      </main>

      <footer className="footer">
        <p>Phase 4: Stylize - React UI | Test Strategy Generator v1.0</p>
      </footer>
    </div>
  )
}

export default App
