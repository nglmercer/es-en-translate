/// <reference lib="webworker" />

import { env, pipeline } from '@huggingface/transformers'

env.allowLocalModels = true
env.useBrowserCache = true

type TranslateRequest = {
  id: number
  type: 'translate'
  text: string
  modelPath: string
  sourcePrefix: string
  beams: number
  maxNewTokens: number
  preferWebGPU: boolean
}

type TranslatorInstance = {
  translator: any
  device: string
  dtype: string
}

const translators = new Map<string, Promise<TranslatorInstance>>()
let queue: Promise<void> = Promise.resolve()

function post(message: Record<string, unknown>) {
  self.postMessage(message)
}

async function createTranslator(modelPath: string, preferWebGPU: boolean, id: number): Promise<TranslatorInstance> {
  // Hub ids (owner/repo) must load from the remote host: with local models
  // allowed, the library first probes /models/<owner>/<repo> and a dev-server
  // SPA fallback can answer that probe with HTML instead of a 404.
  env.allowLocalModels = !/^[\w.-]+\/[\w.-]+$/.test(modelPath)
  const wantsWebGPU = preferWebGPU && typeof navigator !== 'undefined' && 'gpu' in navigator
  const attempts = wantsWebGPU
    ? [
        { device: 'webgpu', dtype: 'q4f16' },
        { device: 'wasm', dtype: 'q8' },
      ]
    : [{ device: 'wasm', dtype: 'q8' }]

  let lastError: unknown
  for (const attempt of attempts) {
    try {
      post({ type: 'status', status: `loading-${attempt.device}-${attempt.dtype}` })
      const translator = await pipeline('translation', modelPath, {
        device: attempt.device,
        dtype: attempt.dtype,
        progress_callback: (progress: Record<string, unknown>) => {
          if (progress.status === 'progress' && typeof progress.progress === 'number' && /\.onnx($|\.)/.test(String(progress.file))) {
            post({ type: 'progress', id, percent: progress.progress })
          }
        },
      } as Record<string, unknown>)
      return { translator, ...attempt }
    } catch (error) {
      lastError = error
      console.warn(`translator backend failed: ${attempt.device}/${attempt.dtype}`, error)
      post({ type: 'status', status: `failed-${attempt.device}-${attempt.dtype}: ${error instanceof Error ? error.message : String(error)}` })
    }
  }
  throw lastError
}

function loadTranslator(modelPath: string, preferWebGPU: boolean, id: number) {
  const key = `${modelPath}|${preferWebGPU ? 'webgpu' : 'wasm'}`
  let instance = translators.get(key)
  if (!instance) {
    instance = createTranslator(modelPath, preferWebGPU, id)
    translators.set(key, instance)
    instance.catch(() => translators.delete(key))
  }
  return instance
}

async function handle(request: TranslateRequest) {
  const started = performance.now()
  const { translator, device, dtype } = await loadTranslator(request.modelPath, request.preferWebGPU, request.id)
  post({ type: 'translating', id: request.id })
  const input = request.sourcePrefix ? `${request.sourcePrefix} ${request.text}` : request.text
  const output = await translator(input, {
    num_beams: request.beams,
    max_new_tokens: request.maxNewTokens,
  })
  const latency = performance.now() - started
  post({
    type: 'result',
    id: request.id,
    text: output?.[0]?.translation_text ?? '',
    latency,
    device,
    dtype,
  })
}

self.onmessage = (event: MessageEvent<TranslateRequest>) => {
  const request = event.data
  queue = queue
    .then(() => handle(request))
    .catch((error) => {
      post({
        type: 'error',
        id: request.id,
        error: error instanceof Error ? error.message : String(error),
      })
    })
}
