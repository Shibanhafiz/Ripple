import type { Config } from "tailwindcss";
const config: Config = {
  content: ["./src/**/*.{ts,tsx}"],
  theme: { extend: {
    colors: {
      brand: { 50:"#eef7f1",100:"#d9ede0",200:"#b6dbc4",300:"#86c29d",400:"#54a375",500:"#2f855a",600:"#246c49",700:"#1e563c",800:"#194431",900:"#153727" },
    },
    fontFamily: { sans: ["ui-sans-serif","system-ui","Segoe UI","Roboto","Helvetica Neue","Arial","sans-serif"] },
  }},
  plugins: [],
};
export default config;
