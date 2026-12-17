<script setup lang="ts">
import { computed, onBeforeUnmount, ref, watch } from 'vue'
import { ArrowUpRight, ArrowLeftRight, ArrowDown, Languages, Info, CodeXml, Copy, LockKeyhole } from '@lucide/vue'
import data from '../../artifacts/es-en-translate/benchmarks.json'
import { useI18n, type Locale } from './i18n'

const { locale, t, setLocale } = useI18n()
const github = 'https://github.com/nglmercer/es-en-translate'
const direction = ref<'en-es' | 'es-en'>('en-es')
const benchmarkDirection = ref<'en-es' | 'es-en'>('en-es')
const datasets = {
  flores1012: 'FLORES-200',
  wmt24pp959: 'WMT24++',
  opus300: 'OPUS',
}
const dataset = ref<keyof typeof datasets>('flores1012')
const metrics = { bleu: 'BLEU', 'chrf++': 'chrF++', cpu: 'CPU', gpu: 'GPU' }
const metric = ref<keyof typeof metrics>('bleu')
const speed = computed(() => metric.value === 'cpu' || metric.value === 'gpu')
const models = ['base', 'small', 'tiny'] as const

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
function reverseBenchmarkDirection() {
  benchmarkDirection.value = benchmarkDirection.value === 'en-es' ? 'es-en' : 'en-es'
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

const rows = computed(() => {
  const d = benchmarkDirection.value
  const m = metric.value
  const items: { key: string; name: string; score: number; detail: string; url: string }[] = models.map(key => {
    const model = data.models[key]
    const score = m === 'cpu' ? model.cpu_batch64_opus300_sentences_per_second[d]
      : m === 'gpu' ? model.cuda_batch256_opus300_sentences_per_second[d]
      : model[dataset.value][d][m]
    return {
      key, name: key[0].toUpperCase() + key.slice(1), score,
      detail: (model.parameters_per_direction / 1e6).toFixed(1) + 'M · ' + model.artifact_size_mb_per_direction + ' MB',
      url: 'https://huggingface.co/melser/es-en-translate-' + key + '-' + d + '-v3',
    }
  })
  if (m === 'bleu') {
    const v67 = data.models.smallv67
    items.push({
      key: 'smallv67', name: 'Small v67',
      score: v67[dataset.value][d].bleu,
      detail: (v67.parameters_per_direction / 1e6).toFixed(1) + 'M · ' + v67.artifact_size_mb_per_direction + ' MB',
      url: 'https://huggingface.co/melser/es-en-translate-small-' + d + '-v67',
    })
  }
  if (m === 'cpu' || m === 'gpu') return items.sort((a,b) => b.score - a.score)
  return [...items, {
    key: 'reference', name: data.reference.name, detail: t('reference'), url: '',
    score: data.reference[dataset.value][d][m],
  }].sort((a,b) => b.score - a.score)
})
const limit = computed(() => {
  const step = metric.value === 'gpu' ? 50 : 10
  return Math.ceil(rows.value[0].score / step) * step
})
const notes = computed(() => {
  if (speed.value) return (metric.value === 'cpu' ? data.hardware.cpu + ' · batch 64' : data.hardware.gpu + ' · batch 256')
    + t('noteSpeed')
  return {
    flores1012: t('noteFlores'),
    wmt24pp959: t('noteWmt'),
    opus300: t('noteOpus'),
  }[dataset.value]
})
</script>

<template>
  <a class="skip-link" href="#translator">{{ t('skipLink') }}</a>
  <header class="topbar">
    <nav class="wrap" :aria-label="t('navAria')">
      <a class="brand" href="#translator"><Languages :size="19"/> ES–EN Translate</a>
      <div class="nav-actions">
        <a class="nav-bench" href="#benchmarks">{{ t('benchmarksNav') }}</a>
        <select :value="locale" :aria-label="t('languageAria')"
          @change="setLocale(($event.target as HTMLSelectElement).value as Locale)">
          <option value="en">EN</option>
          <option value="es">ES</option>
        </select>
        <a class="github-link" :href="github" aria-label="GitHub"><CodeXml :size="18"/><span>GitHub</span></a>
      </div>
    </nav>
  </header>
  <main class="wrap">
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
    <section id="benchmarks" class="benchmarks" :aria-label="t('benchmarksAria')">
      <div class="section-head">
        <div><p class="eyebrow">{{ t('benchmarksKicker') }}</p><h2>{{ t('title') }}</h2></div>
        <button class="bench-direction" type="button" :aria-label="t('benchmarkDirection')" @click="reverseBenchmarkDirection">
          {{ languageName(benchmarkDirection === 'en-es' ? 'en' : 'es') }} <ArrowLeftRight :size="16"/> {{ languageName(benchmarkDirection === 'en-es' ? 'es' : 'en') }}
        </button>
      </div>
      <div class="controls">
        <div class="switch" role="group" :aria-label="t('metricAria')">
          <button v-for="(label, key) in metrics" :key="key" :aria-pressed="metric === key"
            @click="metric = key">{{ label }}</button>
        </div>
        <select v-if="!speed" v-model="dataset" :aria-label="t('datasetAria')">
          <option v-for="(label, key) in datasets" :key="key" :value="key">{{ label }}</option>
        </select>
        <b v-else>OPUS</b>
      </div>
      <p class="unit">{{ speed ? t('sentencesPerSecond') : metrics[metric] + ' ' + t('score') }} · {{ t('higherBetter') }}</p>
      <div class="chart" aria-live="polite">
        <div v-for="row in rows" :key="row.key" class="row" :class="row.key">
          <div class="label">
            <a v-if="row.url" :href="row.url" :title="t('openOnHf', { name: row.name })">
              {{ row.name }} <ArrowUpRight :size="15"/>
            </a>
            <strong v-else>{{ row.name }}</strong>
            <span>{{ row.detail }}</span>
          </div>
          <div class="track">
            <div class="bar" :style="{width: row.score / limit * 100 + '%'}"></div>
            <span class="score">{{ row.score.toFixed(speed ? 1 : 2) }}</span>
          </div>
        </div>
        <div class="axis" aria-hidden="true">
          <span v-for="i in 6" :key="i">{{ limit * (i-1) / 5 }}</span>
        </div>
      </div>
      <aside><Info :size="16"/><div>{{ notes }} <p>{{ t('sizesNote') }}</p></div></aside>
    </section>
    <footer>
      <span>{{ t('footerChoose') }}</span>
      <a :href="github + '/blob/main/artifacts/es-en-translate/benchmarks.json'">{{ t('sourceData') }} <ArrowUpRight :size="14"/></a>
    </footer>
  </main>
</template>
