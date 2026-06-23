import { useState } from 'react'
import BriefForm from './components/BriefForm'
import ReportView from './components/ReportView'
import FormulationView from './components/FormulationView'
import SupplierView from './components/SupplierView'

export type ReportData = {
  report: string
}

function App() {
  const [report, setReport] = useState<string | null>(null)
  const [formulation, setFormulation] = useState<string | null>(null)
  const [suppliers, setSuppliers] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)
  const [formulationLoading, setFormulationLoading] = useState(false)
  const [supplierLoading, setSupplierLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [status, setStatus] = useState<string | null>(null)
  const [mockMode, setMockMode] = useState(true)
  const [savedBrief, setSavedBrief] = useState<Record<string, string> | null>(null)

  // Use relative API path when deployed (same origin), or localhost in dev
  const apiUrl = window.location.hostname === 'localhost' || window.location.hostname === '127.0.0.1'
    ? 'http://localhost:8003'
    : ''

  const handleGenerate = async (brief: Record<string, string>) => {
    setSavedBrief(brief)
    setLoading(true)
    setError(null)
    setStatus('Generating roundtable report...')
    setReport(null)
    setFormulation(null)
    setSuppliers(null)

    const endpoint = mockMode ? '/api/generate-mock' : '/api/generate'

    try {
      const res = await fetch(`${apiUrl}${endpoint}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(brief)
      })

      if (!res.ok) {
        const errData = await res.json().catch(() => ({}))
        throw new Error(errData.detail || `Server error: ${res.status}`)
      }

      const data = await res.json()
      setReport(data.report)
      setStatus('Roundtable report generated! Choose an action below.')
    } catch (err: any) {
      setError(err.message || 'Something went wrong')
      setStatus(null)
    } finally {
      setLoading(false)
    }
  }

  const handleFormulation = async () => {
    setStatus('Button clicked: Generating formulation...')
    if (!savedBrief) {
      setError('No brief saved. Please generate a report first.')
      setStatus(null)
      return
    }
    setFormulationLoading(true)
    setError(null)
    setFormulation(null)
    setStatus('Calling Master Formulation Chemist...')

    const endpoint = mockMode ? '/api/formulate-mock' : '/api/formulate'

    try {
      setStatus('Sending request to backend...')
      const res = await fetch(`${apiUrl}${endpoint}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          brief: savedBrief,
          concept_notes: report || ''
        })
      })

      setStatus('Response received, checking status...')
      if (!res.ok) {
        const errData = await res.json().catch(() => ({}))
        throw new Error(errData.detail || `Server error: ${res.status}`)
      }

      setStatus('Parsing response data...')
      const data = await res.json()
      if (!data.formulation) {
        throw new Error('Response missing formulation data')
      }
      setFormulation(data.formulation)
      setStatus('Formulation complete!')
    } catch (err: any) {
      setError('Formulation error: ' + (err.message || 'Something went wrong'))
      setStatus(null)
    } finally {
      setFormulationLoading(false)
    }
  }

  const handleSuppliers = async () => {
    setStatus('Button clicked: Finding suppliers...')
    if (!savedBrief) {
      setError('No brief saved. Please generate a report first.')
      setStatus(null)
      return
    }
    setSupplierLoading(true)
    setError(null)
    setSuppliers(null)
    setStatus('Calling GCC Sourcing Expert...')

    const endpoint = mockMode ? '/api/suppliers-mock' : '/api/suppliers'

    try {
      setStatus('Sending request to backend...')
      const res = await fetch(`${apiUrl}${endpoint}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          brief: savedBrief,
          ingredient_list: ''
        })
      })

      setStatus('Response received, checking status...')
      if (!res.ok) {
        const errData = await res.json().catch(() => ({}))
        throw new Error(errData.detail || `Server error: ${res.status}`)
      }

      setStatus('Parsing response data...')
      const data = await res.json()
      if (!data.suppliers) {
        throw new Error('Response missing suppliers data')
      }
      setSuppliers(data.suppliers)
      setStatus('Supplier directory complete!')
    } catch (err: any) {
      setError('Supplier error: ' + (err.message || 'Something went wrong'))
      setStatus(null)
    } finally {
      setSupplierLoading(false)
    }
  }

  return (
    <div className="app">
      <header className="app-header">
        <h1 className="app-title">Perfume Roundtable Engine</h1>
        <p className="app-subtitle">
          Fragrance concept design from idea to market — powered by an elite multi-agent expert panel
        </p>
      </header>

      <main className="app-main">
        <div className="mock-toggle">
          <label>
            <input
              type="checkbox"
              checked={mockMode}
              onChange={(e) => setMockMode(e.target.checked)}
            />
            Mock Mode (no API key needed)
          </label>
        </div>

        <BriefForm onSubmit={handleGenerate} loading={loading} />

        {status && (
          <div className="status-banner">
            {status}
          </div>
        )}
        
        {error && (
          <div className="error-banner">
            <strong>Error:</strong> {error}
          </div>
        )}

        {report && (
          <>
            <ReportView report={report} />

            <div className="action-buttons">
              <button
                className="action-btn formulation-btn"
                onClick={handleFormulation}
                disabled={formulationLoading}
              >
                {formulationLoading ? 'Generating Formulation...' : 'Generate Exact Formulation'}
              </button>
              <button
                className="action-btn supplier-btn"
                onClick={handleSuppliers}
                disabled={supplierLoading}
              >
                {supplierLoading ? 'Finding Suppliers...' : 'Find GCC Suppliers'}
              </button>
            </div>

            {formulationLoading && (
              <div className="loading-overlay">
                <div className="spinner" />
                <p>Master Formulation Chemist is writing the exact recipe...</p>
              </div>
            )}

            {formulation && (
              <>
                <h2 className="section-title">Master Formulation</h2>
                <FormulationView formulation={formulation} />
              </>
            )}

            {supplierLoading && (
              <div className="loading-overlay">
                <div className="spinner" />
                <p>GCC Sourcing Expert is building the supplier directory...</p>
              </div>
            )}

            {suppliers && (
              <>
                <h2 className="section-title">GCC Supplier Directory</h2>
                <SupplierView suppliers={suppliers} />
              </>
            )}
          </>
        )}
      </main>

      <footer className="app-footer">
        <p>© Perfume Roundtable Engine. Built for Saudi & GCC fragrance innovation.</p>
      </footer>
    </div>
  )
}

export default App
