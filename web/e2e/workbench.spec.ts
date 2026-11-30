import { expect, test } from '@playwright/test';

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
