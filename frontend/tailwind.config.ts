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
          950: "#17141a",
          900: "#221e27",
          800: "#2e2933",
          700: "#3d3742",
          600: "#514a58",
          500: "#6c6474",
          400: "#8b8494",
          300: "#aca6b3",
          200: "#cec9d3",
          100: "#e7e3ea",
          50: "#f4f2f6",
        },
        paper: {
          DEFAULT: "#f7f4f2",
          dim: "#efeae8",
        },
        // "amber" now carries SceneCheck's warm coral/orange accent (kept
        // the token name so `amber-*` classes didn't need touching
        // everywhere -- only the hues moved).
        amber: {
          50: "#fff4ef",
          100: "#ffe4d8",
          200: "#ffc7ae",
          300: "#ffa47c",
          400: "#ff7a52",
          500: "#f2582e",
          600: "#d1421d",
          700: "#a3331a",
        },
        // Soft pastel gradient stops used for bento tiles and the logo mark.
        bloom: {
          pink: "#ffd6e4",
          rose: "#ffb4c6",
          orange: "#ffc79a",
          peach: "#ffe0c2",
          purple: "#d9c4f7",
          lilac: "#c9b6ee",
          mint: "#c3ecd6",
          sky: "#c3e2f5",
          yellow: "#ffedad",
        },
        risk: {
          low: "#3f8f61",
          medium: "#c98a1f",
          high: "#e0672f",
          critical: "#d43f37",
        },
      },
      fontFamily: {
        display: ["var(--font-display)", "ui-sans-serif", "system-ui", "sans-serif"],
        sans: ["var(--font-sans)", "ui-sans-serif", "system-ui", "sans-serif"],
        mono: ["var(--font-mono)", "ui-monospace", "SFMono-Regular", "monospace"],
      },
      borderRadius: {
        "2xl": "1rem",
        "3xl": "1.5rem",
        "4xl": "2rem",
        "5xl": "2.5rem",
      },
      boxShadow: {
        card: "0 1px 2px rgba(30,20,30,0.05), 0 1px 1px rgba(30,20,30,0.03)",
        raised: "0 4px 16px rgba(30,20,30,0.08)",
        glass: "0 24px 60px -20px rgba(40,20,40,0.16), 0 6px 16px -8px rgba(40,20,40,0.08)",
        pill: "0 6px 16px -6px rgba(240,88,46,0.45)",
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
