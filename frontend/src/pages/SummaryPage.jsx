import { useNavigate } from 'react-router-dom'
import { RefreshCw, Film, ThumbsUp, ThumbsDown, HelpCircle, Sparkles, BarChart2, Quote } from 'lucide-react'
import useReviewStore from '../store/reviewStore'
import StreamingText from '../components/StreamingText'

const VERDICT_CONFIG = {
  WATCH: {
    gradient: 'from-emerald-500/10 via-emerald-500/5 to-transparent',
    border: 'border-emerald-500/20',
    glow: 'shadow-[0_10px_30px_rgba(16,185,129,0.05)]',
    iconBg: 'bg-emerald-500/10',
    iconBorder: 'border-emerald-500/20',
    textColor: 'text-emerald-700',
    badgeBg: 'bg-emerald-500/10',
    badgeBorder: 'border-emerald-500/20',
    Icon: ThumbsUp,
  },
  SKIP: {
    gradient: 'from-rose-500/10 via-rose-500/5 to-transparent',
    border: 'border-rose-500/20',
    glow: 'shadow-[0_10px_30px_rgba(244,63,94,0.05)]',
    iconBg: 'bg-rose-500/10',
    iconBorder: 'border-rose-500/20',
    textColor: 'text-rose-700',
    badgeBg: 'bg-rose-500/10',
    badgeBorder: 'border-rose-500/20',
    Icon: ThumbsDown,
  },
  MIXED: {
    gradient: 'from-amber-500/10 via-amber-500/5 to-transparent',
    border: 'border-amber-500/20',
    glow: 'shadow-[0_10px_30px_rgba(245,158,11,0.05)]',
    iconBg: 'bg-amber-500/10',
    iconBorder: 'border-amber-500/20',
    textColor: 'text-amber-700',
    badgeBg: 'bg-amber-500/10',
    badgeBorder: 'border-amber-500/20',
    Icon: HelpCircle,
  },
}

export default function SummaryPage() {
  const navigate = useNavigate()
  const { summary, conciseSummary, watchRecommendation, movieName, reviewCount, reset } = useReviewStore()

  if (!summary || !conciseSummary) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center animate-fade-in-up">
          <p className="text-cinema-muted mb-4">No summary available yet.</p>
          <button onClick={() => navigate('/')} className="text-cinema-gold hover:underline">
            ← Go back to home
          </button>
        </div>
      </div>
    )
  }

  const verdict = watchRecommendation?.verdict || 'MIXED'
  const config = VERDICT_CONFIG[verdict] || VERDICT_CONFIG.MIXED
  const VerdictIcon = config.Icon
  const g_stats = summary?.global_stats || {}

  // Use AI analysis stats for the sentiment distribution
  const stats = summary?.ai_analysis?.stats || {}
  const aspectDist = summary?.aspect_distribution || {}

  const handleNewAnalysis = () => {
    reset()
    navigate('/')
  }

  return (
    <div className="min-h-screen px-4 py-12">
      <div className="max-w-3xl mx-auto">

        {/* ── Header ─────────────────────────────────────────────── */}
        <div className="text-center mb-10 animate-fade-in-up">
          <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full border border-cinema-gold/20 bg-cinema-gold/5 text-cinema-gold text-sm font-medium mb-4">
            <Sparkles className="w-4 h-4" />
            Analysis Complete
          </div>
          <h1 className="font-display font-black text-4xl sm:text-5xl text-cinema-text mb-3">
            {movieName ? (
              <span className="gold-text">{movieName}</span>
            ) : (
              <>Review <span className="gold-text">Summary</span></>
            )}
          </h1>
          <p className="text-cinema-muted text-base">
            Analysed <span className="text-cinema-gold font-semibold">{(g_stats?.total_reviews || reviewCount).toLocaleString()}</span> reviews
            {g_stats?.spoiler_count > 0 && (
              <span className="text-emerald-700"> · {g_stats.spoiler_count} spoilers removed</span>
            )}
            {g_stats?.profanity_count > 0 && (
              <span className="text-amber-700 font-medium"> · {g_stats.profanity_count} cleaned</span>
            )}
          </p>
        </div>

        {/* ── Hero Summary Sentence ──────────────────────────────── */}
        <div className="glass-card p-8 mb-8 animate-fade-in-up border border-cinema-gold/20 shadow-[0_0_40px_rgba(245,200,66,0.07)]">
          <div className="flex items-center gap-3 mb-5">
            <div className="w-10 h-10 rounded-xl bg-cinema-gold/10 border border-cinema-gold/20 flex items-center justify-center flex-shrink-0">
              <Quote className="w-5 h-5 text-cinema-gold" />
            </div>
            <div className="text-left">
              <h2 className="font-display font-bold text-lg text-cinema-text">AI Summary</h2>
              <p className="text-cinema-muted text-xs font-semibold">Consensus verdict from all reviews</p>
            </div>
          </div>
          <p className="text-cinema-text text-xl font-medium leading-relaxed italic border-l-2 border-cinema-gold/40 pl-5">
            <StreamingText text={`"${conciseSummary}"`} speed={22} />
          </p>
        </div>

        {/* ── Watch Recommendation Card ──────────────────────────── */}
        <div
          className={`
            rounded-2xl border ${config.border} ${config.glow}
            bg-gradient-to-br ${config.gradient}
            p-6 mb-8 animate-fade-in-up glass-card
          `}
        >
          <div className="flex flex-col sm:flex-row items-center gap-5">
            <div className={`w-16 h-16 rounded-2xl ${config.iconBg} border ${config.iconBorder} flex items-center justify-center flex-shrink-0`}>
              <span className="text-3xl">{watchRecommendation?.emoji || '🎬'}</span>
            </div>
            <div className="text-center sm:text-left flex-1">
              <div className={`inline-flex items-center gap-2 px-3 py-1 rounded-full ${config.badgeBg} border ${config.badgeBorder} ${config.textColor} text-xs font-bold uppercase tracking-wider mb-2`}>
                <VerdictIcon className="w-3.5 h-3.5" />
                {watchRecommendation?.label || 'Analysis'}
              </div>
              <p className="text-cinema-text text-base font-medium leading-relaxed">
                {watchRecommendation?.reason ? (
                  <StreamingText text={watchRecommendation.reason} speed={25} />
                ) : (
                  'Review analysis complete.'
                )}
              </p>
            </div>
          </div>
        </div>

        {/* ── Sentiment Distribution ─────────────────────────────── */}
        {(stats.positive_pct > 0 || stats.neutral_pct > 0 || stats.negative_pct > 0) && (
          <div className="glass-card p-6 mb-8 border border-cinema-border/60 animate-fade-in-up">
            <div className="flex items-center gap-3 mb-5 border-b border-cinema-border/40 pb-4">
              <div className="w-9 h-9 rounded-lg bg-cinema-gold/10 border border-cinema-gold/20 flex items-center justify-center">
                <BarChart2 className="w-4 h-4 text-cinema-gold" />
              </div>
              <div className="text-left">
                <h3 className="text-cinema-text font-display font-bold text-base">Sentiment Distribution</h3>
                <p className="text-cinema-muted text-xs">Review breakdown by audience reaction</p>
              </div>
            </div>

            {/* Stacked Bar */}
            <div className="h-6 w-full bg-stone-500/10 rounded-full overflow-hidden flex border border-cinema-border/50 mb-5">
              {stats.positive_pct > 0 && (
                <div
                  className="h-full bg-emerald-500 flex items-center justify-center text-[10px] font-black text-white progress-bar-fill"
                  style={{ width: `${stats.positive_pct}%` }}
                  title={`Positive: ${stats.positive_pct}%`}
                >
                  {stats.positive_pct >= 12 ? `${Math.round(stats.positive_pct)}%` : ''}
                </div>
              )}
              {stats.neutral_pct > 0 && (
                <div
                  className="h-full bg-stone-300 flex items-center justify-center text-[10px] font-black text-stone-800 progress-bar-fill"
                  style={{ width: `${stats.neutral_pct}%` }}
                  title={`Neutral: ${stats.neutral_pct}%`}
                >
                  {stats.neutral_pct >= 12 ? `${Math.round(stats.neutral_pct)}%` : ''}
                </div>
              )}
              {stats.negative_pct > 0 && (
                <div
                  className="h-full bg-rose-500 flex items-center justify-center text-[10px] font-black text-white progress-bar-fill"
                  style={{ width: `${stats.negative_pct}%` }}
                  title={`Negative: ${stats.negative_pct}%`}
                >
                  {stats.negative_pct >= 12 ? `${Math.round(stats.negative_pct)}%` : ''}
                </div>
              )}
            </div>

            {/* Legend */}
            <div className="grid grid-cols-3 gap-3">
              <div className="p-3 rounded-xl bg-emerald-500/5 border border-emerald-500/10 text-center">
                <div className="text-[10px] text-cinema-muted font-bold tracking-wider uppercase mb-1">Positive</div>
                <div className="text-base font-bold text-emerald-700">
                  {stats.positive_count} <span className="text-[10px] text-cinema-muted font-normal uppercase">revs</span>
                </div>
              </div>
              <div className="p-3 rounded-xl bg-stone-500/5 border border-stone-500/10 text-center">
                <div className="text-[10px] text-cinema-muted font-bold tracking-wider uppercase mb-1">Neutral</div>
                <div className="text-base font-bold text-stone-600">
                  {stats.neutral_count} <span className="text-[10px] text-cinema-muted font-normal uppercase">revs</span>
                </div>
              </div>
              <div className="p-3 rounded-xl bg-rose-500/5 border border-rose-500/10 text-center">
                <div className="text-[10px] text-cinema-muted font-bold tracking-wider uppercase mb-1">Negative</div>
                <div className="text-base font-bold text-rose-700">
                  {stats.negative_count} <span className="text-[10px] text-cinema-muted font-normal uppercase">revs</span>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* ── Aspect Mentions ────────────────────────────────────── */}
        {Object.entries(aspectDist).length > 0 && (
          <div className="glass-card p-6 mb-8 border border-cinema-border/60 animate-fade-in-up">
            <h3 className="text-cinema-text font-display font-bold text-base mb-4">Most Discussed Aspects</h3>
            <div className="flex flex-wrap gap-2">
              {Object.entries(aspectDist)
                .sort((a, b) => b[1] - a[1])
                .slice(0, 8)
                .map(([aspect, count]) => (
                  <span
                    key={aspect}
                    className="px-3 py-1.5 rounded-full bg-cinema-surface border border-cinema-border/60 text-cinema-text text-xs font-semibold capitalize"
                  >
                    {aspect} <span className="text-cinema-gold ml-1">{count}</span>
                  </span>
                ))}
            </div>
          </div>
        )}

        {/* ── Action Bar ─────────────────────────────────────────── */}
        <div className="animate-fade-in-up">
          <button
            id="btn-new-analysis"
            onClick={handleNewAnalysis}
            className="w-full py-4 rounded-xl bg-gold-gradient text-white font-display font-bold text-base flex items-center justify-center gap-3 hover:shadow-[0_8px_24px_rgba(180,83,9,0.25)] hover:scale-[1.01] active:scale-[0.99] transition-all duration-300"
          >
            <RefreshCw className="w-5 h-5" />
            Analyze Another Movie
          </button>
        </div>

      </div>
    </div>
  )
}
