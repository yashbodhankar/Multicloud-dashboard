/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        brand: {
          50: "#f5f9ff",
          100: "#e7f0ff",
          300: "#97bcff",
          500: "#2f6fed",
          700: "#1746a2",
          900: "#0b2555"
        },
        ink: "#0f172a"
      },
      boxShadow: {
        card: "0 10px 35px rgba(12, 28, 58, 0.12)",
      }
    },
  },
  plugins: [],
};
