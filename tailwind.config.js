/** @type {import('tailwindcss').Config} */
module.exports = {
  darkMode: 'class',
  content: ['./index.html'],
  theme: {
    extend: {
      colors: {
        slatebrand: {
          950: 'rgb(var(--slate-950) / <alpha-value>)',
          900: 'rgb(var(--slate-900) / <alpha-value>)',
          800: 'rgb(var(--slate-800) / <alpha-value>)',
          700: 'rgb(var(--slate-700) / <alpha-value>)',
          600: 'rgb(var(--slate-600) / <alpha-value>)',
        },
        stonebg: {
          base: 'rgb(var(--stone-base) / <alpha-value>)',
          card: 'rgb(var(--stone-card) / <alpha-value>)',
          soft: 'rgb(var(--stone-soft) / <alpha-value>)',
          line: 'rgb(var(--stone-line) / <alpha-value>)',
        },
        bronze: {
          700: 'rgb(var(--bronze-700) / <alpha-value>)',
          600: 'rgb(var(--bronze-600) / <alpha-value>)',
          500: 'rgb(var(--bronze-500) / <alpha-value>)',
          400: 'rgb(var(--bronze-400) / <alpha-value>)',
          200: 'rgb(var(--bronze-200) / <alpha-value>)',
          100: 'rgb(var(--bronze-100) / <alpha-value>)',
        },
      },
      fontFamily: {
        display: ['Tahoma', 'Arial', 'sans-serif'],
        sans: ['Tahoma', 'Arial', 'sans-serif'],
      },
    },
  },
  plugins: [],
};
