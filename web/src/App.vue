<script setup lang="ts">
import { onBeforeUnmount } from 'vue'
import { ArrowUpRight, CodeXml, Moon, Sun } from '@lucide/vue'
import { useI18n, supportedLocales } from './locales/i18n'
import TranslatorPanel from './features/translator/TranslatorPanel.vue'
import BenchmarkPanel from './features/benchmarks/BenchmarkPanel.vue'
import ScrollScene from './features/landing/ScrollScene.vue'
import { useTheme } from './styles/useTheme'
import { focusTranslator } from './features/translator/focusTranslator'

const { theme, toggleTheme, disposeTheme } = useTheme()
onBeforeUnmount(disposeTheme)
const { locale, t, setLocale } = useI18n()
const github = 'https://github.com/nglmercer/es-en-translate'
</script>

<template>
  <a class="skip-link" href="#translator" @click="focusTranslator">{{ t('skipLink') }}</a>
  <header class="topbar">
    <nav class="wrap" :aria-label="t('navAria')">
      <a class="brand" href="#translator">
        <span class="brand-mark" aria-hidden="true">[<i></i>]</span>
        <span>Margen</span>
      </a>
      <div class="nav-actions">
        <a class="nav-lab" href="#translator" @click="focusTranslator">{{ t('navTranslate') }}</a>
        <a class="nav-bench" href="#benchmarks">{{ t('benchmarksNav') }}</a>
        <fieldset class="locale-picker">
          <legend class="visually-hidden">{{ t('interfaceLanguage') }}</legend>
          <label v-for="code in supportedLocales" :key="code">
            <input class="visually-hidden" type="radio" name="interface-language" :value="code"
              :checked="locale === code" @change="setLocale(code)">
            <span :lang="code">
              <span class="visually-hidden">{{ code === 'en' ? 'English' : 'Español' }}</span>
              <span aria-hidden="true">{{ code.toUpperCase() }}</span>
            </span>
          </label>
        </fieldset>
        <button class="theme-toggle" type="button" :aria-label="t(theme === 'dark' ? 'lightMode' : 'darkMode')" :title="t(theme === 'dark' ? 'lightMode' : 'darkMode')" @click="toggleTheme">
          <Sun v-if="theme === 'dark'" :size="17"/><Moon v-else :size="17"/>
        </button>
        <a class="github-link" :href="github" aria-label="GitHub"><CodeXml :size="18"/><span>GitHub</span></a>
      </div>
    </nav>
  </header>
  <main class="wrap">
    <TranslatorPanel />
    <ScrollScene />
    <div class="appendix">
      <BenchmarkPanel />
      <footer>
        <span>{{ t('footerChoose') }}</span>
        <a :href="github + '/blob/main/artifacts/es-en-translate/benchmarks.json'">{{ t('sourceData') }} <ArrowUpRight :size="14"/></a>
      </footer>
    </div>
  </main>
</template>
