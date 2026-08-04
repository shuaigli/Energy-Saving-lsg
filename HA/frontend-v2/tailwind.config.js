/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        dark:  { 950: '#060d1a', 900: '#0a1628', 800: '#0e1c34', 700: '#112240', 600: '#1a2d4a' },
        tech:  { blue: '#3b82f6', cyan: '#06b6d4', green: '#34d399', orange: '#fbbf24', red: '#f87171', purple: '#a78bfa' },
      },
      fontFamily: { din: ['"DIN Alternate"','"Helvetica Neue"','Arial', 'sans-serif'] },
    },
  },
  plugins: [],
}
