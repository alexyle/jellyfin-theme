import { test, expect } from '@playwright/test';
import { mkdir, readFile } from 'node:fs/promises';
import { resolve } from 'node:path';

const username = process.env.JELLYFIN_TEST_USER ?? 'theme-ci';
const password = process.env.JELLYFIN_TEST_PASSWORD ?? 'theme-ci-password';
const cssRoot = resolve('glassmorphism');

test('le thème se charge et les pages principales restent utilisables', async ({ page }, testInfo) => {
  let themeStylesheetRequested = false;
  await page.route('https://cdn.jsdelivr.net/gh/alexyle/jellyfin-theme@main/glassmorphism/**', async (route) => {
    const pathname = new URL(route.request().url()).pathname;
    const filename = pathname.split('/').at(-1);
    if (!filename || !filename.endsWith('.css')) return route.abort();
    if (filename === 'theme.css') themeStylesheetRequested = true;
    try {
      const body = await readFile(resolve(cssRoot, filename));
      await route.fulfill({ status: 200, contentType: 'text/css; charset=utf-8', body });
    } catch {
      await route.abort();
    }
  });

  await page.goto('/web/');
  const userInput = page.getByRole('textbox').first();
  if (await userInput.isVisible().catch(() => false)) {
    await userInput.fill(username);
    await page.getByRole('textbox').nth(1).fill(password);
    await page.getByRole('button', { name: /sign in|se connecter/i }).click();
  }
  await expect(page.getByRole('heading', { name: /please sign in|connexion/i })).toHaveCount(0, { timeout: 30_000 });

  for (const [section, route] of [
    ['accueil', '/web/#/home'],
    ['films', '/web/#/movies'],
    ['séries', '/web/#/tv'],
    ['musique', '/web/#/music'],
  ]) {
    await page.goto(route);
    await page.waitForLoadState('domcontentloaded');
    await expect(page.locator('body')).toBeVisible();
    await page.waitForTimeout(1200);
    const screenshotPath = testInfo.outputPath('screenshots', `${section}.png`);
    await mkdir(resolve(screenshotPath, '..'), { recursive: true });
    await page.screenshot({ path: screenshotPath, fullPage: true });
  }

  await page.goto('/web/#/home');
  await expect.poll(() => themeStylesheetRequested, { timeout: 15_000 }).toBe(true);
  expect(await page.locator('body').evaluate((body) => getComputedStyle(body).minHeight)).toBeTruthy();
});
