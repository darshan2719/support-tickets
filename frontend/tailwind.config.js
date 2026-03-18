/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        primary: {
          50:  '#e8f0fe',
          100: '#c5d8fd',
          200: '#9ab8fb',
          300: '#6d97f8',
          400: '#4a7df5',
          500: '#1a62f5',
          600: '#1557e0',
          700: '#0e47c2',
          800: '#0838a0',
          900: '#042580',
        }
      }
    },
  },
  plugins: [],
}