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
        assert.equal(await page.locator('.bar').count(),speed ? 4 : 5)
        for (const dataset of speed ? ['opus300'] : ['flores1012','wmt24pp959','opus300']) {
          if (!speed) {
            await page.locator('.dataset-menu summary').click()
            await page.locator('.dataset-options label').filter({has: page.locator('input[value="' + dataset + '"]')}).click()
            assert.ok(await page.locator('input[name="benchmark-dataset"][value="' + dataset + '"]').isChecked())
          }
          const v67 = await page.locator('.smallv67 .score').textContent()
          if (metric === 'chrF++' && dataset === 'flores1012') {
            assert.equal(v67, direction === 'en-es' ? '55.73' : '58.12')
          }
          if (metric === 'CPU') assert.equal(v67, direction === 'en-es' ? '38.3' : '44.7')
          if (metric === 'GPU') assert.equal(v67, direction === 'en-es' ? '227.8' : '242.5')
          const scores = (await page.locator('.score').allTextContents()).map(Number)
          assert.ok(scores.every((n,i) => n>0 && (!i || scores[i-1]>=n)))
          assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth))
          for (const size of ['tiny','small','base']) {
            assert.equal(await page.getAttribute('.'+size+' a','href'),
              'https://huggingface.co/melser/es-en-translate-'+size+'-'+direction+'-v3')
          }
        }
      }
      await page.getByRole('button',{name:'Reverse benchmark direction'}).click()
    }
    await page.close()
    console.log(width,'passed')
  }
  const esPage = await browser.newPage()
  await esPage.goto((process.env.SITE_URL || server.resolvedUrls.local[0]) + '?lang=es')
  await esPage.waitForSelector('h1')
  assert.equal(await esPage.locator('h1').textContent(), 'Traduce entre español e inglés.')
  assert.ok(await esPage.getByRole('button', { name: 'Traducir localmente' }).isVisible())
  assert.equal(await esPage.evaluate(() => document.documentElement.lang), 'es')
  if (process.env.SCREENSHOT_DIR) await esPage.screenshot({path:process.env.SCREENSHOT_DIR+'/es.png',fullPage:true})
  await esPage.close()
  console.log('es passed')
  const keys = await browser.newPage()
  await keys.goto(server.resolvedUrls.local[0] + '?lang=en')
  const datasetButton = keys.locator('.dataset-menu summary')
  await datasetButton.press('Enter')
  await keys.getByRole('radio',{name:/FLORES-200/}).press('ArrowDown')
  assert.ok(await keys.getByRole('radio',{name:/WMT24/}).isChecked())
  await keys.getByRole('radio',{name:/WMT24/}).press('Escape')
  assert.ok(await datasetButton.evaluate(el => document.activeElement === el))
  await keys.close()

  const motion = await browser.newPage({viewport:{width:1280,height:800},colorScheme:'dark'})
  const landingRequests = []
  motion.on('request', request => landingRequests.push(request.url()))
  await motion.goto(server.resolvedUrls.local[0] + '?lang=en')
  assert.equal(await motion.locator('html').getAttribute('data-theme'),'dark')
  await motion.getByRole('button',{name:'Use light mode'}).click()
  await motion.reload()
  assert.equal(await motion.locator('html').getAttribute('data-theme'),'light')
  const fold = motion.locator('#motion .fold-note')
  assert.equal(await fold.getAttribute('aria-expanded'), 'false')
  assert.equal(await motion.locator('#motion-sheet').evaluate(el => el.inert), true)
  await fold.click()
  assert.equal(await fold.getAttribute('aria-expanded'), 'true')
  assert.ok(await motion.locator('#motion-sheet').evaluate(el => getComputedStyle(el).transitionProperty.includes('grid-template-rows')))
  await motion.locator('#motion-sheet').evaluate(el => Promise.all(el.getAnimations().map(animation => animation.finished)))
  assert.ok(await motion.locator('#motion-sheet').evaluate(el => el.getBoundingClientRect().height > 100))
  await motion.evaluate(() => {
    const y = document.querySelector('.motion-content').getBoundingClientRect().top
    window.scrollTo(0, y - innerHeight * .70)
  })
  await motion.waitForFunction(() => {
    const phase = Number(document.querySelector('.motion-stage').style.getPropertyValue('--result-phase'))
    return phase < 1
  })
  await motion.evaluate(() => document.querySelector('#motion').scrollIntoView())
  await motion.waitForFunction(() => document.querySelector('.motion-stage').style.getPropertyValue('--result-phase') === '1')
  await motion.getByRole('button',{name:'Use dark mode'}).click()
  await motion.evaluate(() => document.fonts.ready)
  await motion.evaluate(() => document.querySelector('#motion').scrollIntoView())
  await motion.waitForFunction(() => document.querySelector('.motion-stage').style.getPropertyValue('--result-phase') === '1')
  assert.ok(!landingRequests.some(url => /huggingface\.co|translator\.worker|sourceLanguage-|\.wasm(?:$|\?)/.test(url)))
  if (process.env.SCREENSHOT_DIR) await motion.screenshot({path:process.env.SCREENSHOT_DIR+'/dark.png',fullPage:true})
  await motion.emulateMedia({reducedMotion:'reduce'})
  await motion.evaluate(() => window.scrollTo(0, 200))
  assert.equal(await motion.locator('.target-lane blockquote').evaluate(el => getComputedStyle(el).clipPath),'none')
  await motion.evaluate(() => window.scrollTo(0, 0))
  await motion.getByRole('link',{name:'Translate',exact:true}).click()
  assert.equal(new URL(motion.url()).hash,'#translator')
  assert.ok(await motion.locator('#translator textarea').isVisible())
  await motion.waitForFunction(() => document.activeElement?.id === 'source-text')
  await motion.close()
  console.log('theme persistence, scroll motion, reduced motion and playground link passed')

  // A narrow, reduced-motion layout still takes keyboard users directly to the editor.
  const narrow = await browser.newPage({viewport:{width:360,height:740},reducedMotion:'reduce'})
  const narrowRequests = []
  narrow.on('request', request => narrowRequests.push(request.url()))
  await narrow.goto(server.resolvedUrls.local[0] + '?lang=en')
  await narrow.waitForSelector('#translator')
  assert.equal(await narrow.locator('#source-text').inputValue(), '')
  assert.equal(await narrow.locator('.sample-result').textContent(), '¿Y si funciona?')
  assert.equal(await narrow.locator('#source-text').evaluate(el => el.getBoundingClientRect().top) < 740, true)
  await narrow.keyboard.press('Tab')
  assert.equal(await narrow.evaluate(() => document.activeElement?.textContent), 'Skip to translator')
  await narrow.keyboard.press('Enter')
  await narrow.waitForFunction(() => document.activeElement?.id === 'source-text')
  await narrow.keyboard.type('What if it works?')
  assert.equal(await narrow.locator('#source-text').inputValue(), 'What if it works?')
  const source = narrow.locator('#source-text')
  const shortHeight = await source.evaluate(el => el.offsetHeight)
  await source.fill(('A sentence that wraps in a narrow printed column. ').repeat(8).trim())
  await narrow.waitForFunction(previous => document.querySelector('#source-text').offsetHeight > previous, shortHeight)
  assert.ok(await source.evaluate(el => el.offsetHeight <= parseFloat(getComputedStyle(el).maxHeight) + 1))
  await source.fill('Short')
  await narrow.waitForFunction(previous => document.querySelector('#source-text').offsetHeight <= previous + 1, shortHeight)
  await narrow.locator('#source-text').fill('a'.repeat(480))
  assert.ok(await narrow.locator('#source-count').evaluate(el => el.classList.contains('at-limit')))
  await narrow.getByRole('button', {name:'Clear',exact:true}).click()
  assert.equal(await narrow.locator('#source-text').inputValue(), '')
  assert.equal(await narrow.evaluate(() => document.activeElement?.id), 'source-text')
  const summary = narrow.locator('.translation-options summary')
  const notesLink = narrow.locator('.book-notes > a')
  const closedLink = await notesLink.boundingBox()
  const closedNote = await narrow.locator('#motion').evaluate(el => el.getBoundingClientRect().top + window.scrollY)
  await summary.press('Enter')
  const openedLink = await notesLink.boundingBox()
  assert.equal(openedLink.x, closedLink.x)
  assert.equal(openedLink.width, closedLink.width)
  assert.ok(Math.abs((await narrow.locator('#motion').evaluate(el => el.getBoundingClientRect().top + window.scrollY)) - closedNote) < 1)
  await narrow.getByRole('radio', {name:/Quality/}).press('ArrowUp')
  assert.ok(await narrow.getByRole('radio', {name:/Fast/}).isChecked())
  await narrow.getByRole('radio', {name:/Fast/}).press('Escape')
  assert.equal(await narrow.locator('.translation-options').evaluate(el => el.open),false)
  assert.ok(await summary.evaluate(el => document.activeElement === el))

  assert.equal(new URL(narrow.url()).hash, '#translator')
  assert.ok(await narrow.evaluate(() => document.documentElement.scrollWidth <= innerWidth))
  assert.equal(await narrow.locator('.target-lane blockquote').evaluate(el => getComputedStyle(el, '::after').transform), 'none')
  assert.ok(!narrowRequests.some(url => /huggingface\.co|translator\.worker|sourceLanguage-|\.wasm(?:$|\?)/.test(url)))
  await narrow.close()
  console.log('narrow keyboard flow and deferred model download passed')

  // Test worker handling independently of network, model size and inference speed.
  const context = await browser.newContext({permissions:['clipboard-read','clipboard-write']})
  const app = await context.newPage()
  await app.addInitScript(() => {
    window.translationRequests = []
    window.Worker = class {
      postMessage(request) {
        window.translationRequests.push(request)
        setTimeout(() => this.onmessage({data:{type:'progress',id:request.id,percent:28}}),90)
        setTimeout(() => {
          if (request.text === 'Fail this') this.onerror()
          else this.onmessage({ data: {type:'result',id:request.id,text:'Una pregunta sencilla.',latency:75,device:'wasm',dtype:'q8'} })
        }, 350)
      }
      terminate() {} // Intentionally allow a late message.
    }
  })
  await app.goto(server.resolvedUrls.local[0] + '?lang=en&model=constructor')
  await app.getByRole('button', { name:'Try an example' }).click()
  await app.locator('textarea').press('Control+Enter')
  await app.waitForFunction(() => window.translationRequests.length === 1)
  await app.getByRole('progressbar',{name:'Current model file download'}).waitFor()
  await app.getByRole('button', { name:'Reverse translation direction',exact:true }).click()
  assert.equal(await app.locator('textarea').getAttribute('lang'),'es')
  await app.getByRole('button', { name:'Try an example' }).click()
  await app.getByRole('button', { name:'Translate locally' }).click()
  await app.getByRole('button', { name:'Copy',exact:true }).waitFor()
  await app.waitForFunction(() => document.querySelector('.latency')?.textContent?.includes('75 ms'))
  assert.equal(await app.locator('.translation-output').getAttribute('lang'),'en')
  assert.deepEqual(await app.evaluate(() => window.translationRequests.map(r => r.modelPath)),[
    'melser/es-en-translate-web-small-v67-en-es',
    'melser/es-en-translate-web-small-v67-es-en',
  ])
  await app.getByRole('button',{ name:'Copy',exact:true }).click()
  assert.equal(await app.evaluate(() => navigator.clipboard.readText()),'Una pregunta sencilla.')
  await app.getByRole('button',{ name:'Reverse translation direction',exact:true }).click()
  assert.equal(await app.locator('textarea').inputValue(),'Una pregunta sencilla.')
  await app.locator('textarea').fill('Cancel this')
  await app.getByRole('button',{ name:'Translate locally' }).click()
  await app.waitForFunction(() => window.translationRequests.length === 3)
  await app.getByRole('button',{ name:'Cancel',exact:true }).click()
  await app.locator('textarea').fill('Fail this')
  await app.getByRole('button',{ name:'Translate locally' }).click()
  await app.getByRole('status').getByText('Translation failed.',{exact:false}).waitFor()
  assert.equal(await app.locator('.translation-output').textContent(),'Translation will appear here.')
  const options = app.locator('.translation-options')
  assert.equal(await options.evaluate(el => el.open), false)
  await options.locator('summary').click()
  await options.getByRole('radio', {name:'Quality',exact:false}).focus()
  await app.keyboard.press('ArrowUp')
  assert.equal(await options.getByRole('radio', {name:'Fast',exact:false}).isChecked(), true)
  const languages = app.getByRole('group', {name:'Interface language'})
  await languages.getByRole('radio', {name:'English'}).focus()
  await app.keyboard.press('ArrowRight')
  assert.equal(await app.locator('html').getAttribute('lang'),'es')
  await app.reload()
  assert.equal(await app.locator('html').getAttribute('lang'),'es')
  await app.goto(server.resolvedUrls.local[0] + '?lang=en')
  const pasted = 'Veo las dos capturas nuevas. Las comparo con el resto de Margen para corregir la inconsistencia, no solo cambiar colores.'
  await app.locator('#source-text').fill(pasted)
  assert.equal(await app.locator('.source-warning').count(),0)
  await app.getByRole('button',{name:'Translate locally',exact:true}).click()
  await app.getByRole('button',{name:'Translate anyway',exact:true}).waitFor()
  assert.equal(await app.evaluate(() => window.translationRequests.length),0)
  await app.getByRole('button',{name:'Switch to Spanish → English',exact:true}).click()
  assert.equal(await app.locator('#source-text').getAttribute('lang'),'es')
  assert.equal(await app.locator('#source-text').inputValue(),pasted)
  await app.waitForFunction(() => window.translationRequests.length === 1)
  assert.ok((await app.evaluate(() => window.translationRequests[0].modelPath)).endsWith('es-en'))
  await app.goto(server.resolvedUrls.local[0] + '?lang=en')
  await app.locator('#source-text').fill(pasted)
  await app.getByRole('button',{name:'Translate locally',exact:true}).click()
  await app.getByRole('button',{name:'Translate anyway',exact:true}).click()
  await app.waitForFunction(() => window.translationRequests.length === 1)
  assert.ok((await app.evaluate(() => window.translationRequests[0].modelPath)).endsWith('en-es'))
  await context.close()
  // Regression: a slow or unavailable detector must never block translation.
  // a1.bin stays pending forever; translation must still start after the deadline.
  const stalled = await browser.newContext({ serviceWorkers: 'block' })
  const sp = await stalled.newPage()
  await sp.addInitScript(() => {
    window.translationRequests = []
    window.Worker = class {
      postMessage(request) {
        window.translationRequests.push(request)
        setTimeout(() => this.onmessage({ data: {type:'result',id:request.id,text:'x',latency:1,device:'wasm',dtype:'q8'} }), 50)
      }
      terminate() {}
    }
  })
  let detectorRequested = false
  await sp.route('**/a1.bin', () => {
    detectorRequested = true
  })
  await sp.goto(server.resolvedUrls.local[0] + '?lang=en&model=constructor')
  await sp.locator('#source-text').fill('The weather report predicts snow across the northern mountains tomorrow.')
  await sp.getByRole('button',{name:'Translate locally',exact:true}).click()
  await sp.waitForFunction(() => window.translationRequests.length === 1, null, {timeout: 8000})
  assert.ok(detectorRequested, 'test must hold the detector request open')
  await stalled.close()
  console.log('pending detector regression passed')
  console.log('worker lifecycle, cancellation, clipboard, persisted locale passed')
} finally {
  await browser?.close()
  server.httpServer.close()
}
