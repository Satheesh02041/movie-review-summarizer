import { useState, useEffect, useRef } from 'react'

export default function StreamingText({ text = '', speed = 25, className = '', onComplete }) {
  const [displayedText, setDisplayedText] = useState('')
  const indexRef = useRef(0)
  const tokensRef = useRef([])
  const timerRef = useRef(null)

  useEffect(() => {
    // Clear any existing timer
    if (timerRef.current) {
      clearTimeout(timerRef.current)
    }

    if (!text) {
      setDisplayedText('')
      return
    }

    // Split text by word boundary/whitespace.
    // regex (\s+) preserves whitespace (newlines, spaces, etc.) in the tokens array.
    const tokens = text.split(/(\s+)/).filter((token) => token !== '')
    tokensRef.current = tokens
    indexRef.current = 0
    setDisplayedText('')

    const stream = () => {
      if (indexRef.current >= tokensRef.current.length) {
        if (onComplete) onComplete()
        return
      }

      const nextToken = tokensRef.current[indexRef.current]
      setDisplayedText((prev) => prev + nextToken)
      indexRef.current++

      // Whitespace is rendered immediately (speed 0) to avoid slow spacing,
      // while actual word tokens are paced at `speed` ms.
      const isWhitespace = /^\s+$/.test(nextToken)
      const nextSpeed = isWhitespace ? 0 : speed

      timerRef.current = setTimeout(stream, nextSpeed)
    }

    stream()

    return () => {
      if (timerRef.current) {
        clearTimeout(timerRef.current)
      }
    }
  }, [text, speed])

  return <span className={className} style={{ whiteSpace: 'pre-wrap' }}>{displayedText}</span>
}
