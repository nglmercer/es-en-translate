import { pipeline } from '@huggingface/transformers'
import fs from 'node:fs'

const [model, direction, testFile, outputFile, maxSamplesArg, beamsArg] = process.argv.slice(2)
if (!model || !direction || !testFile || !outputFile) {
  console.error('usage: node quality-one-model.mjs <model> <en-es|es-en> <test.jsonl> <output.jsonl> [max-samples] [beams]')
  process.exit(1)
}
const maxSamples = Number(maxSamplesArg || 30)
const beams = Number(beamsArg || 2)
const sourceKey = direction === 'en-es' ? 'en' : 'es'
const targetKey = direction === 'en-es' ? 'es' : 'en'
const rows = fs.readFileSync(testFile, 'utf8').trim().split('\n').slice(0, maxSamples).map(JSON.parse)
const translator = await pipeline('translation', model, { dtype: 'q8' })
const lines = []
for (const row of rows) {
  const generated = await translator(row[sourceKey], { num_beams: beams, max_new_tokens: 96 })
  lines.push(JSON.stringify({ source: row[sourceKey], reference: row[targetKey], hypothesis: generated[0].translation_text }))
}
fs.writeFileSync(outputFile, lines.join('\n') + '\n')
