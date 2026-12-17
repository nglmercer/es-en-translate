/**
 * A1 language detector: hashed character n-gram evidence plus a small feature
 * head, int8-quantized to ~99 KB. Trained and evaluated in the LID pilot
 * (macro-F1 0.672 on the frozen suite, zero of 367 prediction changes after
 * quantization, 0.9/5.9 ms warm in Chromium). Detection only ever suggests;
 * it never copies or reroutes input by itself.
 */
export type A1Class = 'en' | 'es' | 'mixed' | 'other' | 'unknown'

let weights: Promise<Float32Array> | undefined

export function decodeA1(buffer: ArrayBuffer): Float32Array {
  const magic = new Uint8Array(buffer, 0, 4)
  if (String.fromCharCode(...magic) !== 'A1Q1') throw new Error('bad a1.bin magic')
  const scales = new Float32Array(buffer.slice(4, 16))
  const table = new Int8Array(buffer, 16, 3 * 32768)
  const tail = new Float32Array(buffer.slice(16 + 3 * 32768))
  const z = new Float32Array(98433)
  for (let c = 0; c < 3; c++) {
    for (let j = 0; j < 32768; j++) z[c * 32768 + j] = table[c * 32768 + j] * scales[c]
  }
  z.set(tail, 98304)
  return z
}

function load(base: string): Promise<Float32Array> {
  if (!weights) {
    const controller = new AbortController()
    const deadline = setTimeout(() => controller.abort(), 3000)
    const pending = fetch(`${base}a1.bin`, { signal: controller.signal })
      .then((r) => {
        if (!r.ok) throw new Error(`a1.bin ${r.status}`)
        return r.arrayBuffer()
      })
      .then(decodeA1)
      .finally(() => clearTimeout(deadline))
    weights = pending
    // A rejected load must not be cached: clear it so later detections retry.
    pending.catch(() => {
      if (weights === pending) weights = undefined
    })
  }
  return weights
}

const encoder = new TextEncoder()

function hash(text: string): number {
  const bytes = encoder.encode(text)
  let h = 0
  for (let j = 0; j < bytes.length; j += 4) {
    let k = bytes[j] | (bytes[j + 1] << 8) | (bytes[j + 2] << 16) | (bytes[j + 3] << 24)
    k = Math.imul(k, 0xcc9e2d51)
    k = Math.imul((k << 15) | (k >>> 17), 0x1b873593)
    h ^= k
    if (j + 4 <= bytes.length) h = (Math.imul((h << 13) | (h >>> 19), 5) + 0xe6546b64) | 0
  }
  h ^= bytes.length
  h = Math.imul(h ^ (h >>> 16), 0x85ebca6b)
  h = Math.imul(h ^ (h >>> 13), 0xc2b2ae35)
  return h ^ (h >>> 16)
}

function softmax(xs: number[]): number[] {
  const top = Math.max(...xs)
  const vals = xs.map((v) => Math.exp(v - top))
  const tot = vals.reduce((a, b) => a + b, 0)
  return vals.map((x) => x / tot)
}

function ngrams(word: string): number[] {
  const chars = Array.from(' ' + word.toLowerCase().replaceAll('ß', 'ss') + ' ')
  const out: number[] = []
  for (let n = 2; n <= Math.min(5, chars.length); n++) {
    for (let i = 0; i + n <= chars.length; i++) out.push(hash(chars.slice(i, i + n).join('')))
  }
  return out
}

function evidence(z: Float32Array, seq: number[][]): number[] {
  const h = new Map<number, number>()
  for (const row of seq) {
    for (const k of row) {
      const j = Math.abs(k) % 32768
      h.set(j, (h.get(j) ?? 0) + (k < 0 ? -1 : 1))
    }
  }
  let norm = 0
  for (const v of h.values()) norm += v * v
  norm = Math.sqrt(norm) || 1
  return [0, 1, 2].map((i) => {
    let v = z[98304 + i]
    for (const [j, k] of h) v += (k / norm) * z[32768 * i + j]
    return v
  })
}

export interface A1Result {
  pred: A1Class
  prob: number[]
}

export function detectWith(z: Float32Array, text: string): A1Result {
  const words =
    text.replace(/https?:\/\/\S+|www\.\S+|\S+@\S+|`[^`]+`/gu, ' ').match(/[\p{L}\p{Nl}\p{No}]+/gu) ?? []
  const n = words.length
  const k = words.reduce((a, b) => a + Array.from(b).length, 0)
  const seq = words.map(ngrams)
  const doc = evidence(z, seq)
  const ps = [softmax(doc)]
  for (let j = 0; j + 2 < n; j++) ps.push(softmax(evidence(z, seq.slice(j, j + 3))))
  const mean = (v: number[]) => v.reduce((a, b) => a + b, 0) / v.length
  const cols = [0, 1, 2].map((i) => ps.map((v) => v[i]))
  const max = cols.map((v) => Math.max(...v))
  const f = [
    ...doc,
    ...ps[0],
    ...cols.map((v) => Math.min(...v)),
    ...max,
    ...cols.map(mean),
    ...cols.map((v) => {
      const u = mean(v)
      return Math.sqrt(mean(v.map((x) => (x - u) ** 2)))
    }),
    Math.min(max[0], max[1]),
    Math.min(...cols.slice(0, 2).map((v) => mean(v.map((x) => +(x > 0.8))))),
    Math.log1p(n),
    Math.log1p(k),
    +(n < 3),
    +(k < 12),
  ]
  const p = softmax(
    [0, 1, 2, 3, 4].map((i) => f.reduce((u, v, j) => u + v * z[98307 + 24 * i + j], z[98427 + i]) / z[98432]),
  )
  const c = Math.max(...p)
  const i = p.indexOf(c)
  const pred: A1Class =
    n < 3 || k < 12 || c < [0.8, 0.8, 0.6, 0.95, 0][i]
      ? 'unknown'
      : (['en', 'es', 'mixed', 'other', 'unknown'] as const)[i]
  return { pred, prob: p }
}

/** Detects language with cached weights; load failures reject for callers to handle. */
export async function detectA1(text: string, base = import.meta.env.BASE_URL): Promise<A1Result> {
  return detectWith(await load(base), text)
}
