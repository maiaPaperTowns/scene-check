import type { Config } from "tailwindcss";

const config: Config = {
  darkMode: "class",
  content: [
    "./app/**/*.{ts,tsx}",
    "./components/**/*.{ts,tsx}",
    "./lib/**/*.{ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        ink: {
          950: "#0b0c0e",
          900: "#121317",
          800: "#1a1c22",
          700: "#25272f",
          600: "#33363f",
          500: "#4a4d58",
          400: "#6b6f7c",
          300: "#9497a3",
          200: "#c2c4cd",
          100: "#e3e4e9",
          50: "#f4f4f6",
        },
        paper: {
          DEFAULT: "#faf8f4",
          dim: "#f1ede4",
        },
        amber: {
          50: "#fdf6e8",
          100: "#f9e8c2",
          200: "#f3d38f",
          300: "#e8b85a",
          400: "#d99e33",
          500: "#bd831f",
          600: "#986518",
          700: "#754c16",
        },
        risk: {
          low: "#4c7a5e",
          medium: "#bd831f",
          high: "#c1592f",
          critical: "#a3372f",
        },
      },
      fontFamily: {
        display: ["var(--font-display)", "ui-serif", "Georgia", "serif"],
        sans: ["var(--font-sans)", "ui-sans-serif", "system-ui", "sans-serif"],
        mono: ["var(--font-mono)", "ui-monospace", "SFMono-Regular", "monospace"],
      },
      boxShadow: {
        card: "0 1px 2px rgba(15,15,17,0.06), 0 1px 1px rgba(15,15,17,0.04)",
        raised: "0 4px 16px rgba(15,15,17,0.10)",
      },
      keyframes: {
        pulseSoft: {
          "0%, 100%": { opacity: "1" },
          "50%": { opacity: "0.55" },
        },
        slideIn: {
          from: { opacity: "0", transform: "translateY(4px)" },
          to: { opacity: "1", transform: "translateY(0)" },
        },
      },
      animation: {
        pulseSoft: "pulseSoft 1.6s ease-in-out infinite",
        slideIn: "slideIn 0.2s ease-out",
      },
    },
  },
  plugins: [],
};

export default config;
