/** @type {import('tailwindcss').Config} */
module.exports = {
  darkMode: 'class',
  content: [
    './src/pages/**/*.{js,ts,jsx,tsx,mdx}',
    './src/components/**/*.{js,ts,jsx,tsx,mdx}',
    './src/app/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    extend: {
      colors: {
        darkBg: '#0b0f19',
        panelBg: '#111827',
        cardBg: '#1f2937',
        borderMuted: '#374151',
        ttaTeal: '#0ea5e9',
        ttaEmerald: '#10b981',
        ttaAmber: '#f59e0b',
        ttaRose: '#f43f5e',
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
      },
    },
  },
  plugins: [],
}
