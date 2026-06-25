import { useCallback, useState } from 'react'
import { useDropzone } from 'react-dropzone'
import { Upload, FileText, Table, Code2, File } from 'lucide-react'

const FILE_ICONS = {
  csv: Table,
  xlsx: Table,
  xls: Table,
  json: Code2,
  txt: FileText,
}

export default function FileDropzone({ onFileAccepted }) {
  const [dragActive, setDragActive] = useState(false)
  const [selectedFile, setSelectedFile] = useState(null)

  const onDrop = useCallback((acceptedFiles) => {
    const file = acceptedFiles[0]
    if (file) {
      setSelectedFile(file)
      onFileAccepted(file)
    }
    setDragActive(false)
  }, [onFileAccepted])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'text/csv': ['.csv'],
      'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': ['.xlsx'],
      'application/vnd.ms-excel': ['.xls'],
      'application/json': ['.json'],
      'text/plain': ['.txt'],
    },
    maxFiles: 1,
    onDragEnter: () => setDragActive(true),
    onDragLeave: () => setDragActive(false),
  })

  const ext = selectedFile?.name?.split('.').pop()?.toLowerCase()
  const FileIcon = FILE_ICONS[ext] || File

  return (
    <div
      {...getRootProps()}
      id="file-dropzone"
      className={`
        relative border-2 border-dashed rounded-2xl p-10 text-center cursor-pointer
        transition-all duration-300 group
        ${isDragActive || dragActive
          ? 'border-cinema-gold bg-cinema-gold/5 dropzone-active'
          : selectedFile
            ? 'border-green-500/40 bg-green-500/5'
            : 'border-cinema-border hover:border-cinema-gold/40 hover:bg-white/[0.02]'
        }
      `}
    >
      <input {...getInputProps()} />

      {/* Animated glow bg */}
      {isDragActive && (
        <div className="absolute inset-0 rounded-2xl bg-cinema-gold/5 animate-pulse pointer-events-none" />
      )}

      <div className="flex flex-col items-center gap-4">
        {selectedFile ? (
          <>
            <div className="w-16 h-16 rounded-2xl bg-green-500/10 border border-green-500/20 flex items-center justify-center">
              <FileIcon className="w-8 h-8 text-green-400" />
            </div>
            <div>
              <p className="text-green-400 font-semibold text-lg">{selectedFile.name}</p>
              <p className="text-cinema-muted text-sm mt-1">
                {(selectedFile.size / 1024).toFixed(1)} KB · Click to change
              </p>
            </div>
          </>
        ) : (
          <>
            <div className={`
              w-16 h-16 rounded-2xl border flex items-center justify-center transition-all
              ${isDragActive
                ? 'border-cinema-gold bg-cinema-gold/10'
                : 'border-cinema-border bg-cinema-surface group-hover:border-cinema-gold/30'
              }
            `}>
              <Upload className={`w-7 h-7 transition-colors ${isDragActive ? 'text-cinema-gold' : 'text-cinema-muted group-hover:text-cinema-gold'}`} />
            </div>
            <div>
              <p className="text-cinema-text font-semibold text-lg">
                {isDragActive ? '✨ Drop it here!' : 'Drop your review file'}
              </p>
              <p className="text-cinema-muted text-sm mt-1">
                or <span className="text-cinema-gold font-medium">click to browse</span>
              </p>
            </div>
            <div className="flex flex-wrap gap-2 justify-center">
              {['CSV', 'XLSX', 'JSON', 'TXT'].map((fmt) => (
                <span
                  key={fmt}
                  className="px-3 py-1 rounded-full border border-cinema-border text-xs text-cinema-muted font-mono"
                >
                  .{fmt.toLowerCase()}
                </span>
              ))}
            </div>
          </>
        )}
      </div>
    </div>
  )
}
