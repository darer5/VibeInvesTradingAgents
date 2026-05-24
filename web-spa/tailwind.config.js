/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        void: {
          black: "var(--void-black)",
        },
        panel: {
          dark: "var(--panel-dark)",
          elevated: "var(--panel-elevated)",
          hover: "var(--panel-hover)",
        },
        accent: {
          gold: "var(--accent-gold)",
          "gold-dim": "var(--accent-gold-dim)",
          "gold-glow": "var(--accent-gold-glow)",
          amber: "var(--accent-amber)",
        },
        signal: {
          bull: "var(--signal-bull)",
          "bull-bg": "var(--signal-bull-bg)",
          bear: "var(--signal-bear)",
          "bear-bg": "var(--signal-bear-bg)",
          hold: "var(--signal-hold)",
        },
        dim: {
          border: "var(--border-dim)",
          glow: "var(--border-glow)",
          active: "var(--border-active)",
        }
      },
      fontFamily: {
        display: ["Playfair Display", "Georgia", "serif"],
        sans: ["DM Sans", "-apple-system", "sans-serif"],
        mono: ["IBM Plex Mono", "Menlo", "monospace"],
      },
      fontSize: {
        "2xs": "0.625rem",  // 10px
        "3xs": "0.5625rem", // 9px
      },
    },
  },
  plugins: [],
}
