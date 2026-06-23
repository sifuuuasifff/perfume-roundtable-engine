import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'

interface FormulationViewProps {
  formulation: string
}

export default function FormulationView({ formulation }: FormulationViewProps) {
  const handleCopy = () => {
    navigator.clipboard.writeText(formulation).then(() => alert('Formulation copied to clipboard!'))
  }

  const handleDownload = () => {
    const blob = new Blob([formulation], { type: 'text/markdown' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = 'perfume-formulation.md'
    a.click()
    URL.revokeObjectURL(url)
  }

  return (
    <div className="report-container">
      <div className="report-actions">
        <button onClick={handleCopy}>Copy to Clipboard</button>
        <button onClick={handleDownload}>Download as Markdown</button>
      </div>
      <ReactMarkdown remarkPlugins={[remarkGfm]}>{formulation}</ReactMarkdown>
    </div>
  )
}
