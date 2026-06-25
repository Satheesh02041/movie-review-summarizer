
const COMPANIES = [
  "Warner Bros. Pictures",
  "Paramount Pictures",
  "Universal Pictures",
  "Walt Disney Studios",
  "Columbia Pictures",
  "20th Century Studios",
  "Metro-Goldwyn-Mayer",
  "Lionsgate Films",
  "DreamWorks Pictures",
  "New Line Cinema",
  "Legendary Pictures",
  "A24",
  "Focus Features"
]

// Duplicate the array to ensure seamless infinite scrolling
const MARQUEE_ITEMS = [...COMPANIES, ...COMPANIES]

export default function BackgroundAnimation() {
  return (
    <div className="fixed inset-0 overflow-hidden pointer-events-none -z-10 bg-cinema-bg">
      {/* Liquid Blobs Backdrop */}
      <div className="absolute inset-0 overflow-hidden filter blur-[100px] opacity-[0.55] mix-blend-multiply">
        {/* Blob 1: Cinema Gold (Oscars & Spotlights) */}
        <div className="absolute top-[-5%] left-[-5%] w-[55vw] h-[55vw] max-w-[600px] max-h-[600px] bg-amber-200/55 rounded-full animate-blob-1" />
        
        {/* Blob 2: Red Carpet Velvet / Rose */}
        <div className="absolute top-[35%] right-[-5%] w-[60vw] h-[60vw] max-w-[650px] max-h-[650px] bg-rose-200/60 rounded-full animate-blob-2" />
        
        {/* Blob 3: Sunset Peach */}
        <div className="absolute bottom-[-10%] left-[10%] w-[50vw] h-[50vw] max-w-[550px] max-h-[550px] bg-orange-200/50 rounded-full animate-blob-3" />
        
        {/* Blob 4: Vintage Film Sage */}
        <div className="absolute top-[20%] left-[35%] w-[52vw] h-[52vw] max-w-[580px] max-h-[580px] bg-emerald-100/55 rounded-full animate-blob-4" />
      </div>

      {/* Hollywood Studio Name Scrolling Marquees */}
      <div className="absolute inset-0 flex flex-col justify-between py-12 opacity-[0.035]">
        {/* Row 1 - Scrolling Right */}
        <div className="flex whitespace-nowrap overflow-hidden">
          <div className="animate-marquee flex gap-12 text-6xl md:text-8xl font-display font-black tracking-tighter text-cinema-text">
            {MARQUEE_ITEMS.map((company, i) => (
              <span key={`r1-${i}`}>{company}</span>
            ))}
          </div>
        </div>
        
        {/* Row 2 - Scrolling Left */}
        <div className="flex whitespace-nowrap overflow-hidden">
          <div className="animate-marquee-reverse flex gap-12 text-5xl md:text-7xl font-display font-black tracking-tighter text-cinema-text">
            {MARQUEE_ITEMS.map((company, i) => (
              <span key={`r2-${i}`}>{company}</span>
            ))}
          </div>
        </div>

        {/* Row 3 - Scrolling Right */}
        <div className="flex whitespace-nowrap overflow-hidden">
          <div className="animate-marquee flex gap-12 text-7xl md:text-9xl font-display font-black tracking-tighter text-cinema-text" style={{ animationDuration: '60s' }}>
            {MARQUEE_ITEMS.map((company, i) => (
              <span key={`r3-${i}`}>{company}</span>
            ))}
          </div>
        </div>
      </div>
      
      {/* Soft gradient overlays to blend into context */}
      <div className="absolute inset-0 bg-gradient-to-b from-cinema-bg via-transparent to-cinema-bg pointer-events-none" />
      <div className="absolute inset-0 bg-gradient-to-r from-cinema-bg via-transparent to-cinema-bg pointer-events-none" />
    </div>
  )
}
