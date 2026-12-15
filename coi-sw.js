const isolationHeaders = {
  'Cross-Origin-Opener-Policy': 'same-origin',
  'Cross-Origin-Embedder-Policy': 'credentialless',
}

self.addEventListener('install', () => self.skipWaiting())

self.addEventListener('activate', event => {
  event.waitUntil(self.clients.claim())
})

function withIsolationHeaders(response) {
  if (response.status === 0) return response
  const headers = new Headers(response.headers)
  for (const [name, value] of Object.entries(isolationHeaders)) headers.set(name, value)
  return new Response(response.body, {
    status: response.status,
    statusText: response.statusText,
    headers,
  })
}

const inflightOnnx = new Map()

async function compressedOnnxBuffer(url, request) {
  let job = inflightOnnx.get(url)
  if (!job) {
    job = (async () => {
      const compressedRequest = new Request(`${url}.gz`, {
        mode: request.mode,
        credentials: 'omit',
        cache: request.cache,
        redirect: 'follow',
      })
      const compressed = await fetch(compressedRequest)
      if (!compressed.ok || !compressed.body) return null
      const compressedBytes = await compressed.arrayBuffer()
      const bytes = new Uint8Array(compressedBytes)
      if (bytes[0] !== 0x1f || bytes[1] !== 0x8b) return compressedBytes
      const stream = new Response(compressedBytes).body.pipeThrough(new DecompressionStream('gzip'))
      return new Response(stream).arrayBuffer()
    })()
    inflightOnnx.set(url, job)
    const clear = () => inflightOnnx.delete(url)
    job.then(
      () => setTimeout(clear, 30000),
      clear,
    )
  }
  return job
}

async function compressedOnnxResponse(request) {
  if (!request.url.endsWith('.onnx') || request.headers.has('range')) return null
  if (!('DecompressionStream' in self)) return null

  try {
    const body = await compressedOnnxBuffer(request.url, request)
    if (!body) return null
    return new Response(body, {
      status: 200,
      headers: {
        'Content-Type': 'application/octet-stream',
        'Content-Length': String(body.byteLength),
        'X-Model-Compression': 'gzip',
      },
    })
  } catch {
    return null
  }
}

self.addEventListener('fetch', event => {
  if (event.request.method !== 'GET') return

  event.respondWith((async () => {
    const compressed = await compressedOnnxResponse(event.request)
    const response = compressed || await fetch(event.request)
    return withIsolationHeaders(response)
  })())
})
