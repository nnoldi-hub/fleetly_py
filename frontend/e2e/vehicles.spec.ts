import { test, expect } from "@playwright/test";
import { registerAndLogin } from "./helpers";

test.describe("Vehicule", () => {
  test.beforeEach(async ({ page }) => {
    await registerAndLogin(page);
  });

  test("navigare la pagina vehicule", async ({ page }) => {
    await page.click("text=Vehicule");
    await expect(page).toHaveURL(/.*vehicles/);
    await expect(page.locator("h1")).toContainText("Vehicule");
  });

  test("adăugare vehicul nou", async ({ page }) => {
    await page.goto("/dashboard/vehicles");

    // Deschide modal
    await page.click("text=Vehicul nou");
    await expect(page.locator("text=Vehicul nou").nth(1)).toBeVisible();

    // Completează formularul
    await page.fill('input[placeholder="B 123 ABC"]', "B 100 E2E");
    await page.fill('input[placeholder="Dacia"]', "Toyota");
    await page.fill('input[placeholder="Logan"]', "Corolla");
    await page.fill('input[type="number"][min="1900"]', "2023");

    await page.click("text=Salvează vehiculul");

    // Vehiculul apare în tabel
    await expect(page.locator("text=B 100 E2E")).toBeVisible({ timeout: 8000 });
  });

  test("navigare la detalii vehicul", async ({ page }) => {
    await page.goto("/dashboard/vehicles");

    // Creăm un vehicul mai întâi
    await page.click("text=Vehicul nou");
    await page.fill('input[placeholder="B 123 ABC"]', "B 200 E2E");
    await page.fill('input[placeholder="Dacia"]', "Dacia");
    await page.fill('input[placeholder="Logan"]', "Logan");
    await page.fill('input[type="number"][min="1900"]', "2022");
    await page.click("text=Salvează vehiculul");

    await expect(page.locator("text=B 200 E2E")).toBeVisible({ timeout: 8000 });
    await page.click("text=Detalii");

    await expect(page).toHaveURL(/.*vehicles\/.+/);
    await expect(page.locator("h1")).toContainText("Dacia Logan");
  });
});
