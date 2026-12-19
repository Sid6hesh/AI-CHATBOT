/** @type {import('tailwindcss').Config} */
export default {
  content: [
    './index.html',
    './src/**/*.{js,jsx,ts,tsx}',
  ],
  theme: {
    extend: {
      colors: {
        // Brand palette
        neon: {
          green:  '#00ff88',
          'green-dim': '#00cc6a',
          purple: '#a855f7',
          'purple-dim': '#7c3aed',
        },
        surface: {
          900: '#050810',
          800: '#0a0f1e',
          700: '#0f1629',
          600: '#141d35',
          500: '#1a2540',
          400: '#202d4a',
        },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
        mono: ['JetBrains Mono', 'Fira Code', 'monospace'],
      },
      animation: {
        'pulse-slow':   'pulse 3s cubic-bezier(0.4,0,0.6,1) infinite',
        'fade-in':      'fadeIn 0.3s ease-out',
        'slide-up':     'slideUp 0.3s ease-out',
        'typing-dot':   'typingDot 1.4s ease-in-out infinite',
      },
      keyframes: {
        fadeIn:    { from: { opacity: 0 },              to: { opacity: 1 } },
        slideUp:   { from: { opacity: 0, transform: 'translateY(12px)' }, to: { opacity: 1, transform: 'translateY(0)' } },
        typingDot: {
          '0%, 60%, 100%': { transform: 'translateY(0)',    opacity: 0.4 },
          '30%':           { transform: 'translateY(-6px)', opacity: 1   },
        },
      },
      backgroundImage: {
        'grid-pattern': `linear-gradient(rgba(0,255,136,0.03) 1px, transparent 1px),
                         linear-gradient(90deg, rgba(0,255,136,0.03) 1px, transparent 1px)`,
      },
      backgroundSize: {
        'grid': '32px 32px',
      },
    },
  },
  plugins: [],
}
