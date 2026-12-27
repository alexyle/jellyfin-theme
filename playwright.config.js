import { defineConfig } from '@playwright/test';

const browsers = ['chromium', 'firefox', 'webkit'];
const viewports = [
  { name: 'mobile', width: 390, height: 844 },
  { name: 'tablet', width: 768, height: 1024 },
  { name: 'laptop', width: 1366, height: 768 },
  { name: 'desktop', width: 1920, height: 1080 },
];

export default defineConfig({
  testDir: './tests/e2e',
  fullyParallel: true,
  forbidOnly: Boolean(process.env.CI),
  retries: process.env.CI ? 1 : 0,
  workers: process.env.CI ? 4 : undefined,
  reporter: process.env.CI ? [['list'], ['html', { outputFolder: 'playwright-report', open: 'never' }]] : 'list',
  outputDir: 'test-results',
  globalSetup: './tests/e2e/setup-jellyfin.js',
  use: {
    baseURL: process.env.JELLYFIN_URL ?? 'http://127.0.0.1:8096',
    trace: 'retain-on-failure',
    screenshot: 'only-on-failure',
  },
  projects: browsers.flatMap((browserName) => viewports.map(({ name, width, height }) => ({
    name: `${browserName}-${name}`,
    use: { browserName, viewport: { width, height } },
  }))),
});
