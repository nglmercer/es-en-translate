import assert from 'node:assert/strict'
import { chromium } from 'playwright'
import { preview } from 'vite'

const server = await preview({preview:{host:'127.0.0.1',port:4186}})
let browser
try {
  browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH })
  for (const width of [1280, 360]) {
    const page = await browser.newPage({viewport:{width,height:900}})
    const baseUrl = process.env.SITE_URL || server.resolvedUrls.local[0]
    await page.goto(baseUrl + (baseUrl.includes('?') ? '&' : '?') + 'lang=en')
    await page.waitForSelector('.bar')
    assert.ok(await page.locator('textarea').count())
    assert.ok(await page.getByRole('button', { name: 'Translate locally' }).isVisible())
    await page.evaluate(() => document.fonts.ready)
    if (process.env.SCREENSHOT_DIR) await page.screenshot({path:process.env.SCREENSHOT_DIR+'/'+width+'.png',fullPage:true})
    for (const direction of ['en-es','es-en']) {
      for (const metric of ['BLEU','chrF++','CPU','GPU']) {
        await page.getByRole('button',{name:metric,exact:true}).click()
        const speed = ['CPU','GPU'].includes(metric)
        assert.equal(await page.locator('.bar').count(),metric==='BLEU' ? 5 : speed ? 4 : 5)
        for (const dataset of speed ? ['opus300'] : ['flores1012','wmt24pp959','opus300']) {
          if (!speed) await page.selectOption('select[aria-label="Dataset"]',dataset)
          const scores = (await page.locator('.bar').allTextContents()).map(Number)
          assert.ok(scores.every((n,i) => n>0 && (!i || scores[i-1]>=n)))
          assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth))
          for (const size of ['tiny','small','base']) {
            assert.equal(await page.getAttribute('.'+size+' a','href'),
              'https://huggingface.co/melser/es-en-translate-'+size+'-'+direction+'-v3')
          }
        }
      }
      await page.click('.direction')
    }
    await page.close()
    console.log(width,'passed')
  }
  const esPage = await browser.newPage()
  await esPage.goto((process.env.SITE_URL || server.resolvedUrls.local[0]) + '?lang=es')
  await esPage.waitForSelector('h1')
  assert.equal(await esPage.locator('h1').textContent(), 'Comparación de modelos')
  assert.ok(await esPage.getByRole('button', { name: 'Traducir localmente' }).isVisible())
  assert.equal(await esPage.evaluate(() => document.documentElement.lang), 'es')
  if (process.env.SCREENSHOT_DIR) await esPage.screenshot({path:process.env.SCREENSHOT_DIR+'/es.png',fullPage:true})
  await esPage.close()
  console.log('es passed')
} finally {
  await browser?.close()
  server.httpServer.close()
}
