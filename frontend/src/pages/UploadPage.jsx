import { useState, useEffect, useRef, useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import { Upload, MessageSquarePlus, Database, ChevronRight, Film, Loader2 } from 'lucide-react'
import axios from 'axios'
import toast from 'react-hot-toast'
import FileDropzone from '../components/FileDropzone'
import DatasetSelector from '../components/DatasetSelector'
import useReviewStore from '../store/reviewStore'

const PIPELINE_STAGES = [
  { label: 'Uploading & Parsing', emoji: '📂' },
  { label: 'Preparing Reviews', emoji: '📝' },
  { label: 'AI Analysis (Groq)', emoji: '🤖' },
  { label: 'Complete', emoji: '🎉' },
]


const MOCK_REVIEWS = [
  "A masterpiece of modern sci-fi! The visuals are breathtaking.",
  "Pacing was a bit slow in the second act, but the climax delivers.",
  "acting was phenomenal. Character development is outstanding.",
  "Predictable plot with cliché dialogues. Avoid this one.",
  "The background music creates an intense atmospheric experience.",
  "VFX and special effects were groundbreaking.",
  "A waste of time. Pacing was terrible and editing felt sloppy.",
  "Enjoyable family movie with touching moments.",
  "Highly recommended! Best cinematography of the year.",
  "The director's vision was executed brilliantly."
]

export default function UploadPage() {
  const navigate = useNavigate()
  const { movieName, setJobId, setReviewCount, setMovieName, setSummary, reset } = useReviewStore()

  const [activeTab, setActiveTab] = useState('dataset') // dataset | file | custom
  const [customText, setCustomText] = useState('')
  const [selectedFile, setSelectedFile] = useState(null)
  const [selectedDataset, setSelectedDataset] = useState(null)
  const [isLoading, setIsLoading] = useState(false)
  const [targetLanguage, setTargetLanguage] = useState('en')
  const [isDatasetDropdownOpen, setIsDatasetDropdownOpen] = useState(false)

  /* ── Processing overlay state ──────────────────────────── */
  const [isProcessing, setIsProcessing] = useState(false)
  const [loadingStageIdx, setLoadingStageIdx] = useState(0)
  const [loadingProgress, setLoadingProgress] = useState(0)
  const [consoleLogs, setConsoleLogs] = useState([])
  const [streamText, setStreamText] = useState('')
  const pollRef = useRef(null)
  const terminalEndRef = useRef(null)

  /* Live Review Stream Ticker */
  useEffect(() => {
    if (!isProcessing) {
      setStreamText('')
      return
    }

    let isMounted = true
    let reviewIdx = Math.floor(Math.random() * MOCK_REVIEWS.length)
    let currentText = ''
    let charIdx = 0
    let isDeleting = false
    let timer = null

    const tick = () => {
      if (!isMounted) return

      const fullText = MOCK_REVIEWS[reviewIdx]

      if (!isDeleting) {
        // Typing
        currentText = fullText.slice(0, charIdx + 1)
        setStreamText(currentText)
        charIdx++

        if (charIdx === fullText.length) {
          // Pause when done typing
          isDeleting = true
          timer = setTimeout(tick, 1500)
        } else {
          // Normal typing speed
          timer = setTimeout(tick, 30 + Math.random() * 20)
        }
      } else {
        // Deleting
        currentText = fullText.slice(0, charIdx - 1)
        setStreamText(currentText)
        charIdx--

        if (charIdx === 0) {
          // Go to next review
          isDeleting = false
          reviewIdx = (reviewIdx + 1) % MOCK_REVIEWS.length
          timer = setTimeout(tick, 300)
        } else {
          // Normal deleting speed (faster)
          timer = setTimeout(tick, 15)
        }
      }
    }

    // Start ticker
    timer = setTimeout(tick, 200)

    return () => {
      isMounted = false
      clearTimeout(timer)
    }
  }, [isProcessing])


  /* Scroll Terminal to bottom */
  useEffect(() => {
    if (terminalEndRef.current) {
      terminalEndRef.current.scrollIntoView({ behavior: 'smooth' })
    }
  }, [consoleLogs])

  /* ── Poll job status ──────────────────────────────────── */
  const startPolling = useCallback(
    (jobId) => {
      let tick = 0
      const MAX_TICKS = 80 // safety: give up after ~80 seconds

      pollRef.current = setInterval(async () => {
        try {
          tick++

          // Safety timeout — prevent infinite polling
          if (tick > MAX_TICKS) {
            clearInterval(pollRef.current)
            setIsProcessing(false)
            toast.error('Processing timed out. Please try again.')
            return
          }

          const { data } = await axios.get(`/api/status/${jobId}`)

          setLoadingProgress(data.progress ?? 0)
          setLoadingStageIdx(data.stage_index ?? 0)

          if (data.log) {
            setConsoleLogs((prev) => {
              if (prev.length === 0 || prev[prev.length - 1].text !== data.log) {
                const timestamp = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' })
                return [...prev, { time: timestamp, text: data.log }]
              }
              return prev
            })
          }

          if (data.status === 'complete') {
            setLoadingProgress(100)
            setLoadingStageIdx(12) // complete stage

            setConsoleLogs((prev) => [
              ...prev,
              {
                time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' }),
                text: "Structured analysis completed successfully! Redirecting to summary..."
              }
            ])

            // Fetch summary
            try {
              const summaryRes = await axios.get(`/api/summary/${jobId}`)
              clearInterval(pollRef.current)
              setSummary(summaryRes.data)
              setTimeout(() => {
                setIsProcessing(false)
                navigate('/summary')
              }, 1200)
            } catch (summaryErr) {
              console.warn('Summary fetch failed, retrying...', summaryErr)
            }
          } else if (data.status === 'error') {
            clearInterval(pollRef.current)
            setIsProcessing(false)
            toast.error(data.error || 'Processing failed.')
          }
        } catch {
          // Status poll failed (network issue) — silently retry on next tick
        }
      }, 1000)
    },
    [navigate, setSummary],
  )

  /* Clean up intervals on unmount */
  useEffect(() => {
    return () => {
      clearInterval(pollRef.current)
    }
  }, [])

  const handleFileAccepted = (file) => {
    setSelectedFile(file)
  }

  const handleDatasetSelected = (dataset) => {
    setSelectedDataset(dataset)
  }

  const handleSubmit = async () => {
    setIsLoading(true)
    reset()

    try {
      let jobId, reviewCount, localMovieName = null

      if (activeTab === 'dataset' && selectedDataset) {
        const res = await axios.post('/api/upload/dataset', {
          file_id: selectedDataset.file_id,
          movie_name: selectedDataset.name,
        })
        jobId = res.data.job_id
        reviewCount = res.data.review_count
        localMovieName = res.data.movie_name
      } else if (activeTab === 'file' && selectedFile) {
        const formData = new FormData()
        formData.append('file', selectedFile)
        const res = await axios.post('/api/upload', formData, {
          headers: { 'Content-Type': 'multipart/form-data' },
        })
        jobId = res.data.job_id
        reviewCount = res.data.review_count
      } else if (activeTab === 'custom' && customText.trim()) {
        const reviews = customText
          .split(/\n{2,}/)
          .map((r) => r.trim())
          .filter(Boolean)

        if (reviews.length === 0) {
          toast.error('Please enter at least one review.')
          setIsLoading(false)
          return
        }

        const res = await axios.post('/api/process/custom', { reviews })
        jobId = res.data.job_id
        reviewCount = res.data.review_count
      } else {
        const msgs = {
          dataset: 'Please select a movie dataset.',
          file: 'Please upload a review file.',
          custom: 'Please enter your review text.',
        }
        toast.error(msgs[activeTab] || 'Please provide input.')
        setIsLoading(false)
        return
      }

      setJobId(jobId)
      setReviewCount(reviewCount)
      if (localMovieName) setMovieName(localMovieName)

      // Start pipeline
      await axios.post(`/api/process/${jobId}?lang=${targetLanguage}`)
      toast.success(`Processing ${reviewCount} reviews!`)

      // Switch to loading overlay & begin polling
      setIsLoading(false)
      setIsProcessing(true)
      setLoadingStageIdx(0)
      setLoadingProgress(0)
      startPolling(jobId)
    } catch (err) {
      toast.error(err?.response?.data?.detail || 'Something went wrong. Is the backend running?')
      setIsLoading(false)
    }
  }

  const tabs = [
    { id: 'dataset', label: 'Movie Dataset', icon: Database },
    { id: 'file', label: 'File Upload', icon: Upload },
    { id: 'custom', label: 'Custom Review', icon: MessageSquarePlus },
  ]

  const canSubmit =
    (activeTab === 'dataset' && selectedDataset) ||
    (activeTab === 'file' && selectedFile) ||
    (activeTab === 'custom' && customText.trim())

  return (
    <>
      <div className="min-h-screen flex flex-col items-center justify-center px-4 py-16">
        {/* Hero */}
        <div className="text-center mb-12 animate-fade-in-up">
          <h1 className="font-display font-black text-5xl sm:text-6xl lg:text-7xl text-cinema-text mb-4 leading-tight">
            Movie Review
            <br />
            <span className="gold-text">Summarizer</span>
          </h1>
        </div>

        {isProcessing ? (
          /* ═══════════════ LIVE PIPELINE DASHBOARD ═══════════════ */
          <div className="w-full max-w-4xl glass-card p-6 sm:p-8 animate-fade-in-up border border-white/60 shadow-[0_10px_40px_-10px_rgba(0,0,0,0.05)]">
            <div className="flex items-center justify-between mb-4 border-b border-cinema-border/40 pb-4">
              <div>
                <span className="text-cinema-gold text-xs font-bold tracking-widest uppercase block mb-1">
                  Active Analysis Pipeline
                </span>
                <h2 className="text-cinema-text font-display font-bold text-xl">
                  {movieName ? `Analyzing '${movieName}'` : 'Analyzing Custom Reviews'}
                </h2>
              </div>
              <div className="flex items-center gap-2 bg-cinema-gold/10 border border-cinema-gold/20 text-cinema-gold px-3 py-1 rounded-full text-xs font-bold uppercase tracking-wider">
                <Loader2 className="w-3.5 h-3.5 animate-spin" />
                Processing
              </div>
            </div>

            {/* Progress Bar */}
            <div className="space-y-2 mb-8">
              <div className="flex justify-between text-xs font-bold text-cinema-muted">
                <span>STAGE {loadingStageIdx + 1} OF 13: {PIPELINE_STAGES[loadingStageIdx]?.label.toUpperCase()}</span>
                <span className="text-cinema-gold">{Math.round(loadingProgress)}% COMPLETE</span>
              </div>
              <div className="h-2.5 w-full bg-stone-500/10 rounded-full overflow-hidden border border-cinema-border/50">
                <div
                  className="h-full rounded-full bg-gold-gradient progress-bar-fill shadow-[0_0_12px_rgba(180,83,9,0.2)]"
                  style={{ width: `${loadingProgress}%` }}
                />
              </div>
            </div>

            {/* Dual Column Layout */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
              {/* Left Column: Stage checklist */}
              <div className="space-y-2.5 max-h-[360px] overflow-y-auto pr-2">
                <h3 className="text-cinema-text text-sm font-semibold mb-3 tracking-wider uppercase border-b border-cinema-border/40 pb-2">
                  Stages Checklist
                </h3>
                {PIPELINE_STAGES.map((stage, idx) => {
                  const isCompleted = idx < loadingStageIdx
                  const isActive = idx === loadingStageIdx
                  const isPending = idx > loadingStageIdx

                  return (
                    <div
                      key={stage.label}
                      className={`flex items-center justify-between p-2.5 rounded-xl border transition-all duration-300 ${
                        isActive
                          ? 'border-cinema-gold/30 bg-cinema-gold/5 text-cinema-gold shadow-[0_4px_12px_rgba(180,83,9,0.05)] scale-[1.01]'
                          : isCompleted
                          ? 'border-emerald-500/20 bg-emerald-500/5 text-emerald-700 opacity-95'
                          : 'border-cinema-border/40 text-cinema-muted/50 opacity-50'
                      }`}
                    >
                      <div className="flex items-center gap-3">
                        <span className="text-lg">{stage.emoji}</span>
                        <span className="text-xs font-semibold sm:text-sm">{stage.label}</span>
                      </div>
                      <div>
                        {isCompleted ? (
                          <span className="text-emerald-700 font-bold text-sm">✅</span>
                        ) : isActive ? (
                          <span className="w-2.5 h-2.5 rounded-full bg-cinema-gold animate-ping inline-block mr-1" />
                        ) : (
                          <span className="text-xs text-cinema-muted/30">PENDING</span>
                        )}
                      </div>
                    </div>
                  )
                })}
              </div>

              {/* Right Column: Console & Live Ticker */}
              <div className="flex flex-col gap-6">
                {/* Console Terminal */}
                <div className="flex-1 flex flex-col min-h-[250px] max-h-[290px] bg-white/45 backdrop-blur-md rounded-xl border border-white/60 overflow-hidden font-mono text-[11px] shadow-inner">
                  {/* Terminal Header */}
                  <div className="flex items-center gap-2 px-4 py-2 bg-white/55 border-b border-white/50">
                    <div className="w-2 h-2 rounded-full bg-rose-400" />
                    <div className="w-2 h-2 rounded-full bg-amber-400" />
                    <div className="w-2 h-2 rounded-full bg-emerald-400" />
                    <span className="text-stone-500 text-[10px] ml-2 tracking-widest font-semibold uppercase">
                      Pipeline Logs
                    </span>
                  </div>
                  {/* Terminal Logs */}
                  <div className="flex-1 p-4 overflow-y-auto space-y-2 text-stone-600 text-left">
                    {consoleLogs.map((log, idx) => (
                      <div key={idx} className="leading-relaxed">
                        <span className="text-cinema-gold font-semibold">[{log.time}]</span>{' '}
                        <span className="text-stone-800">{log.text}</span>
                      </div>
                    ))}
                    <div ref={terminalEndRef} />
                  </div>
                </div>

                {/* Live Ticker */}
                <div className="p-4 rounded-xl bg-white/40 border border-white/50 backdrop-blur-md text-left">
                  <div className="text-[10px] font-bold text-cinema-gold tracking-widest uppercase mb-1">
                    ⚡ Streaming Review Data
                  </div>
                  <div className="h-10 text-stone-800 text-xs italic font-medium leading-normal flex items-center overflow-hidden">
                    "{streamText || 'Initializing stream chunks...'}"
                  </div>
                </div>
              </div>
            </div>
          </div>
        ) : (
          /* ═══════════════ UPLOAD FORM CARD ═══════════════ */
          <div className="w-full max-w-2xl animate-fade-in-up">
            <div className="glass-card p-8">
              {/* Tab switcher */}
              <div className="flex rounded-xl bg-cinema-surface border border-cinema-border p-1 mb-6" role="tablist">
                {tabs.map((tab) => {
                  const Icon = tab.icon
                  return (
                    <button
                      key={tab.id}
                      id={`tab-${tab.id}`}
                      role="tab"
                      aria-selected={activeTab === tab.id}
                      onClick={() => setActiveTab(tab.id)}
                      className={`flex-1 flex items-center justify-center gap-2 py-2.5 rounded-lg text-sm font-medium transition-all ${
                        activeTab === tab.id
                          ? 'bg-cinema-gold text-white shadow-sm'
                          : 'text-cinema-muted hover:text-cinema-text hover:bg-stone-500/5'
                      }`}
                    >
                      <Icon className="w-4 h-4" />
                      <span className="hidden sm:inline">{tab.label}</span>
                    </button>
                  )
                })}
              </div>

              {/* Dataset Selection Panel */}
              {activeTab === 'dataset' && (
                <div className="animate-fade-in-up space-y-3">
                  <DatasetSelector 
                    onDatasetSelected={handleDatasetSelected} 
                    onDropdownOpenChange={setIsDatasetDropdownOpen}
                  />
                  <p className="text-cinema-muted text-xs text-center mt-2">
                    Browse 1,149 pre-built movie review datasets from our collection
                  </p>
                </div>
              )}

              {/* File Upload Panel */}
              {activeTab === 'file' && (
                <div className="animate-fade-in-up">
                  <FileDropzone onFileAccepted={handleFileAccepted} />
                  <p className="text-cinema-muted text-xs text-center mt-3">
                    Supports CSV, Excel (.xlsx), JSON, or plain text (.txt) files
                  </p>
                </div>
              )}

              {/* Custom Review Panel */}
              {activeTab === 'custom' && (
                <div className="animate-fade-in-up space-y-3">
                  <textarea
                    id="custom-review-textarea"
                    value={customText}
                    onChange={(e) => setCustomText(e.target.value)}
                    placeholder={"Write your movie review here...\n\nYou can enter multiple reviews separated by a blank line."}
                    rows={8}
                    className="w-full bg-cinema-surface border border-cinema-border rounded-xl px-4 py-3 text-cinema-text text-sm resize-none focus:outline-none focus:border-cinema-gold/50 transition-colors placeholder:text-cinema-muted/50 backdrop-blur-md"
                  />
                  <p className="text-cinema-muted text-xs text-center">
                    Separate multiple reviews with a blank line
                  </p>
                </div>
              )}

              {/* Summary Language Dropdown */}
              <div className={`mt-6 space-y-2 transition-all duration-200 ${isDatasetDropdownOpen ? 'opacity-0 pointer-events-none' : 'opacity-100'}`}>
                <label htmlFor="language-select" className="block text-sm font-semibold text-cinema-text">
                  Summary Language
                </label>
                <select
                  id="language-select"
                  value={targetLanguage}
                  onChange={(e) => setTargetLanguage(e.target.value)}
                  className="w-full bg-cinema-surface border border-cinema-border rounded-xl px-4 py-3.5 text-cinema-text text-sm focus:outline-none focus:border-cinema-gold/50 transition-colors cursor-pointer backdrop-blur-md"
                >
                  <option value="en">English (English)</option>
                  <option value="ta">Tamil (தமிழ்)</option>
                  <option value="hi">Hindi (हिन्दी)</option>
                  <option value="te">Telugu (తెలుగు)</option>
                  <option value="ml">Malayalam (മലയാളം)</option>
                  <option value="kn">Kannada (ಕನ್ನಡ)</option>
                  <option value="es">Spanish (Español)</option>
                  <option value="fr">French (Français)</option>
                </select>
              </div>

              {/* CTA Button */}
              <button
                id="btn-summarize-reviews"
                onClick={handleSubmit}
                disabled={isLoading || !canSubmit}
                className={`
                  w-full mt-6 py-4 rounded-xl font-display font-bold text-base
                  flex items-center justify-center gap-3 transition-all duration-300
                  ${isLoading || !canSubmit
                    ? 'bg-cinema-gold/30 text-white/40 cursor-not-allowed'
                    : 'bg-gold-gradient text-white hover:shadow-[0_8px_24px_rgba(180,83,9,0.25)] hover:scale-[1.01] active:scale-[0.99]'
                  }
                `}
              >
                {isLoading ? (
                  <>
                    <div className="w-5 h-5 border-2 border-black/30 border-t-black rounded-full animate-spin" />
                    {activeTab === 'dataset' ? 'Downloading Dataset...' : 'Uploading...'}
                  </>
                ) : (
                  <>
                    <Film className="w-5 h-5" />
                    Summarize Reviews
                    <ChevronRight className="w-5 h-5" />
                  </>
                )}
              </button>
            </div>


          </div>
        )}
      </div>
    </>
  )
}
