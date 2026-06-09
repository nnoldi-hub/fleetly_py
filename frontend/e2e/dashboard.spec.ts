import { test, expect } from "@playwright/test";
import { registerAndLogin } from "./helpers";

test.describe("Dashboard & Rapoarte", () => {
  test.beforeEach(async ({ page }) => {
    await registerAndLogin(page);
  });

  test("dashboard se încarcă cu carduri KPI", async ({ page }) => {
    await expect(page.locator("text=Vehicule active")).toBeVisible();
    await expect(page.locator("text=Documente expirate")).toBeVisible();
    await expect(page.locator("text=Incidente deschise")).toBeVisible();
    await expect(page.locator("text=Costuri luna curentă")).toBeVisible();
  });

  test("navigare la pagina rapoarte", async ({ page }) => {
    await page.click("text=Rapoarte");
    await expect(page).toHaveURL(/.*reports/);
    await expect(page.locator("text=Raport flotă")).toBeVisible();
  });

  test("buton descarcă raport flotă PDF", async ({ page }) => {
    await page.goto("/dashboard/reports");

    // Verificăm că butonul există și e clickable
    const downloadBtn = page.locator("text=Descarcă raport flotă PDF");
    await expect(downloadBtn).toBeVisible();
    await expect(downloadBtn).toBeEnabled();
  });

  test("sidebar afișează toate linkurile principale", async ({ page }) => {
    await expect(page.locator("text=Dashboard")).toBeVisible();
    await expect(page.locator("text=Vehicule")).toBeVisible();
    await expect(page.locator("text=Șoferi")).toBeVisible();
    await expect(page.locator("text=Incidente")).toBeVisible();
    await expect(page.locator("text=Rapoarte")).toBeVisible();
  });
});
