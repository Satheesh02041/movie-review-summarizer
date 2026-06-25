import { Link, useLocation } from 'react-router-dom'
import { Film, Upload, FileText } from 'lucide-react'
import useReviewStore from '../store/reviewStore'

const steps = [
  { path: '/', label: 'Home', icon: Upload },

  { path: '/summary', label: 'Summary', icon: FileText },
]

export default function Navbar() {
  const location = useLocation()
  const status = useReviewStore((s) => s.status)

  return (
    <nav className="fixed top-0 left-0 right-0 z-50 glass-card rounded-none border-x-0 border-t-0 border-b border-cinema-border/60">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Logo */}
          <Link to="/" className="flex items-center gap-3 group">
            <div className="w-9 h-9 rounded-xl bg-gold-gradient flex items-center justify-center shadow-lg group-hover:scale-105 transition-transform">
              <Film className="w-5 h-5 text-black" strokeWidth={2.5} />
            </div>
            <div>
              <span className="font-display font-bold text-xl gold-text">CineSum</span>
              <span className="hidden sm:block text-xs text-cinema-muted -mt-0.5">Movie Review Summarizer</span>
            </div>
          </Link>

          {/* Nav Steps */}
          <div className="flex items-center gap-1">
            {steps.map((step, idx) => {
              const isActive = location.pathname === step.path
              const Icon = step.icon
              return (
                <Link
                  key={step.path}
                  to={step.path}
                  id={`nav-${step.label.toLowerCase()}`}
                  className={`
                    flex items-center gap-2 px-3 py-2 rounded-lg text-sm font-medium transition-all
                    ${isActive
                      ? 'bg-cinema-gold/10 text-cinema-gold border border-cinema-gold/20'
                      : 'text-cinema-muted hover:text-cinema-text hover:bg-stone-500/5'
                    }
                  `}
                >
                  <Icon className="w-4 h-4" />
                  <span className="hidden md:inline">{step.label}</span>
                </Link>
              )
            })}
          </div>

          {/* Status Pill */}
          {status !== 'idle' && (
            <div className={`
              flex items-center gap-2 px-3 py-1.5 rounded-full text-xs font-semibold border
              ${status === 'running' ? 'bg-cinema-gold/10 border-cinema-gold/20 text-cinema-gold' : ''}
              ${status === 'complete' ? 'bg-emerald-500/10 border-emerald-500/20 text-emerald-700' : ''}
              ${status === 'error' ? 'bg-rose-500/10 border-rose-500/20 text-rose-700' : ''}
              ${status === 'pending' ? 'bg-amber-500/10 border-amber-500/20 text-amber-700' : ''}
            `}>
              <span className={`w-1.5 h-1.5 rounded-full ${status === 'running' ? 'bg-cinema-gold animate-pulse' : status === 'complete' ? 'bg-emerald-500' : status === 'error' ? 'bg-rose-500' : 'bg-amber-500'}`} />
              {status === 'running' ? 'Processing...' : status === 'complete' ? 'Complete' : status === 'error' ? 'Error' : 'Ready'}
            </div>
          )}
        </div>
      </div>
    </nav>
  )
}
