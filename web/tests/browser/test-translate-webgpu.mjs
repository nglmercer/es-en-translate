import { chromium } from 'playwright'
const browser = await chromium.launch({
  executablePath: process.env.CHROMIUM_PATH || undefined,
  headless: false,
  args: ['--enable-unsafe-webgpu', '--enable-features=Vulkan,WebGPU', '--use-angle=vulkan', '--use-webgpu-adapter=vulkan', '--no-sandbox']
})
const page = await browser.newPage()
page.on('console', msg => console.log('console', msg.type(), msg.text().slice(0, 300)))
const baseUrl = process.env.SITE_URL || 'http://127.0.0.1:4186'
await page.goto(`${baseUrl}?webgpu=1`, { waitUntil: 'networkidle' })
console.log('gpu', await page.evaluate(() => 'gpu' in navigator))
await page.locator('textarea').fill('Hello world. How are you?')
const results=[]
for (let i=0;i<4;i++) {
  await page.getByRole('button', { name: 'Translate locally' }).click()
  await page.waitForFunction(() => document.querySelector('.latency')?.textContent?.includes('ms'), null, { timeout: 480000 })
  const output = await page.locator('.translation-output').textContent()
  const latency = await page.locator('.latency').textContent()
  results.push({ output, latency })
  await page.waitForTimeout(100)
}
console.log(JSON.stringify(results))
await browser.close()
