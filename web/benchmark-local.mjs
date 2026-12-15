import { pipeline } from '@huggingface/transformers'
import { writeFile } from 'node:fs/promises'

const modelPath = process.argv[2] || 'public/models/webtiny48k-en-es'
const dtype = process.argv[3] || 'q8'
const beams = Number(process.argv[4] || 1)
const runs = Number(process.argv[5] || 3)
const texts = [
  'Hello world. How are you?',
  'This is a test of the translation system.',
  'I would like a cup of coffee, please.',
  'The weather is very nice today.',
  'Where is the nearest train station?',
]

const startedLoad = performance.now()
const translator = await pipeline('translation', modelPath, { dtype })
const loadMs = performance.now() - startedLoad

for (const text of texts.slice(0, 2)) {
  await translator(text, { num_beams: beams, max_new_tokens: 64 })
}

const latencies = []
const outputs = []
for (let run = 0; run < runs; run++) {
  for (const text of texts) {
    const started = performance.now()
    const output = await translator(text, { num_beams: beams, max_new_tokens: 64 })
    latencies.push(performance.now() - started)
    if (run === 0) outputs.push({ source: text, target: output[0].translation_text })
  }
}
latencies.sort((a, b) => a - b)
const sum = latencies.reduce((a, b) => a + b, 0)
const result = {
  modelPath,
  dtype,
  beams,
  loadMs: Number(loadMs.toFixed(1)),
  meanMs: Number((sum / latencies.length).toFixed(1)),
  p50Ms: Number(latencies[Math.floor(latencies.length / 2)].toFixed(1)),
  minMs: Number(latencies[0].toFixed(1)),
  maxMs: Number(latencies.at(-1).toFixed(1)),
  sentencesPerSecond: Number((1000 / (sum / latencies.length)).toFixed(2)),
  outputs,
}
console.log(JSON.stringify(result, null, 2))
if (process.env.BENCHMARK_OUT) await writeFile(process.env.BENCHMARK_OUT, JSON.stringify(result, null, 2))
