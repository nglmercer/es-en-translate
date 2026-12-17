import { chromium } from 'playwright'
const browser = await chromium.launch({
  executablePath: process.env.CHROMIUM_PATH || undefined,
  headless: false,
  args: ['--disable-webgpu', '--no-sandbox']
})
const page = await browser.newPage()
await page.goto(process.env.SITE_URL || 'http://127.0.0.1:4186', { waitUntil: 'networkidle' })
console.log('gpu', await page.evaluate(() => 'gpu' in navigator))
await page.locator('textarea').fill('Hello world. How are you?')
const results=[]
for (let i=0;i<4;i++) {
  await page.getByRole('button', { name: 'Translate locally' }).click()
  await page.waitForFunction(() => document.querySelector('.latency')?.textContent?.includes('ms'), null, { timeout: 180000 })
  const output = await page.locator('.translation-output').textContent()
  const latency = await page.locator('.latency').textContent()
  results.push({ output, latency })
  await page.waitForTimeout(100)
}
console.log(JSON.stringify(results))
await browser.close()
