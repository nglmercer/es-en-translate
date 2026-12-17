import assert from 'node:assert/strict'
import { sourceLanguageHint } from '../../src/features/translator/sourceLanguage.ts'

const fixtures = [
  ['Veo las dos capturas nuevas. Las comparo con el resto de Margen para corregir la inconsistencia, no solo cambiar colores.', 'es'],
  ['Necesito revisar las facturas antes de cerrar el mes.', 'es'],
  ['He cerrado el archivo sin guardar.', 'es'],
  ['The weather report predicts snow across the northern mountains tomorrow.', 'en'],
  ['Did you see the screenshot?', 'en'],
  ['Please verify the results.', 'en'],
  ['Bonjour, nous devons vérifier les résultats avant de publier.', undefined],
  ['Devo verificare il rapporto prima di inviarlo.', undefined],
  ['今日はとても良い天気です。', undefined],
  ['Hello.', undefined],
  ['2026 👋 https://example.org/download?lang=english', undefined],
  ['Please verify the results. Necesito aprobar el informe.', undefined],
]
for (const [input, expected] of fixtures) assert.equal(sourceLanguageHint(input), expected, input)
console.log(fixtures.length, 'language-detection fixtures passed')
