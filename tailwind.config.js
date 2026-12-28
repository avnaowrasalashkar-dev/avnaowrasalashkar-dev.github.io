/** @type {import('tailwindcss').Config} */
module.exports = {
  darkMode: 'class',
  content: ['./index.html'],
  theme: {
    extend: {
      colors: {
        slatebrand: {
          950: '#16202b',
          900: '#1e2b3a',
          800: '#243447',
          700: '#31455c',
          600: '#455160',
        },
        stonebg: {
          base: '#f1f0ec',
          card: '#faf9f7',
          soft: '#e8e6e0',
          line: '#dbd8d0',
        },
        bronze: {
          700: '#735730',
          600: '#8c6d3f',
          500: '#a38252',
          400: '#bfa071',
          200: '#e5d8c2',
          100: '#f0e9dd',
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
