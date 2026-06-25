/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
        display: ['Outfit', 'system-ui', 'sans-serif'],
      },
      colors: {
        cinema: {
          bg: '#FAF9F6',
          surface: 'rgba(255, 255, 255, 0.65)',
          card: 'rgba(255, 255, 255, 0.45)',
          border: 'rgba(255, 255, 255, 0.6)',
          gold: '#B45309', 
          amber: '#F59E0B',
          red: '#E11D48',
          rose: '#FDA4AF',
          peach: '#FDBA74',
          sage: '#86EFAC',
          muted: '#78716C',
          text: '#1C1917',
        }
      },
      backgroundImage: {
        'cinema-gradient': 'linear-gradient(135deg, #FAF9F6 0%, #FDFBF7 50%, #F5F3EF 100%)',
        'gold-gradient': 'linear-gradient(135deg, #FBBF24, #D97706)',
        'green-gradient': 'linear-gradient(135deg, #4ADE80, #15803D)',
        'red-gradient': 'linear-gradient(135deg, #FB7185, #BE123C)',
      },
      animation: {
        'pulse-slow': 'pulse 3s cubic-bezier(0.4, 0, 0.6, 1) infinite',
        'shimmer': 'shimmer 2s linear infinite',
        'fade-in': 'fadeIn 0.5s ease-out',
        'slide-up': 'slideUp 0.4s ease-out',
        'marquee': 'marquee 40s linear infinite',
        'marquee-reverse': 'marquee-reverse 40s linear infinite',
      },
      keyframes: {
        shimmer: {
          '0%': { backgroundPosition: '-200% 0' },
          '100%': { backgroundPosition: '200% 0' },
        },
        fadeIn: {
          '0%': { opacity: '0' },
          '100%': { opacity: '1' },
        },
        slideUp: {
          '0%': { opacity: '0', transform: 'translateY(20px)' },
          '100%': { opacity: '1', transform: 'translateY(0)' },
        },
        marquee: {
          '0%': { transform: 'translateX(0%)' },
          '100%': { transform: 'translateX(-50%)' },
        },
        'marquee-reverse': {
          '0%': { transform: 'translateX(-50%)' },
          '100%': { transform: 'translateX(0%)' },
        },
      },
    },
  },
  plugins: [],
}
