/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        utt: {
          cam: "#F36F21",
          cam_dam: "#D9560E",
          cam_nhat: "#FFF7ED",
          xanh_dam: "#0B3B60",
          xanh_nhat: "#1E5E94",
          xam_nen: "#F8F9FA",
          xam_vien: "#E2E8F0"
        }
      },
      fontFamily: {
        sans: ['-apple-system', 'BlinkMacSystemFont', '"Segoe UI"', 'Roboto', '"Helvetica Neue"', 'Arial', 'sans-serif'],
      }
    },
  },
  plugins: [],
}
