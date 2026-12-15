import { chromium } from 'playwright'
const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH || undefined,headless:false,args:['--disable-webgpu','--no-sandbox']})
const page=await browser.newPage()
await page.goto(process.env.SITE_URL || 'http://127.0.0.1:4186',{waitUntil:'networkidle'})
await page.click('.direction')
await page.locator('textarea').fill('Hola mundo. ¿Cómo estás?')
for(let i=0;i<4;i++){
 await page.getByRole('button',{name:'Translate locally'}).click()
 await page.waitForFunction(() => document.querySelector('.latency')?.textContent?.includes('ms'),null,{timeout:180000})
 console.log(await page.locator('.translation-output').textContent(),await page.locator('.latency').textContent())
 await page.waitForTimeout(100)
}
await browser.close()
