import { useState } from 'react'
import { Upload, Loader2, CheckCircle, XCircle, Globe, Zap, DollarSign } from 'lucide-react'
import axios from 'axios'
import './App.css'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

const PLATFORMS = [
  { id: 'twitter', name: 'Twitter/X', emoji: '🐦' },
  { id: 'linkedin', name: 'LinkedIn', emoji: '💼' },
  { id: 'youtube', name: 'YouTube', emoji: '📺' },
  { id: 'tiktok', name: 'TikTok', emoji: '🎵' },
  { id: 'instagram', name: 'Instagram', emoji: '📸' },
  { id: 'threads', name: 'Threads', emoji: '🧵' },
  { id: 'blog', name: 'Blog', emoji: '📝' },
]

const LANGUAGES = [
  { code: 'auto', name: 'Auto-detect' },
  { code: 'en', name: 'English' },
  { code: 'es', name: 'Spanish' },
  { code: 'fr', name: 'French' },
  { code: 'de', name: 'German' },
  { code: 'pt', name: 'Portuguese' },
  { code: 'zh', name: 'Chinese' },
  { code: 'ja', name: 'Japanese' },
]

function App() {
  const [file, setFile] = useState(null)
  const [selectedPlatforms, setSelectedPlatforms] = useState(['twitter', 'linkedin'])
  const [language, setLanguage] = useState('auto')
  const [tone, setTone] = useState('professional')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)
  const [progress, setProgress] = useState(0)

  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0]
    if (selectedFile) {
      setFile(selectedFile)
      setError(null)
      setResult(null)
    }
  }

  const togglePlatform = (platformId) => {
    setSelectedPlatforms(prev =>
      prev.includes(platformId)
        ? prev.filter(p => p !== platformId)
        : [...prev, platformId]
    )
  }

  const handleSubmit = async (e) => {
    e.preventDefault()

    if (!file) {
      setError('Please select a file')
      return
    }

    if (selectedPlatforms.length === 0) {
      setError('Please select at least one platform')
      return
    }

    setLoading(true)
    setError(null)
    setProgress(10)

    const formData = new FormData()
    formData.append('file', file)
    formData.append('language', language === 'auto' ? '' : language)
    formData.append('platforms', selectedPlatforms.join(','))
    formData.append('tone', tone)
    formData.append('generate_content', 'true')

    try {
      setProgress(30)
      const response = await axios.post(`${API_URL}/transcribe`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
        onUploadProgress: (progressEvent) => {
          const percentCompleted = Math.round((progressEvent.loaded * 100) / progressEvent.total)
          setProgress(Math.min(percentCompleted, 90))
        }
      })

      setProgress(100)
      setResult(response.data)
      setLoading(false)
    } catch (err) {
      setError(err.response?.data?.detail || 'An error occurred during processing')
      setLoading(false)
      setProgress(0)
    }
  }

  return (
    <div className="app">
      <header className="header">
        <h1>🚀 WHISPER-MODAL</h1>
        <p className="subtitle">AI Content Atomizer Platform</p>
        <p className="description">
          Transform audio/video into 50+ social media assets in minutes
        </p>
      </header>

      <div className="features">
        <div className="feature">
          <Zap size={24} />
          <span>Lightning Fast</span>
        </div>
        <div className="feature">
          <Globe size={24} />
          <span>50+ Languages</span>
        </div>
        <div className="feature">
          <DollarSign size={24} />
          <span>Cost Optimized</span>
        </div>
      </div>

      <form onSubmit={handleSubmit} className="upload-form">
        {/* File Upload */}
        <div className="form-section">
          <label className="form-label">
            Upload Audio/Video File
          </label>
          <div className="file-upload">
            <input
              type="file"
              accept="audio/*,video/*"
              onChange={handleFileChange}
              disabled={loading}
              id="file-input"
              className="file-input"
            />
            <label htmlFor="file-input" className="file-label">
              <Upload size={20} />
              {file ? file.name : 'Choose file (MP3, WAV, MP4, etc.)'}
            </label>
          </div>
          {file && (
            <p className="file-info">
              Size: {(file.size / 1024 / 1024).toFixed(2)} MB
            </p>
          )}
        </div>

        {/* Language Selection */}
        <div className="form-section">
          <label className="form-label">Language</label>
          <select
            value={language}
            onChange={(e) => setLanguage(e.target.value)}
            disabled={loading}
            className="select"
          >
            {LANGUAGES.map(lang => (
              <option key={lang.code} value={lang.code}>
                {lang.name}
              </option>
            ))}
          </select>
        </div>

        {/* Tone Selection */}
        <div className="form-section">
          <label className="form-label">Content Tone</label>
          <div className="tone-buttons">
            {['professional', 'casual', 'energetic'].map(t => (
              <button
                key={t}
                type="button"
                onClick={() => setTone(t)}
                disabled={loading}
                className={`tone-button ${tone === t ? 'active' : ''}`}
              >
                {t.charAt(0).toUpperCase() + t.slice(1)}
              </button>
            ))}
          </div>
        </div>

        {/* Platform Selection */}
        <div className="form-section">
          <label className="form-label">
            Target Platforms ({selectedPlatforms.length} selected)
          </label>
          <div className="platform-grid">
            {PLATFORMS.map(platform => (
              <button
                key={platform.id}
                type="button"
                onClick={() => togglePlatform(platform.id)}
                disabled={loading}
                className={`platform-button ${selectedPlatforms.includes(platform.id) ? 'selected' : ''}`}
              >
                <span className="platform-emoji">{platform.emoji}</span>
                <span>{platform.name}</span>
                {selectedPlatforms.includes(platform.id) && (
                  <CheckCircle size={16} className="check-icon" />
                )}
              </button>
            ))}
          </div>
        </div>

        {/* Submit Button */}
        <button
          type="submit"
          disabled={loading || !file}
          className="submit-button"
        >
          {loading ? (
            <>
              <Loader2 className="spinner" size={20} />
              Processing... {progress}%
            </>
          ) : (
            <>
              <Zap size={20} />
              Atomize Content
            </>
          )}
        </button>

        {/* Progress Bar */}
        {loading && (
          <div className="progress-bar">
            <div className="progress-fill" style={{ width: `${progress}%` }} />
          </div>
        )}

        {/* Error Message */}
        {error && (
          <div className="error-message">
            <XCircle size={20} />
            {error}
          </div>
        )}
      </form>

      {/* Results */}
      {result && (
        <div className="results">
          <div className="results-header">
            <CheckCircle size={24} className="success-icon" />
            <h2>Content Generated Successfully!</h2>
          </div>

          {/* Stats */}
          <div className="stats-grid">
            <div className="stat">
              <div className="stat-value">{result.stats.total_time.toFixed(2)}s</div>
              <div className="stat-label">Processing Time</div>
            </div>
            <div className="stat">
              <div className="stat-value">{result.stats.transcript_length}</div>
              <div className="stat-label">Characters</div>
            </div>
            <div className="stat">
              <div className="stat-value">${result.stats.estimated_cost.toFixed(4)}</div>
              <div className="stat-label">Estimated Cost</div>
            </div>
            <div className="stat">
              <div className="stat-value">{Object.keys(result.content || {}).length}</div>
              <div className="stat-label">Platforms</div>
            </div>
          </div>

          {/* Transcript */}
          <div className="result-section">
            <h3>📝 Transcript ({result.language.toUpperCase()})</h3>
            <div className="transcript">
              {result.transcript}
            </div>
          </div>

          {/* Generated Content */}
          {result.content && Object.entries(result.content).map(([platform, content]) => (
            <div key={platform} className="result-section">
              <h3>
                {PLATFORMS.find(p => p.id === platform)?.emoji}{' '}
                {PLATFORMS.find(p => p.id === platform)?.name}
              </h3>
              <div className="platform-content">
                <pre>{content.content}</pre>
                <div className="content-meta">
                  <span>{content.character_count} characters</span>
                  <span>•</span>
                  <span>Engagement: {content.estimated_engagement}</span>
                </div>
              </div>
            </div>
          ))}

          {/* Key Moments */}
          {result.key_moments && result.key_moments.length > 0 && (
            <div className="result-section">
              <h3>🎬 Key Moments for Clips</h3>
              <div className="moments-grid">
                {result.key_moments.map((moment, idx) => (
                  <div key={idx} className="moment-card">
                    <div className="moment-title">{moment.title}</div>
                    <div className="moment-time">⏰ {moment.start_time} ({moment.duration}s)</div>
                    <div className="moment-platform">📱 {moment.platform}</div>
                    <div className="moment-reason">{moment.reason}</div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      <footer className="footer">
        <p>Built with ❤️ using Modal.com's serverless GPU infrastructure</p>
        <p>OpenAI Whisper Large V3 • Claude 3.5 Sonnet • React</p>
      </footer>
    </div>
  )
}

export default App
