import { expect, test } from '@playwright/test';

test('an unseeded service explains why search is unavailable on mobile', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.route('**/api/v1/methods', route => route.fulfill({ json: {
    available: [], active_indexes: {}, processing_mode: 'local',
  } }));
  await page.goto('/');
  await expect(page.getByRole('alert')).toContainText('No search index is active');
  await expect(page.getByRole('alert')).toContainText('reload');
  await page.getByLabel('Search query').fill('refund');
  await expect(page.getByRole('button', { name: 'Search passages', exact: true })).toBeDisabled();
});

test('clear action and view changes preserve a deliberate search draft', async ({ page }) => {
  await page.goto('/');
  await page.getByLabel('Search query').fill('Tara: मेरा रिफंड कब आएगा?');
  await page.getByRole('button', { name: 'Methodology', exact: true }).click();
  await page.getByRole('button', { name: 'Search Lab', exact: true }).click();
  await expect(page.getByLabel('Search query')).toHaveValue('Tara: मेरा रिफंड कब आएगा?');
  await page.getByRole('button', { name: 'Clear query', exact: true }).click();
  await expect(page.getByLabel('Search query')).toHaveValue('');
  await expect(page.getByLabel('Search query')).toBeFocused();
});

test('navigation starts each research view at the top', async ({ page }) => {
  await page.setViewportSize({ width: 1280, height: 640 });
  await page.goto('/');
  await page.getByRole('button', { name: 'Methodology', exact: true }).click();
  await page.getByRole('heading', { name: 'Sources and model cards' }).scrollIntoViewIfNeeded();
  expect(await page.evaluate(() => window.scrollY)).toBeGreaterThan(100);
  await page.getByRole('button', { name: 'Evaluation', exact: true }).click();
  await expect.poll(() => page.evaluate(() => window.scrollY)).toBe(0);
});

test('an in-flight search keeps its query stable and recovers from errors', async ({ page }) => {
  let release!: () => void;
  const gate = new Promise<void>(resolve => { release = resolve; });
  await page.route('**/api/v1/search', async route => {
    await gate;
    await route.fulfill({ status: 503, contentType: 'application/json',
      body: JSON.stringify({ detail: 'Search dependency unavailable.' }) });
  });
  await page.goto('/');
  await page.getByLabel('Search query').fill('Tara: refund kab milega?');
  await page.getByRole('button', { name: 'Search passages', exact: true }).click();
  try {
    await expect(page.getByLabel('Search query')).toBeDisabled();
    await expect(page.getByRole('button', { name: 'Clear query', exact: true })).toBeDisabled();
  } finally { release(); }
  await expect(page.getByRole('alert')).toContainText('unavailable');
  await expect(page.getByLabel('Search query')).toBeEnabled();
});

test('Hindi query returns real source passages and comparison', async ({ page }) => {
  await page.goto('/');
  await expect(page.getByRole('heading', { name: 'Your words. The right passage.' })).toBeVisible();
  await page.getByLabel('Search query').fill('Tara: मेरा रिफंड कब आएगा?');
  await page.getByRole('button', { name: 'Search passages', exact: true }).click();
  await expect(page.getByTestId('result-list').getByRole('button').first()).toBeVisible({ timeout: 90000 });
  await expect(page.getByTestId('source-panel')).toContainText('Tara');
  await page.getByRole('checkbox', { name: 'Compare with BM25' }).check();
  const comparisonRequest = page.waitForRequest(request => request.url().endsWith('/api/v1/search') && request.postDataJSON()?.method === 'bm25');
  await page.getByRole('button', { name: 'Search passages', exact: true }).click();
  expect((await comparisonRequest).postDataJSON().corpus_version).toMatch(/^[0-9a-f]{64}$/);
  await expect(page.getByRole('heading', { name: 'BM25 comparison' })).toBeVisible({ timeout: 90000 });
});

test('evaluation and methodology clearly disclose research limitations', async ({ page }) => {
  await page.goto('/');
  await page.getByRole('button', { name: 'Evaluation', exact: true }).click();
  await expect(page.getByRole('heading', { name: 'Evidence, before claims.' })).toBeVisible();
  await expect(page.getByRole('table').first()).toBeVisible({ timeout: 30000 });
  await page.getByRole('button', { name: 'Methodology', exact: true }).click();
  await expect(page.getByText('Human review is still pending.', { exact: false })).toBeVisible();
});

test('mobile layout fits and search failures are actionable', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto('/');
  await expect(page.getByRole('button', { name: 'Search passages', exact: true })).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(390);
  await page.route('**/api/v1/search', route => route.fulfill({ status: 503,
    contentType: 'application/json', body: JSON.stringify({ detail: 'Search dependency unavailable.' }) }));
  await page.getByLabel('Search query').fill('refund');
  await page.getByRole('button', { name: 'Search passages', exact: true }).click();
  await expect(page.getByRole('alert')).toContainText('unavailable');
});
