<script setup lang="ts">
import { useFitTextarea } from './useFitTextarea'
import { computed, onBeforeUnmount, ref, watch } from 'vue'
import { ArrowLeftRight, ArrowDown, ArrowUpRight, ChevronDown, Copy, LockKeyhole } from '@lucide/vue'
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
  'en-es': 'What if it works?',
  'es-en': '¿Y si funciona?',
}
const inputText = ref('')
const sourceInput = ref<HTMLTextAreaElement>()
useFitTextarea(sourceInput, inputText)
const modeDisclosure = ref<HTMLDetailsElement>()
const downloadPercent = ref<number | null>(null)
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
const showingSample = computed(() => !inputText.value && status.value === 'idle')
const sampleTranslation = computed(() => samples[direction.value === 'en-es' ? 'es-en' : 'en-es'])
const languageName = (code: Locale) => t(code === 'en' ? 'english' : 'spanish')
const detectedSource = ref<Locale>()
let detectionTicket = 0
const wrongDirection = computed(() => Boolean(detectedSource.value && detectedSource.value !== sourceLocale.value))
const nextDirection = computed(() => t('swapTo', {from: languageName(targetLocale.value), to: languageName(sourceLocale.value)}))
let worker: Worker | undefined
let requestId = 0
let controller: AbortController | undefined

function invalidate() {
  requestId++
  detectionTicket++
  detectedSource.value = undefined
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
  downloadPercent.value = null
}

watch([inputText, direction, beams], invalidate, { flush: 'sync' })
watch(locale, () => { copyStatus.value = '' })
onBeforeUnmount(() => {
  detectionTicket++
  requestId++
  controller?.abort()
  worker?.terminate()
})

function tryExample() {
  inputText.value = samples[direction.value]
  sourceInput.value?.focus({ preventScroll: true })
  sourceInput.value?.select()
}
function clearSource() {
  inputText.value = ''
  sourceInput.value?.focus({ preventScroll: true })
}
function closeModes(event: KeyboardEvent) {
  if (event.key !== 'Escape' || !modeDisclosure.value?.open) return
  event.preventDefault()
  modeDisclosure.value.open = false
  modeDisclosure.value.querySelector('summary')?.focus()
}
function useDetectedDirection() {
  const detected = detectedSource.value
  if (!detected) return
  direction.value = detected === 'en' ? 'en-es' : 'es-en'
  void translateNow(true)
}
async function checkThenTranslate() {
  const input = inputText.value.trim()
  if (!input || input.length > maxLength || translating.value) return
  const ticket = ++detectionTicket
  let hint: Locale | undefined
  let deadline: ReturnType<typeof setTimeout> | undefined
  try {
    // Bound the optional hint, including the lazy module load.
    const detection = await Promise.race([
      import('./a1Detector').then(({ detectA1 }) => detectA1(input)),
      new Promise<undefined>((resolve) => { deadline = setTimeout(() => resolve(undefined), 1000) }),
    ])
    if (detection && (detection.pred === 'en' || detection.pred === 'es')) hint = detection.pred
  } catch { /* Translation remains available. */ }
  finally { clearTimeout(deadline) }
  if (ticket !== detectionTicket) return
  if (hint && hint !== sourceLocale.value) {
    detectedSource.value = hint
    return
  }
  await translateNow(true)
}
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
    } else if (message.type === 'progress' && status.value === 'loading') {
      if (Number.isFinite(message.percent)) downloadPercent.value = Math.max(0, Math.min(100, Math.floor(message.percent)))
    } else if (message.type === 'translating') {
      downloadPercent.value = null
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

async function translateNow(clearHint = false) {
  const input = inputText.value.trim()
  if (!input || input.length > maxLength || translating.value) return
  if (clearHint) detectedSource.value = undefined
  const id = ++requestId
  const selected = direction.value
  const beamSize = beams.value
  const signal = (controller = new AbortController()).signal
  translating.value = true
  outputText.value = ''
  translatorMeta.value = ''
  copyStatus.value = ''
  downloadPercent.value = null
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
  <section id="translator" class="translator" aria-labelledby="book-title">
    <div class="book-intro">
      <p class="eyebrow"><span class="edition-dot" aria-hidden="true"></span>{{ t('landingKicker') }}</p>
      <h1 id="book-title">{{ t('heroTitle') }}</h1>
      <p class="lede"><LockKeyhole :size="15" aria-hidden="true"/> {{ t('landingDetail') }}</p>
    </div>
    <div class="workspace">
      <div class="editor">
        <div class="pane">
          <div class="pane-head">
            <label for="source-text"><span aria-hidden="true">01</span> {{ languageName(sourceLocale) }}</label>
            <button class="subtle" type="button" @click="tryExample">{{ t('example') }} <ArrowUpRight :size="13" aria-hidden="true"/></button>
          </div>
          <div class="page-body" :class="{ 'long-copy': inputText.length > 100 }">
            <span class="page-note" id="source-note">{{ inputText ? t('sourceText') : t('samplePrompt') }}</span>
            <textarea id="source-text" ref="sourceInput" v-model="inputText" rows="3" :maxlength="maxLength"
              :lang="sourceLocale" :aria-label="t('inputAria')" aria-describedby="source-note source-count"
              :placeholder="samples[direction]" spellcheck="true" enterkeyhint="enter"
              @keydown.ctrl.enter.prevent="checkThenTranslate" @keydown.meta.enter.prevent="checkThenTranslate"></textarea>
          </div>
          <div class="pane-foot">
            <button class="subtle" type="button" :disabled="!inputText" @click="clearSource">{{ t('clear') }}</button>
            <span id="source-count" :class="{ 'at-limit': inputText.length === maxLength }">{{ inputText.length }} / {{ maxLength }}</span>
          </div>
          <div v-if="wrongDirection" class="source-warning">
            <span role="status">{{ t('directionHint', { language: languageName(detectedSource!) }) }}</span>
            <button class="subtle" type="button" @click="useDetectedDirection">{{ nextDirection }}</button>
            <button class="subtle" type="button" @click="translateNow(true)">{{ t('translateAnyway') }}</button>
          </div>
          <div class="translate-actions">
            <div class="execution">
              <button class="primary" :disabled="translating || !inputText.trim()" @click="checkThenTranslate">
                {{ translating ? t('translating') : t('translate') }} <ArrowUpRight :size="15" aria-hidden="true"/>
              </button>
              <button v-if="translating" class="subtle" type="button" @click="invalidate">{{ t('cancel') }}</button>
            </div>
            <progress v-if="status === 'loading' && downloadPercent !== null" :value="downloadPercent" max="100" :aria-label="t('modelFileProgress')"/>
            <span class="status" :class="{ error: status === 'error' }" role="status">{{ status === 'idle' || status === 'ready' ? '' : translatorStatus }}</span>
          </div>
        </div>
        <button class="direction swap" type="button" :aria-label="t('reverseDirection')"
          :title="nextDirection" @click="reverseDirection"><ArrowLeftRight :size="17" aria-hidden="true"/></button>
        <div class="pane result-pane">
          <div class="pane-head">
            <span class="result-lang"><span aria-hidden="true">02</span> {{ languageName(targetLocale) }}</span>
            <button class="subtle" type="button" :disabled="!outputText" @click="copyTranslation"><Copy :size="14" aria-hidden="true"/> {{ t('copy') }}</button>
          </div>
          <div class="page-body" :class="{ 'long-copy': outputText.length > 100 }">
            <span class="page-note">{{ t(showingSample ? 'sampleResult' : 'resultText') }}</span>
            <div class="translation-output" :class="{ placeholder: !outputText, 'sample-result': showingSample }"
              :lang="outputText || showingSample ? targetLocale : locale" aria-live="polite">{{ outputText || (showingSample ? sampleTranslation : t('outputPlaceholder')) }}</div>
          </div>
          <div class="pane-foot"><span aria-live="polite">{{ copyStatus === 'copied' ? t('copied') : copyStatus === 'copyError' ? t('copyError') : '' }}</span><span v-if="translatorMeta" class="latency">{{ translatorMeta }}</span></div>
        </div>
      </div>
    </div>
    <div class="book-notes">
      <details ref="modeDisclosure" class="translation-options" @keydown="closeModes">
        <summary><span><small>{{ t('translationOptions') }}</small><strong>{{ t(beams === 1 ? 'fast' : 'quality') }}</strong></span><ChevronDown :size="16" aria-hidden="true"/></summary>
        <fieldset class="mode-picker">
          <legend class="visually-hidden">{{ t('beamAria') }}</legend>
          <label>
            <input v-model="beams" type="radio" name="translation-mode" :value="1">
            <span><strong>{{ t('fast') }}</strong><small>{{ t('fastHint') }}</small></span>
          </label>
          <label>
            <input v-model="beams" type="radio" name="translation-mode" :value="2">
            <span><strong>{{ t('quality') }}</strong><small>{{ t('qualityHint') }}</small></span>
          </label>
        </fieldset>
      </details>
      <span class="model-note">{{ t('modelDownload', { version: modelVersion === 'v67' ? 'Small v67' : modelVersion }) }}</span>
      <a href="#benchmarks">{{ t('viewBenchmarks') }} <ArrowDown :size="15"/></a>
    </div>
  </section>
</template>
