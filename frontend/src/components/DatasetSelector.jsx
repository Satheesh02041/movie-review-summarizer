import { useState, useEffect, useRef, useMemo } from 'react'
import { Search, Database, ChevronDown, Film, X, Loader2 } from 'lucide-react'
import axios from 'axios'

export default function DatasetSelector({ onDatasetSelected, onDropdownOpenChange }) {
  const [datasets, setDatasets] = useState([])
  const [loading, setLoading] = useState(true)
  const [searchQuery, setSearchQuery] = useState('')
  const [isOpen, setIsOpen] = useState(false)
  const [selected, setSelected] = useState(null)
  const dropdownRef = useRef(null)
  const inputRef = useRef(null)

  // Notify parent of dropdown open state changes
  useEffect(() => {
    if (onDropdownOpenChange) {
      onDropdownOpenChange(isOpen)
    }
  }, [isOpen, onDropdownOpenChange])

  // Fetch datasets on mount
  useEffect(() => {
    const fetchDatasets = async () => {
      try {
        const { data } = await axios.get('/api/datasets')
        setDatasets(data)
      } catch (err) {
        console.error('Failed to fetch datasets:', err)
      } finally {
        setLoading(false)
      }
    }
    fetchDatasets()
  }, [])

  // Close dropdown on outside click
  useEffect(() => {
    const handleClickOutside = (e) => {
      if (dropdownRef.current && !dropdownRef.current.contains(e.target)) {
        setIsOpen(false)
      }
    }
    document.addEventListener('mousedown', handleClickOutside)
    return () => document.removeEventListener('mousedown', handleClickOutside)
  }, [])

  // Filter datasets by search query
  const filtered = useMemo(() => {
    if (!searchQuery.trim()) return datasets
    const q = searchQuery.toLowerCase()
    return datasets.filter((d) => d.name.toLowerCase().includes(q))
  }, [datasets, searchQuery])

  const handleSelect = (dataset) => {
    setSelected(dataset)
    setSearchQuery('')
    setIsOpen(false)
    onDatasetSelected(dataset)
  }

  const handleClear = (e) => {
    e.stopPropagation()
    setSelected(null)
    setSearchQuery('')
    onDatasetSelected(null)
  }

  const handleInputChange = (e) => {
    setSearchQuery(e.target.value)
    if (!isOpen) setIsOpen(true)
  }

  const handleInputFocus = () => {
    setIsOpen(true)
  }

  // Extract year from name like "Movie Name 2024"
  const extractYear = (name) => {
    const match = name.match(/\b(19|20)\d{2}\b/)
    return match ? match[0] : null
  }

  const extractTitle = (name) => {
    return name.replace(/\s+(19|20)\d{2}\s*$/, '').trim()
  }

  return (
    <div className="relative z-20" ref={dropdownRef}>
      {/* ── Selected state ─────────────────────────────────────── */}
      {selected && !isOpen ? (
        <div
          id="dataset-selected"
          onClick={() => setIsOpen(true)}
          className="flex items-center gap-3 px-4 py-3.5 rounded-xl bg-cinema-surface border border-cinema-gold/30 cursor-pointer group hover:border-cinema-gold/50 transition-all"
        >
          <div className="w-10 h-10 rounded-lg bg-cinema-gold/10 border border-cinema-gold/20 flex items-center justify-center flex-shrink-0">
            <Film className="w-5 h-5 text-cinema-gold" />
          </div>
          <div className="flex-1 min-w-0">
            <p className="text-cinema-text font-semibold truncate text-sm">
              {extractTitle(selected.name)}
            </p>
            <p className="text-cinema-muted text-xs">
              {extractYear(selected.name) && `(${extractYear(selected.name)}) · `}
              Google Drive Dataset · Click to change
            </p>
          </div>
          <button
            id="btn-clear-dataset"
            onClick={handleClear}
            className="p-1.5 rounded-lg hover:bg-white/5 text-cinema-muted hover:text-cinema-text transition-all"
            title="Clear selection"
          >
            <X className="w-4 h-4" />
          </button>
        </div>
      ) : (
        /* ── Search input ─────────────────────────────────────── */
        <div className="relative">
          <div className="absolute left-3.5 top-1/2 -translate-y-1/2 pointer-events-none">
            {loading ? (
              <Loader2 className="w-4.5 h-4.5 text-cinema-muted animate-spin" />
            ) : (
              <Search className="w-4.5 h-4.5 text-cinema-muted" />
            )}
          </div>
          <input
            ref={inputRef}
            id="dataset-search-input"
            type="text"
            value={searchQuery}
            onChange={handleInputChange}
            onFocus={handleInputFocus}
            placeholder={
              loading
                ? 'Loading datasets...'
                : `Search ${datasets.length.toLocaleString()} movie datasets...`
            }
            disabled={loading}
            className="w-full bg-cinema-surface border border-cinema-border rounded-xl pl-10 pr-10 py-3.5 text-cinema-text text-sm focus:outline-none focus:border-cinema-gold/50 transition-colors placeholder:text-cinema-muted/50 disabled:opacity-50"
          />
          <div className="absolute right-3.5 top-1/2 -translate-y-1/2 pointer-events-none">
            <ChevronDown className={`w-4 h-4 text-cinema-muted transition-transform ${isOpen ? 'rotate-180' : ''}`} />
          </div>
        </div>
      )}

      {/* ── Dropdown menu ─────────────────────────────────────── */}
      {isOpen && !loading && (
        <div className="absolute z-50 mt-2 w-full max-h-72 overflow-y-auto rounded-xl bg-white border border-stone-200/80 shadow-xl shadow-stone-200/30 animate-fade-in-up">
          {filtered.length === 0 ? (
            <div className="px-4 py-8 text-center">
              <Database className="w-8 h-8 text-cinema-muted/40 mx-auto mb-2" />
              <p className="text-cinema-muted text-sm">
                {searchQuery
                  ? `No movies matching "${searchQuery}"`
                  : 'No datasets available'
                }
              </p>
            </div>
          ) : (
            <>
              {/* Result count */}
              <div className="px-3 py-2 border-b border-stone-100 sticky top-0 bg-white/95 backdrop-blur-sm z-10">
                <span className="text-cinema-muted text-xs font-medium">
                  {searchQuery
                    ? `${filtered.length} result${filtered.length !== 1 ? 's' : ''}`
                    : `${datasets.length.toLocaleString()} datasets available`
                  }
                </span>
              </div>

              {/* Dataset list */}
              {filtered.slice(0, 100).map((dataset, idx) => {
                const year = extractYear(dataset.name)
                const title = extractTitle(dataset.name)
                const isSelected = selected?.file_id === dataset.file_id

                return (
                  <button
                    key={dataset.file_id}
                    id={`dataset-option-${idx}`}
                    onClick={() => handleSelect(dataset)}
                    className={`w-full flex items-center gap-3 px-3 py-2.5 text-left hover:bg-stone-50 transition-colors ${
                      isSelected ? 'bg-cinema-gold/5 border-l-2 border-cinema-gold' : 'border-l-2 border-transparent'
                    }`}
                  >
                    <div className="w-8 h-8 rounded-lg bg-stone-50 border border-stone-200/60 flex items-center justify-center flex-shrink-0">
                      <Film className="w-4 h-4 text-cinema-muted" />
                    </div>
                    <div className="flex-1 min-w-0">
                      <p className="text-cinema-text text-sm font-medium truncate">{title}</p>
                      {year && (
                        <p className="text-cinema-muted text-xs">{year}</p>
                      )}
                    </div>
                  </button>
                )
              })}

              {/* Show "more" indicator */}
              {filtered.length > 100 && (
                <div className="px-3 py-2.5 text-center border-t border-stone-100">
                  <span className="text-cinema-muted text-xs">
                    Type to narrow down {filtered.length - 100} more results...
                  </span>
                </div>
              )}
            </>
          )}
        </div>
      )}
    </div>
  )
}
