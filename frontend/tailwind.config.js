/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        neon: {
          cyan: "#00f5ff",
          violet: "#a855f7",
          pink: "#ec4899",
          green: "#22c55e",
        },
      },
    },
  },
  plugins: [],
}
