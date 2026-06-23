import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'

interface SupplierViewProps {
  suppliers: string
}

export default function SupplierView({ suppliers }: SupplierViewProps) {
  const handleCopy = () => {
    navigator.clipboard.writeText(suppliers).then(() => alert('Supplier directory copied to clipboard!'))
  }

  const handleDownload = () => {
    const blob = new Blob([suppliers], { type: 'text/markdown' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = 'gcc-supplier-directory.md'
    a.click()
    URL.revokeObjectURL(url)
  }

  return (
    <div className="report-container">
      <div className="report-actions">
        <button onClick={handleCopy}>Copy to Clipboard</button>
        <button onClick={handleDownload}>Download as Markdown</button>
      </div>
      <ReactMarkdown remarkPlugins={[remarkGfm]}>{suppliers}</ReactMarkdown>
    </div>
  )
}
