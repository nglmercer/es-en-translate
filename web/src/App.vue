<script setup lang="ts">
import { computed, ref } from 'vue'
import { ArrowUpRight, ArrowLeftRight, Languages, Info, CodeXml } from '@lucide/vue'
import data from '../../artifacts/es-en-translate/benchmarks.json'

const github = 'https://github.com/nglmercer/es-en-translate'
const direction = ref<'en-es' | 'es-en'>('en-es')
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

const rows = computed(() => {
  const d = direction.value
  const m = metric.value
  const items = models.map(key => {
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
  if (m === 'cpu' || m === 'gpu') return items.sort((a,b) => b.score - a.score)
  return [...items, {
    key: 'reference', name: data.reference.name, detail: 'Reference', url: '',
    score: data.reference[dataset.value][d][m],
  }].sort((a,b) => b.score - a.score)
})
const limit = computed(() => {
  const step = metric.value === 'gpu' ? 50 : 10
  return Math.ceil(rows.value[0].score / step) * step
})
const notes = computed(() => {
  if (speed.value) return (metric.value === 'cpu' ? data.hardware.cpu + ' · batch 64' : data.hardware.gpu + ' · batch 256')
    + '. OPUS batch throughput. Hy-MT3 used a different runtime and is excluded.'
  return {
    flores1012: '1,012 devtest sentences. Training included FLORES dev, a separate split with a similar style.',
    wmt24pp959: '959 sentences in Mexican Spanish and English. This test set was held out from training.',
    opus300: '300 test sentences. Similarity to the training data may favor the smaller models.',
  }[dataset.value]
})
</script>

<template>
  <header>
    <nav>
      <span class="brand"><Languages :size="23"/> ES–EN Translate</span>
      <a :href="github"><CodeXml :size="18"/> GitHub <ArrowUpRight :size="15"/></a>
    </nav>
  </header>
  <main>
    <div class="intro">
      <div>
        <small>TRANSLATION BENCHMARKS / {{ data.version.toUpperCase() }}</small>
        <h1>Model comparison</h1>
      </div>
      <button class="direction" aria-label="Reverse translation direction"
        @click="direction = direction === 'en-es' ? 'es-en' : 'en-es'">
        {{ direction === 'en-es' ? 'English' : 'Spanish' }}
        <ArrowLeftRight :size="17"/>
        {{ direction === 'en-es' ? 'Spanish' : 'English' }}
      </button>
    </div>
    <section aria-label="Translation benchmarks">
      <div class="controls">
        <div class="switch">
          <button v-for="(label, key) in metrics" :key="key" :aria-pressed="metric === key"
            @click="metric = key">{{ label }}</button>
        </div>
        <select v-if="!speed" v-model="dataset" aria-label="Dataset">
          <option v-for="(label, key) in datasets" :key="key" :value="key">{{ label }}</option>
        </select>
        <b v-else>OPUS</b>
      </div>
      <p class="unit">{{ speed ? 'Sentences per second' : metrics[metric] + ' score' }} · Higher is better ↑</p>
      <div class="chart" aria-live="polite">
        <div v-for="row in rows" :key="row.key" class="row" :class="row.key">
          <div class="label">
            <a v-if="row.url" :href="row.url" :title="'Open ' + row.name + ' on Hugging Face'">
              {{ row.name }} <ArrowUpRight :size="15"/>
            </a>
            <strong v-else>{{ row.name }}</strong>
            <span>{{ row.detail }}</span>
          </div>
          <div class="track">
            <div class="bar" :style="{width: row.score / limit * 100 + '%'}">
              {{ row.score.toFixed(speed ? 1 : 2) }}
            </div>
          </div>
        </div>
        <div class="axis" aria-hidden="true">
          <span v-for="i in 6" :key="i">{{ limit * (i-1) / 5 }}</span>
        </div>
      </div>
      <aside><Info :size="16"/>{{ notes }}</aside>
    </section>
    <footer>
      <span>Choose a model name to open its weights on Hugging Face.</span>
      <a :href="github + '/blob/main/artifacts/es-en-translate/benchmarks.json'">Source data <ArrowUpRight :size="14"/></a>
    </footer>
    <p>Sizes show parameters and INT8 storage per direction. Models tested with CTranslate2 INT8, beam size 2.</p>
  </main>
</template>
