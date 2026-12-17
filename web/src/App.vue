<script setup lang="ts">
import { ArrowUpRight, Languages, CodeXml } from '@lucide/vue'
import { useI18n, type Locale } from './locales/i18n'
import TranslatorPanel from './features/translator/TranslatorPanel.vue'
import BenchmarkPanel from './features/benchmarks/BenchmarkPanel.vue'

const { locale, t, setLocale } = useI18n()
const github = 'https://github.com/nglmercer/es-en-translate'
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
    <TranslatorPanel />
    <BenchmarkPanel />
    <footer>
      <span>{{ t('footerChoose') }}</span>
      <a :href="github + '/blob/main/artifacts/es-en-translate/benchmarks.json'">{{ t('sourceData') }} <ArrowUpRight :size="14"/></a>
    </footer>
  </main>
</template>
