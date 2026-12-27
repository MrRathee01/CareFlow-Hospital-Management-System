import { defineConfig } from '@playwright/test'

export default defineConfig({
  testDir: './e2e',
  timeout: 30_000,
  use: {
    baseURL: 'http://127.0.0.1:5000',
    headless: true,
  },
  webServer: {
    command:
      process.platform === 'win32'
        ? 'cd ..\\backend && venv\\Scripts\\python.exe -m flask --app app:app run --no-reload --port 5000'
        : 'cd ../backend && python -m flask --app app:app run --no-reload --port 5000',
    url: 'http://127.0.0.1:5000/api/v1/health',
    reuseExistingServer: true,
    timeout: 20_000,
  },
})
