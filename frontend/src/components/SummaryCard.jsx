import StreamingText from './StreamingText'

export default function SummaryCard({ type, text, count, percentage }) {
  const config = {
    good: {
      icon: '✅',
      label: 'GOOD ASPECTS',
      accentColor: '#22c55e',
      bgGradient: 'from-green-500/10 to-green-500/5',
      borderColor: 'border-green-500/25',
      textColor: 'text-green-400',
      badgeBg: 'bg-green-500/15',
    },
    neutral: {
      icon: '⚪',
      label: 'NEUTRAL ASPECTS',
      accentColor: '#94a3b8',
      bgGradient: 'from-slate-500/10 to-slate-500/5',
      borderColor: 'border-slate-500/25',
      textColor: 'text-slate-300',
      badgeBg: 'bg-slate-500/15',
    },
    bad: {
      icon: '❌',
      label: 'BAD ASPECTS',
      accentColor: '#ef4444',
      bgGradient: 'from-red-500/10 to-red-500/5',
      borderColor: 'border-red-500/25',
      textColor: 'text-red-400',
      badgeBg: 'bg-red-500/15',
    },
  }

  const c = config[type] || config.neutral

  return (
    <div
      className={`
        rounded-2xl border ${c.borderColor} bg-gradient-to-br ${c.bgGradient}
        p-6 glass-card-hover animate-fade-in-up
      `}
    >
      {/* Header */}
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-3">
          <span className="text-2xl">{c.icon}</span>
          <h3 className={`font-display font-bold text-sm tracking-widest uppercase ${c.textColor}`}>
            {c.label}
          </h3>
        </div>
        {percentage !== undefined && (
          <span className={`${c.badgeBg} ${c.textColor} text-xs font-bold px-3 py-1 rounded-full`}>
            {percentage}%
          </span>
        )}
      </div>

      {/* Summary text */}
      <p className="text-cinema-text leading-relaxed text-base">
        {text ? (
          <StreamingText text={text} speed={25} />
        ) : (
          'No significant aspects detected.'
        )}
      </p>

      {/* Footer */}
      {count !== undefined && (
        <div className="mt-4 pt-4 border-t border-white/5 flex items-center gap-2">
          <span className="text-cinema-muted text-xs">Based on</span>
          <span className={`${c.textColor} text-xs font-semibold`}>{count.toLocaleString()} reviews</span>
        </div>
      )}
    </div>
  )
}
