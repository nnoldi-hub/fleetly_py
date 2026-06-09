import { test, expect } from "@playwright/test";
import { registerAndLogin, login, TEST_EMAIL, TEST_PASSWORD } from "./helpers";

test.describe("Autentificare", () => {
  test("înregistrare companie nouă → redirect la dashboard", async ({ page }) => {
    await registerAndLogin(page);
    await expect(page).toHaveURL(/.*dashboard/);
    await expect(page.locator("h1")).toContainText("Bun venit");
  });

  test("login cu credențiale valide", async ({ page }) => {
    // Creăm contul mai întâi
    await registerAndLogin(page);
    // Logout
    await page.click("text=Deconectare");
    await page.waitForURL("**/login");

    // Login din nou
    await login(page, TEST_EMAIL, TEST_PASSWORD);
    await expect(page).toHaveURL(/.*dashboard/);
  });

  test("login cu parolă greșită → mesaj eroare", async ({ page }) => {
    await registerAndLogin(page);
    await page.click("text=Deconectare");
    await page.waitForURL("**/login");

    await page.fill('input[type="email"]', TEST_EMAIL);
    await page.fill('input[type="password"]', "parola_gresita");
    await page.click('button[type="submit"]');

    await expect(page.locator(".bg-red-50")).toBeVisible({ timeout: 5000 });
  });

  test("rută protejată fără autentificare → redirect la login", async ({ page }) => {
    await page.goto("/dashboard/vehicles");
    await expect(page).toHaveURL(/.*login/);
  });
});
