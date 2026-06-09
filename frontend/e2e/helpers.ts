/**
 * Helpers partajate pentru testele E2E Playwright.
 */

import { Page } from "@playwright/test";

const TEST_EMAIL = `e2e_${Date.now()}@test.ro`;
const TEST_PASSWORD = "password123";
const TEST_COMPANY = "E2E Test Company";

export async function registerAndLogin(page: Page): Promise<void> {
  await page.goto("/register");

  await page.fill('input[placeholder="Transport Rapid SRL"]', TEST_COMPANY);
  await page.fill('input[placeholder="Ion Ionescu"]', "Test User E2E");
  await page.fill('input[type="email"]', TEST_EMAIL);
  await page.fill('input[type="password"]', TEST_PASSWORD);
  await page.click('button[type="submit"]');

  // Așteptăm redirect la dashboard
  await page.waitForURL("**/dashboard", { timeout: 10000 });
}

export async function login(page: Page, email: string, password: string): Promise<void> {
  await page.goto("/login");
  await page.fill('input[type="email"]', email);
  await page.fill('input[type="password"]', password);
  await page.click('button[type="submit"]');
  await page.waitForURL("**/dashboard", { timeout: 10000 });
}

export { TEST_EMAIL, TEST_PASSWORD, TEST_COMPANY };
