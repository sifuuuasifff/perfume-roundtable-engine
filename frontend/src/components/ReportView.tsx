import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'

interface ReportViewProps {
  report: string
}

export default function ReportView({ report }: ReportViewProps) {
  const handleCopy = () => {
    navigator.clipboard.writeText(report).then(() => alert('Report copied to clipboard!'))
  }

  const handleDownload = () => {
    const blob = new Blob([report], { type: 'text/markdown' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = 'perfume-roundtable-report.md'
    a.click()
    URL.revokeObjectURL(url)
  }

  return (
    <div className="report-container">
      <div className="report-actions">
        <button onClick={handleCopy}>Copy to Clipboard</button>
        <button onClick={handleDownload}>Download as Markdown</button>
      </div>
      <ReactMarkdown remarkPlugins={[remarkGfm]}>{report}</ReactMarkdown>
    </div>
  )
}
