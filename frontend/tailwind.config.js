/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      fontFamily: {
        body: ['IBM Plex Sans', 'system-ui', 'sans-serif'],
        display: ['Source Serif 4', 'Georgia', 'serif'],
        mono: ['IBM Plex Mono', 'monospace'],
      },
      colors: {
        tn: {
          bg: '#F4F7F5',
          surface: '#FFFFFF',
          sunken: '#EAEFEC',
          ink: '#101E1C',
          inkSoft: '#4B5C59',
          border: '#D8E0DD',
          primary: '#0E5C56',
          primaryDark: '#093F3B',
          primaryTint: '#E3EEEC',
          accent: '#C98A2E',
          accentTint: '#FBF0DD',
          riskLow: '#2E7D4F',
          riskLowTint: '#E4F3EA',
          riskMod: '#C99A1D',
          riskModTint: '#FBF3DC',
          riskHigh: '#C9682A',
          riskHighTint: '#FBEADC',
          riskSevere: '#A82420',
          riskSevereTint: '#F8E1DF'
        }
      },
      boxShadow: {
        card: '0 1px 2px rgba(16, 30, 28, 0.06), 0 4px 12px rgba(16, 30, 28, 0.05)'
      }
    },
  },
  plugins: [],
}