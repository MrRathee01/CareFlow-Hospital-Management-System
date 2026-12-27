import { test, expect } from '@playwright/test'

test.describe('CareFlow HMS Smoke E2E', () => {
  test('patient can register, reach dashboard, and view mobile layout', async ({ page }) => {
    const uniqueUser = `e2e_pat_${Date.now()}`

    await page.setViewportSize({ width: 390, height: 844 })
    await page.goto('/register')

    await expect(page.locator('form')).toBeVisible()
    const textInputs = page.locator('form input[type="text"]')
    await textInputs.nth(0).fill('E2E Test Patient')
    await textInputs.nth(1).fill(uniqueUser)
    await page.locator('form input[type="email"]').fill(`${uniqueUser}@hms.test`)
    await page.locator('form input[type="password"]').fill('Password123!')
    await page.locator('form button[type="submit"]').click()

    await page.waitForURL('**/patient', { timeout: 10_000 })
    await expect(page.locator('body')).toContainText('Patient')

    // Verify no horizontal overflow on mobile viewport
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth)
    expect(overflow).toBe(false)
  })
})
