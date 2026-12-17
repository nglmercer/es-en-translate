<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { ArrowUpRight, ArrowLeftRight, ChevronDown, Check, Info } from '@lucide/vue'
import data from '../../../../artifacts/es-en-translate/benchmarks.json'
import { useI18n } from '../../locales/i18n'

const { t } = useI18n()
const benchmarkDirection = ref<'en-es' | 'es-en'>('en-es')
function reverseBenchmarkDirection() {
  benchmarkDirection.value = benchmarkDirection.value === 'en-es' ? 'es-en' : 'en-es'
}
const languageName = (code: 'en' | 'es') => t(code === 'en' ? 'english' : 'spanish')
const datasets = {
  flores1012: { title: 'FLORES-200', count: 1012, context: 'datasetFlores' },
  wmt24pp959: { title: 'WMT24++', count: 959, context: 'datasetWmt' },
  opus300: { title: 'OPUS', count: 300, context: 'datasetOpus' },
} as const
const dataset = ref<keyof typeof datasets>('flores1012')
const datasetMenu = ref<HTMLDetailsElement>()
function closeDatasetMenu(restoreFocus = false) {
  const menu = datasetMenu.value
  if (!menu?.open) return
  menu.open = false
  if (restoreFocus) menu.querySelector('summary')?.focus()
}
function chooseDataset(event: MouseEvent, key: keyof typeof datasets) {
  if (event.target instanceof HTMLInputElement) return
  event.preventDefault()
  dataset.value = key
  closeDatasetMenu(true)
}
function dismissDataset(event: PointerEvent) {
  if (event.target instanceof Node && datasetMenu.value?.contains(event.target)) return
  closeDatasetMenu()
}
onMounted(() => document.addEventListener('pointerdown', dismissDataset))
onBeforeUnmount(() => document.removeEventListener('pointerdown', dismissDataset))
const metrics = { bleu: 'BLEU', 'chrf++': 'chrF++', cpu: 'CPU', gpu: 'GPU' }
const metric = ref<keyof typeof metrics>('bleu')
const speed = computed(() => metric.value === 'cpu' || metric.value === 'gpu')
const models = ['base', 'small', 'tiny'] as const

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
  {
    const v67 = data.models.smallv67
    const score = m === 'cpu' ? v67.cpu_batch64_opus300_sentences_per_second[d]
      : m === 'gpu' ? v67.cuda_batch256_opus300_sentences_per_second[d]
      : v67[dataset.value][d][m]
    items.push({
      key: 'smallv67', name: 'Small v67',
      score,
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
    <section id="benchmarks" class="benchmarks" :aria-label="t('benchmarksAria')">
      <div class="section-head">
        <div><p class="eyebrow">03 / {{ t('benchmarksKicker') }}</p><h2>{{ t('title') }}</h2></div>
        <button class="bench-direction" type="button" :aria-label="t('benchmarkDirection')" @click="reverseBenchmarkDirection">
          {{ languageName(benchmarkDirection === 'en-es' ? 'en' : 'es') }} <ArrowLeftRight :size="16"/> {{ languageName(benchmarkDirection === 'en-es' ? 'es' : 'en') }}
        </button>
      </div>
      <div class="controls">
        <div class="switch" role="group" :aria-label="t('metricAria')">
          <button v-for="(label, key) in metrics" :key="key" :aria-pressed="metric === key"
            @click="metric = key">{{ label }}</button>
        </div>
        <details v-if="!speed" ref="datasetMenu" class="dataset-menu"
          @keydown.esc.stop.prevent="closeDatasetMenu(true)">
          <summary :aria-label="t('datasetAria') + ': ' + datasets[dataset].title">
            <span><small>{{ t('datasetAria') }}</small><strong>{{ datasets[dataset].title }}</strong></span>
            <span class="dataset-count">{{ datasets[dataset].count }}</span><ChevronDown :size="16" aria-hidden="true"/>
          </summary>
          <fieldset class="dataset-options">
            <legend class="visually-hidden">{{ t('datasetAria') }}</legend>
            <label v-for="(entry, key, index) in datasets" :key="key"
              @click="chooseDataset($event, key)">
              <input v-model="dataset" class="visually-hidden" type="radio" name="benchmark-dataset" :value="key"
                @keydown.enter.prevent="closeDatasetMenu(true)">
              <span class="dataset-index">0{{ index + 1 }}</span>
              <span class="dataset-option-copy"><strong>{{ entry.title }}</strong><small>{{ t(entry.context) }}</small></span>
              <span class="dataset-count">{{ entry.count }}</span><Check :size="16" aria-hidden="true"/>
            </label>
          </fieldset>
        </details>
        <span v-else class="dataset-fixed"><small>{{ t('datasetAria') }}</small><strong>OPUS</strong><span class="dataset-count">300</span></span>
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
      <aside><Info :size="16"/><div>{{ notes }} <p v-if="!speed && dataset === 'wmt24pp959'">{{ t('noteWmtV67') }}</p> <p>{{ t('sizesNote') }}</p></div></aside>
    </section>
</template>
