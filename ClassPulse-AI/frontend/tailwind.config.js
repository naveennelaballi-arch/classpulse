/** @type {import('tailwindcss').Config} */
export default {
  darkMode: "class",
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        navy: "#111827",
        blue: { 600: "#2563EB" },
        violet: { 600: "#7C3AED" },
        canvas: "#F8FAFC",
      },
      fontFamily: {
        sans: ["Inter", "ui-sans-serif", "system-ui", "sans-serif"],
      },
      boxShadow: {
        soft: "0 18px 55px -26px rgba(15, 23, 42, .22)",
      },
    },
  },
  plugins: [],
};
