<script setup lang="ts">
import { computed, onBeforeUnmount, ref, watch } from 'vue'
import { ArrowLeftRight, ArrowDown, LockKeyhole, Copy } from '@lucide/vue'
import { useI18n, type Locale } from '../../locales/i18n'

const { locale, t } = useI18n()
const direction = ref<'en-es' | 'es-en'>('en-es')
function appAssetPath(path: string) {
  return new URL(path, window.location.href).pathname
}

const modelArtifactPrefixes = {
  v67: 'web-small-v67',
  v1: 'webtiny48k',
  v2: 'webv2-32k-d3',
  v2fast: 'webv2-32k-d2',
  v2d4: 'webv2-32k-d4',
} as const
type ModelVersion = keyof typeof modelArtifactPrefixes
const requestedModel = new URLSearchParams(window.location.search).get('model') as ModelVersion | null
const modelVersion: ModelVersion = requestedModel && Object.hasOwn(modelArtifactPrefixes, requestedModel) ? requestedModel : 'v67'
const modelArtifactPrefix = modelArtifactPrefixes[modelVersion]
const translatorModels = {
  'en-es': {
    local: appAssetPath(`./models/${modelArtifactPrefix}-en-es`),
    remote: `melser/es-en-translate-${modelArtifactPrefix}-en-es`,
  },
  'es-en': {
    local: appAssetPath(`./models/${modelArtifactPrefix}-es-en`),
    remote: `melser/es-en-translate-${modelArtifactPrefix}-es-en`,
  },
} as const
const samples = {
  'en-es': 'The best ideas often start with a simple question.',
  'es-en': 'Las mejores ideas suelen empezar con una pregunta sencilla.',
}
const inputText = ref('')
const maxLength = 480
const outputText = ref('')
const beams = ref(2)
const translating = ref(false)
const status = ref<'idle' | 'loading' | 'running' | 'ready' | 'error'>('idle')
const translatorStatus = computed(() => t({
  idle: 'statusNotLoaded', loading: 'statusLoading', running: 'translating',
  ready: 'statusReady', error: 'friendlyError',
}[status.value] as 'statusNotLoaded' | 'statusLoading' | 'translating' | 'statusReady' | 'friendlyError'))
const translatorMeta = ref('')
const copyStatus = ref('')
const sourceLocale = computed(() => direction.value === 'en-es' ? 'en' : 'es')
const targetLocale = computed(() => direction.value === 'en-es' ? 'es' : 'en')
const languageName = (code: Locale) => t(code === 'en' ? 'english' : 'spanish')
let worker: Worker | undefined
let requestId = 0
let controller: AbortController | undefined

function invalidate() {
  requestId++
  controller?.abort()
  if (translating.value) {
    worker?.terminate()
    worker = undefined
  }
  translating.value = false
  outputText.value = ''
  translatorMeta.value = ''
  copyStatus.value = ''
  status.value = 'idle'
}

watch([inputText, direction, beams], invalidate, { flush: 'sync' })
watch(locale, () => { copyStatus.value = '' })
onBeforeUnmount(() => { controller?.abort(); worker?.terminate() })

function reverseDirection() {
  const result = outputText.value
  direction.value = direction.value === 'en-es' ? 'es-en' : 'en-es'
  if (result.length && result.length <= maxLength) inputText.value = result
}
async function copyTranslation() {
  const result = outputText.value
  if (!result) return
  try {
    await navigator.clipboard.writeText(result)
    if (result === outputText.value) copyStatus.value = 'copied'
  } catch {
    if (result === outputText.value) copyStatus.value = 'copyError'
  }
}

function fail() {
  worker?.terminate()
  worker = undefined
  translating.value = false
  status.value = 'error'
}

function ensureWorker() {
  if (worker) return worker
  const current = new Worker(new URL('./translator.worker.ts', import.meta.url), { type: 'module' })
  worker = current
  current.onmessage = ({ data: message }) => {
    if (worker !== current || message.id !== requestId) return
    if (message.type === 'result') {
      if (!message.text?.trim()) { fail(); return }
      outputText.value = message.text
      translating.value = false
      translatorMeta.value = `${message.latency.toFixed(0)} ms · ${message.device.toUpperCase()} · ${message.dtype.toUpperCase()}`
      status.value = 'ready'
    } else if (message.type === 'error') {
      fail()
    } else if (message.type === 'translating') {
      status.value = 'running'
    }
  }
  current.onerror = current.onmessageerror = () => { if (worker === current) fail() }
  return current
}

async function resolveTranslatorModel(selected: typeof direction.value, signal: AbortSignal) {
  const spec = translatorModels[selected]
  if (import.meta.env.DEV || new URLSearchParams(window.location.search).has('local-model')) {
    try {
      const response = await fetch(`${spec.local}/config.json`, { method: 'HEAD', signal })
      if (response.ok && response.headers.get('content-type')?.includes('json')) return spec.local
    } catch { /* No local model configured. */ }
  }
  return spec.remote
}

async function translateNow() {
  const input = inputText.value.trim()
  if (!input || input.length > maxLength || translating.value) return
  const id = ++requestId
  const selected = direction.value
  const beamSize = beams.value
  const signal = (controller = new AbortController()).signal
  translating.value = true
  outputText.value = ''
  translatorMeta.value = ''
  copyStatus.value = ''
  status.value = 'loading'
  try {
    const modelPath = await resolveTranslatorModel(selected, signal)
    if (id !== requestId) return
    ensureWorker().postMessage({
      id, type: 'translate', text: input, modelPath, sourcePrefix: '',
      beams: beamSize, maxNewTokens: 256,
      preferWebGPU: new URLSearchParams(window.location.search).has('webgpu'),
    })
  } catch {
    if (id === requestId) fail()
  }
}

</script>

<template>
    <section id="translator" class="translator" :aria-label="t('demoAria')">
      <div class="hero">
        <p class="eyebrow"><LockKeyhole :size="14"/> {{ t('privacyLabel') }}</p>
        <h1>{{ t('heroTitle') }}</h1>
        <p class="lede">{{ t('heroDetail') }}</p>
      </div>
      <div class="workspace">
        <div class="editor">
          <div class="pane">
            <div class="pane-head">
              <label for="source-text">{{ languageName(sourceLocale) }}</label>
              <button class="subtle" type="button" @click="inputText = samples[direction]">{{ t('example') }}</button>
            </div>
            <textarea id="source-text" v-model="inputText" rows="5" :maxlength="maxLength"
              :lang="sourceLocale" :aria-label="t('inputAria')" :placeholder="t('inputPlaceholder')"
              @keydown.ctrl.enter.prevent="translateNow" @keydown.meta.enter.prevent="translateNow"></textarea>
            <div class="pane-foot">
              <button class="subtle" type="button" :disabled="!inputText" @click="inputText = ''">{{ t('clear') }}</button>
              <span>{{ inputText.length }} / {{ maxLength }}</span>
            </div>
          </div>
          <button class="direction swap" type="button" :aria-label="t('reverseDirection')" :title="t('reverseDirection')" @click="reverseDirection"><ArrowLeftRight :size="19"/></button>
          <div class="pane result-pane">
            <div class="pane-head">
              <span>{{ languageName(targetLocale) }}</span>
              <button class="subtle" type="button" :disabled="!outputText" @click="copyTranslation"><Copy :size="14"/> {{ t('copy') }}</button>
            </div>
            <div class="translation-output" :class="{ placeholder: !outputText }" :lang="outputText ? targetLocale : locale" aria-live="polite">{{ outputText || t('outputPlaceholder') }}</div>
            <div class="pane-foot"><span aria-live="polite">{{ copyStatus === 'copied' ? t('copied') : copyStatus === 'copyError' ? t('copyError') : '' }}</span><span v-if="translatorMeta" class="latency">{{ translatorMeta }}</span></div>
          </div>
        </div>
        <div class="translate-actions">
          <div class="execution">
            <button class="primary" :disabled="translating || !inputText.trim()" @click="translateNow">
              {{ translating ? t('translating') : t('translate') }}
            </button>
            <button v-if="translating" class="subtle" @click="invalidate">{{ t('cancel') }}</button>
            <span class="status" :class="{ error: status === 'error' }" role="status">{{ status === 'idle' || status === 'ready' ? '' : translatorStatus }}</span>
          </div>
          <div class="switch beam-picker" role="group" :aria-label="t('beamAria')">
            <button :aria-pressed="beams === 1" @click="beams = 1">{{ t('fast') }}</button>
            <button :aria-pressed="beams === 2" @click="beams = 2">{{ t('quality') }}</button>
          </div>
        </div>
      </div>
      <div class="demo-footer">
        <span>{{ t('modelDownload', { version: modelVersion === 'v67' ? 'Small v67' : modelVersion }) }}</span>
        <a href="#benchmarks">{{ t('viewBenchmarks') }} <ArrowDown :size="15"/></a>
      </div>
    </section>
</template>
