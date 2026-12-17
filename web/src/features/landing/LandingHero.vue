<script setup lang="ts">
import { ArrowDown, ArrowUpRight, ScanLine } from '@lucide/vue'
import { useI18n } from '../../locales/i18n'
import { focusTranslator } from '../translator/focusTranslator'

const { t } = useI18n()
</script>

<template>
  <section id="home" class="landing-hero" aria-labelledby="landing-title">
    <div class="edition-line">
      <p class="eyebrow"><span class="edition-dot" aria-hidden="true"></span>{{ t('landingKicker') }}</p>
      <span class="edition-id" aria-hidden="true">ES <span>↔</span> EN / 001</span>
    </div>

    <div class="hero-spread">
      <h1 id="landing-title" class="visually-hidden">{{ t('heroTitle') }}</h1>
      <div class="hero-leaf hero-source" lang="es">
        <p class="folio">01 <span>Español</span></p>
        <p class="hero-quote">¿Y si<br>funciona?</p>
      </div>
      <div class="hero-leaf hero-target" lang="en">
        <p class="folio">02 <span>English</span></p>
        <p class="hero-quote">What if<br>it works?</p>
      </div>
      <span class="spine-mark" aria-hidden="true">↔</span>
    </div>

    <div class="landing-deck">
      <p class="lede">{{ t('landingDetail') }}</p>
      <div class="landing-actions">
        <a class="cta" href="#translator" @click="focusTranslator">{{ t('openPlayground') }} <ArrowUpRight :size="17"/></a>
        <a class="text-cta" href="#motion">{{ t('seeTranslation') }} <ArrowDown :size="16"/></a>
      </div>
    </div>
    <div class="landing-colophon"><ScanLine :size="15" aria-hidden="true"/> {{ t('artCaption') }}</div>
  </section>
</template>
