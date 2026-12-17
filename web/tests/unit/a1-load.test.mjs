import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { detectA1 } from '../../src/features/translator/a1Detector.ts'

const buf = readFileSync(new URL('../../public/a1.bin', import.meta.url))
const good = buf.buffer.slice(buf.byteOffset, buf.byteOffset + buf.byteLength)
const text = 'The weather report predicts snow across the northern mountains tomorrow.'

// Regression: a rejected first load must not stay cached — the next detection
// retries the fetch and recovers.
let calls = 0
globalThis.fetch = async (_url, { signal }) => {
  calls++
  if (calls === 1) return { ok: false, status: 500 }
  if (calls === 2) return new Promise((_, reject) => { signal.addEventListener('abort', () => reject(signal.reason), { once: true }) })
  return { ok: true, arrayBuffer: async () => good }
}
await assert.rejects(() => detectA1(text, ''))
await assert.rejects(() => detectA1(text, ''), { name: 'AbortError' })
const recovered = await detectA1(text, '')
assert.equal(recovered.pred, 'en')
assert.equal(calls, 3, 'detections must retry failed and timed-out fetches')
console.log('a1-load regression passed')
