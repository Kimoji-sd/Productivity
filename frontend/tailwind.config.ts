/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        navy: '#1A1F36',
        primary: '#3B5DF6',
        surface: '#F5F6F8',
        border: '#E5E6EB',
        text: '#1F2937',
      },
      borderRadius: {
        DEFAULT: '2px',
      },
      boxShadow: {
        none: 'none',
      },
    },
  },
  plugins: [],
}
