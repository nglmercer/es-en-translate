import { pipeline } from '@huggingface/transformers'
import fs from 'node:fs'

const testFile = process.argv[2]
const outputFile = process.argv[3] || 'quality-web-local.json'
const maxSamples = Number(process.argv[4] || 30)
if (!testFile) {
  console.error('usage: node quality-web-local.mjs <test.jsonl> [output.json] [max-samples]')
  process.exit(1)
}
const rows = fs.readFileSync(testFile, 'utf8').trim().split('\n').slice(0, maxSamples).map(JSON.parse)
const result = {}
for (const [direction, model, sourceKey] of [
  ['en-es', 'public/models/webtiny48k-en-es', 'en'],
  ['es-en', 'public/models/webtiny48k-es-en', 'es'],
]) {
  for (const dtype of ['q8', 'q4f16']) {
    const translator = await pipeline('translation', model, { dtype })
    const hyps = []
    for (const row of rows) {
      const out = await translator(row[sourceKey], { num_beams: 1, max_new_tokens: 96 })
      hyps.push(out[0].translation_text)
    }
    result[`${direction}-${dtype}`] = hyps
  }
}
fs.writeFileSync(outputFile, JSON.stringify(result))
