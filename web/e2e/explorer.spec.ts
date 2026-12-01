import AxeBuilder from '@axe-core/playwright';
import { expect, test } from '@playwright/test';

test('failure explorer binds filtered queries to actual rankings and relevant passages', async ({ page }) => {
  await page.goto('/');
  await page.getByRole('button', { name: 'Failure Explorer', exact: true }).click();
  await expect(page.getByRole('heading', { name: 'Understand the misses.' })).toBeVisible();
  await expect(page.getByText('AI-authored diagnostic; human review pending.', { exact: true })).toBeVisible();
  await page.getByLabel('Outcome filter').selectOption('all');
  await page.getByLabel('Query to inspect').selectOption({ index: 1 });
  await expect(page.getByTestId('expected-passages')).toBeVisible();
  await expect(page.getByTestId('candidate-ranking')).toBeVisible();
  await page.getByLabel('Compared method').selectOption('bm25');
  await expect(page.getByTestId('candidate-ranking').getByRole('heading', { name: 'BM25' })).toBeVisible();
  await page.getByLabel('Study split').selectOption('diagnostic');
  await expect(page.getByTestId('expected-passages')).toContainText('No relevant passage is labelled');
  await expect(page.getByText('Not scored', { exact: true }).first()).toBeVisible();
  await page.setViewportSize({ width: 390, height: 844 });
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(390);
  const report = await new AxeBuilder({ page }).withTags(['wcag2a', 'wcag2aa']).analyze();
  expect(report.violations.map(item => item.id)).toEqual([]);
});

test('unavailable study displays a useful message instead of fabricated results', async ({ page }) => {
  await page.route('**/api/v1/studies/challenge', route => route.fulfill({ status: 503,
    contentType: 'application/json', body: JSON.stringify({ detail: 'This study has not been prepared.' }) }));
  await page.goto('/');
  await page.getByRole('button', { name: 'Failure Explorer', exact: true }).click();
  await expect(page.getByRole('alert')).toContainText('not been prepared');
  await expect(page.getByTestId('candidate-ranking')).toHaveCount(0);
});
