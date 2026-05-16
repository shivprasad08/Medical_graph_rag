/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      fontFamily: {
        sans: ['IBM Plex Sans', 'sans-serif'],
        mono: ['IBM Plex Mono', 'monospace'],
      },
      colors: {
        bg:      '#0A0A0F',
        surface: '#111118',
        border:  '#1E1E2E',
        accent:  '#4F6EF7',
        drug:    '#4F6EF7',   // blue
        disease: '#EF4444',   // red
        gene:    '#22C55E',   // green
        symptom: '#F59E0B',   // amber
      }
    }
  },
  plugins: [],
}
