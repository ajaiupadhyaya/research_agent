import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        topic: {
          fintech: "#2E4057",
          macro: "#048A81",
          ml: "#54C6EB",
          statistics: "#EF946C",
          cs: "#8B5CF6",
        },
      },
    },
  },
  plugins: [],
};

export default config;
