import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { decodeA1, detectWith } from '../../src/features/translator/a1Detector.ts'

const buf = readFileSync(new URL('../../public/a1.bin', import.meta.url))
const z = decodeA1(buf.buffer.slice(buf.byteOffset, buf.byteOffset + buf.byteLength))

// Hand-checkable detection expectations: language class only, frozen in the
// LID pilot suite. Mixed input must never report a single source language.
const fixtures = [
  ['Ya revisé las capturas.  Todo está correcto.', 'es'],
  ['Did you see Avengers Doomsday yesterday?', 'en'],
  ['Necesito revisar las facturas antes de cerrar el mes.', 'es'],
  ['The weather report predicts snow across the northern mountains tomorrow.', 'en'],
  ['¿Viste la película Avengers Doomsday? The trailer looked great.', 'mixed'],
  ['Mira, tengo mi PC aquí, but I left the charger upstairs.', 'mixed'],
  ['Fix the layout, pero no cambies el título.', 'mixed'],
  ['Bonjour, nous devons vérifier les résultats avant de publier.', 'other'],
]
for (const [input, expected] of fixtures) {
  assert.equal(detectWith(z, input).pred, expected, input)
}
// Short or nonlinguistic input must abstain rather than guess.
for (const input of ['No', 'OK', '👋', 'https://example.org/x']) {
  assert.equal(detectWith(z, input).pred, 'unknown', input)
}
// Quantization guardrail: probabilities stay in range and sum to 1.
for (const [input] of fixtures.slice(0, 2)) {
  const { prob } = detectWith(z, input)
  assert.ok(Math.abs(prob.reduce((a, b) => a + b) - 1) < 1e-5)
  assert.ok(prob.every((p) => p >= 0 && p <= 1))
}
console.log(fixtures.length + 4, 'a1-detector fixtures passed')
