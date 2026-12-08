import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// FastAPI (backend).
export default defineConfig({
    plugins: [react()],
    server: { port: 5173 },
})
