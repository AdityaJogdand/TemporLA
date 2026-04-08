/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        background: '#0A0F1E', // Midnight Matte
        'surface-premium': '#111827', // Matte Secondary
        'surface-card': '#1E293B', // Matte Card
        'primary': '#6366F1',
        'primary-medium': '#4F46E5',
        'primary-dark': '#4338CA',
        'primary-light': '#818CF8',
        'secondary': '#64748B',
        'secondary-dark': '#475569',
        'secondary-light': '#94A3B8',
        'accent-teal': '#14B8A6',
        'accent-violet': '#8B5CF6',
        'accent-rose': '#F43F5E',
        'border-primary': 'rgba(99, 102, 241, 0.2)',
        'border-white': 'rgba(255, 255, 255, 0.05)',
        'content-main': '#F8FAFC',
        'content-muted': '#94A3B8',
        'content-subtle': '#64748B',
      },
      fontFamily: {
        sans: ['Inter', 'sans-serif'],
        display: ['Outfit', 'sans-serif'],
      },
      boxShadow: {
        'soft': '0 1px 3px rgba(0, 0, 0, 0.1)',
        'premium': '0 10px 15px -3px rgba(0, 0, 0, 0.3), 0 4px 6px -2px rgba(0, 0, 0, 0.1)',
        'inner-glow': 'inset 0 0 0 1px rgba(255, 255, 255, 0.05)',
      },
      animation: {
        'fadeIn': 'fadeIn 0.5s ease-out forwards',
        'slideUp': 'slideUp 0.6s cubic-bezier(0.16, 1, 0.3, 1) forwards',
        'scaleIn': 'scaleIn 0.4s cubic-bezier(0.16, 1, 0.3, 1) forwards',
      },
      keyframes: {
        fadeIn: {
          '0%': { opacity: '0' },
          '100%': { opacity: '1' },
        },
        slideUp: {
          '0%': { opacity: '0', transform: 'translateY(20px)' },
          '100%': { opacity: '1', transform: 'translateY(0)' },
        },
        scaleIn: {
          '0%': { opacity: '0', transform: 'scale(0.95)' },
          '100%': { opacity: '1', transform: 'scale(1)' },
        }
      }
    },
  },
  plugins: [],
}
