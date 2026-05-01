/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        canvas: "#f8f5ee",
        ink: "#1e2230",
        brand: "#006d77",
        accent: "#e29578",
      },
      fontFamily: {
        display: ["Poppins", "sans-serif"],
        body: ["Source Sans 3", "sans-serif"],
      },
    },
  },
  plugins: [],
};
