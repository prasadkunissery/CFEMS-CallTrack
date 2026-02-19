/** @type {import('tailwindcss').Config} */
export default {
    content: [
        "./index.html",
        "./src/**/*.{js,ts,jsx,tsx}",
    ],
    theme: {
        extend: {
            colors: {
                sj: {
                    primary: '#004c8c', // Placeholder based on description, will need to extract from image if possible, or use a safe "Corporate Blue"
                    secondary: '#003366',
                }
            }
        },
    },
    plugins: [],
}
