/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      fontFamily: {
        sans: ["Inter", "ui-sans-serif", "system-ui", "-apple-system", "sans-serif"],
        display: ["Plus Jakarta Sans", "Inter", "ui-sans-serif", "system-ui", "sans-serif"],
      },
      colors: {
        navy: {
          900: "#0B1324",
          800: "#172036",
          700: "#334155",
        },
        brand: {
          50: "#EFF6FF",
          100: "#DBEAFE",
          500: "#2563EB",
          600: "#1D4ED8",
          700: "#1E40AF",
        },
      },
      boxShadow: {
        card: "0 1px 2px 0 rgba(11, 19, 36, 0.05), 0 1px 3px 0 rgba(11, 19, 36, 0.04)",
        elevated: "0 14px 35px -10px rgba(11, 19, 36, 0.12), 0 4px 12px -4px rgba(11, 19, 36, 0.05)",
      },
    },
  },
  plugins: [],
};
