import { useState, useCallback } from 'react'
import './App.css'
import { confirmResult, imagePublicUrl, uploadImages, type FRSResult } from './api'

function App() {
  const [files, setFiles] = useState<File[]>([])
  const [uploading, setUploading] = useState(false)
  const [result, setResult] = useState<FRSResult | null>(null)
  const [confirmValue, setConfirmValue] = useState<string>('')
  const [error, setError] = useState<string | null>(null)
  const [isDragOver, setIsDragOver] = useState(false)


  const handleFiles = useCallback((fileList: FileList | File[]) => {
    const imageFiles = Array.from(fileList).filter(file => file.type.startsWith('image/'))
    setFiles(imageFiles)
  }, [])

  const handleDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    setIsDragOver(true)
  }, [])

  const handleDragLeave = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    setIsDragOver(false)
  }, [])

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    setIsDragOver(false)
    handleFiles(e.dataTransfer.files)
  }, [handleFiles])

  const handleFileSelect = useCallback((e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files) {
      handleFiles(e.target.files)
    }
  }, [handleFiles])

  async function onSubmit() {
    setError(null)
    try {
      setUploading(true)
      const r = await uploadImages(files)
      setResult(r)
      setConfirmValue(r.suggested_occupancy != null ? String(r.suggested_occupancy) : '')
    } catch (e: any) {
      setError(e?.message ?? 'Upload failed')
    } finally {
      setUploading(false)
    }
  }

  async function onConfirm() {
    if (!result) return
    const value = Number(confirmValue)
    if (Number.isNaN(value)) {
      setError('Enter a valid number')
      return
    }
    setError(null)
    const r = await confirmResult(result.id, value)
    setResult(r)
  }

  const getConfidenceColor = (confidence: number) => {
    if (confidence >= 0.7) return '#22c55e' // green
    if (confidence >= 0.5) return '#f59e0b' // yellow
    return '#ef4444' // red
  }

  return (
    <div>
      <h1>FRS Occupancy AI</h1>
      <div className="card">
        <div 
          className={`file-drop-zone ${isDragOver ? 'drag-over' : ''}`}
          onDragOver={handleDragOver}
          onDragLeave={handleDragLeave}
          onDrop={handleDrop}
        >
          <div className="file-drop-content">
            <div className="file-icon">📁</div>
            <p className="file-text">
              {files.length > 0 
                ? `${files.length} file${files.length > 1 ? 's' : ''} selected`
                : 'Drag & drop images here or click to browse'
              }
            </p>
            <button className="browse-button" onClick={() => document.getElementById('file-input')?.click()}>
              Browse Files
            </button>
            <input
              id="file-input"
              type="file"
              accept="image/*"
              multiple
              onChange={handleFileSelect}
              style={{ display: 'none' }}
            />
          </div>
        </div>
        <div className="spacer" />
        <button disabled={!files.length || uploading} onClick={onSubmit}>
          {uploading ? 'Processing…' : 'Upload & Analyze'}
        </button>
        {error && <p style={{ color: 'tomato' }}>{error}</p>}
      </div>

      {result && (
        <div style={{ marginTop: 16 }}>
          <h2>Analysis Result</h2>
          <div className="row">
            <img className="preview" src={imagePublicUrl(result.image_path)} alt="selected" />
            <div className="analysis-details">
              <p><strong>Description</strong>: {result.description ?? '—'}</p>
              
              <div className="analysis-metrics">
                <h3>Occupancy Analysis</h3>
                <div className="metric-row">
                  <span><strong>Final Suggested</strong>:</span>
                  <span className="metric-value">{result.suggested_occupancy != null ? `${result.suggested_occupancy}%` : '—'}</span>
                </div>
                
                {result.cv_occupancy != null && (
                  <div className="metric-row">
                    <span><strong>Computer Vision</strong>:</span>
                    <span className="metric-value">{result.cv_occupancy}%</span>
                  </div>
                )}
                
                {result.ai_occupancy != null && (
                  <div className="metric-row">
                    <span><strong>AI Estimation</strong>:</span>
                    <span className="metric-value">{result.ai_occupancy}%</span>
                  </div>
                )}
                
                {result.confidence_score != null && (
                  <div className="metric-row">
                    <span><strong>Confidence</strong>:</span>
                    <span 
                      className="metric-value" 
                      style={{ color: getConfidenceColor(result.confidence_score) }}
                    >
                      {(result.confidence_score * 100).toFixed(1)}%
                    </span>
                  </div>
                )}
                
                {result.margin_error != null && (
                  <div className="metric-row">
                    <span><strong>Margin of Error</strong>:</span>
                    <span className="metric-value">±{result.margin_error}%</span>
                  </div>
                )}
                
                {result.total_pixels != null && (
                  <div className="metric-row">
                    <span><strong>Pixels Analyzed</strong>:</span>
                    <span className="metric-value">{result.total_pixels.toLocaleString()}</span>
                  </div>
                )}
              </div>
              
              <div className="user-confirmation">
                <h3>Confirm Result</h3>
                <div className="row">
                  <input
                    type="number"
                    min={0}
                    max={100}
                    step={1}
                    value={confirmValue}
                    onChange={(e) => setConfirmValue(e.target.value)}
                    placeholder="Enter percentage"
                  />
                  <button className="save-button" onClick={onConfirm}>
                    <span className="save-icon">✓</span>
                    Accept / Save
                  </button>
                </div>
                {result.confirmed_occupancy != null && (
                  <p className="confirmed-value"><strong>Confirmed</strong>: {result.confirmed_occupancy}%</p>
                )}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default App
