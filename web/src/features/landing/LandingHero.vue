<script setup lang="ts">
import { ArrowDown, ArrowUpRight, LockKeyhole } from '@lucide/vue'
import { useI18n } from '../../locales/i18n'

const { t } = useI18n()
</script>

<template>
  <section id="home" class="landing-hero" aria-labelledby="landing-title">
    <div class="landing-copy">
      <p class="eyebrow"><span class="dot"></span>{{ t('landingKicker') }}</p>
      <h1 id="landing-title">{{ t('landingLead') }} <em>{{ t('landingAccent') }}</em></h1>
      <p class="lede">{{ t('landingDetail') }}</p>
      <div class="landing-actions">
        <a class="cta" href="#translator">{{ t('openPlayground') }} <ArrowUpRight :size="17"/></a>
        <a class="text-cta" href="#motion">{{ t('seeTranslation') }} <ArrowDown :size="16"/></a>
      </div>
    </div>
    <div class="hero-art" aria-hidden="true">
      <div class="art-top"><span>ES–EN / 01</span><LockKeyhole :size="16"/></div>
      <span class="art-rule"></span>
      <p lang="es">Hola<span>.</span></p>
      <p lang="en">Hello<span>.</span></p>
      <div class="art-bottom"><span>ES <span class="art-arrow">↔</span> EN</span><span>{{ t('artCaption') }}</span></div>
    </div>
  </section>
</template>
