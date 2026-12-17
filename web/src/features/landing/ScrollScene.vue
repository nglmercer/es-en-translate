<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { ArrowRight, LockKeyhole } from '@lucide/vue'
import { useI18n } from '../../locales/i18n'
import timeline from './timeline.json'

const { locale, t } = useI18n()
const scene = ref<HTMLElement>()
const frame = ref(timeline.length - 1)
const phases = computed(() => timeline[frame.value])
const visual = computed(() => ({
  '--source': phases.value[0], '--transfer': phases.value[1], '--result-phase': phases.value[2],
}))
let media: MediaQueryList | undefined
let observer: IntersectionObserver | undefined
let raf = 0
let visible = false

function update() {
  raf = 0
  if (!scene.value || media?.matches || !visible) return
  const { top, height } = scene.value.getBoundingClientRect()
  const viewport = window.innerHeight
  const progress = (viewport - top - Math.min(80, viewport * .12)) / (Math.min(height, viewport * .55) + viewport * .23)
  frame.value = Math.round(Math.max(0, Math.min(1, progress)) * (timeline.length - 1))
}
function schedule() {
  if (media?.matches) { frame.value = timeline.length - 1; return }
  if (!raf && visible) raf = requestAnimationFrame(update)
}

onMounted(() => {
  media = matchMedia('(prefers-reduced-motion: reduce)')
  media.addEventListener('change', schedule)
  if (!scene.value || !('IntersectionObserver' in window)) return
  observer = new IntersectionObserver(([entry]) => {
    visible = entry.isIntersecting
    schedule()
  })
  observer.observe(scene.value)
  window.addEventListener('scroll', schedule, { passive: true })
  window.addEventListener('resize', schedule)
})
onBeforeUnmount(() => {
  observer?.disconnect()
  media?.removeEventListener('change', schedule)
  window.removeEventListener('scroll', schedule)
  window.removeEventListener('resize', schedule)
  cancelAnimationFrame(raf)
})
</script>

<template>
  <section id="motion" ref="scene" class="motion-section" aria-labelledby="motion-title">
    <div class="motion-heading">
      <div><p class="eyebrow">01 / {{ t('motionKicker') }}</p><h2 id="motion-title">{{ t('motionTitle') }}</h2></div>
      <p>{{ t('motionDetail') }}</p>
    </div>
    <div class="motion-stage" :style="visual">
      <div class="motion-lane source-lane">
        <div class="lane-meta"><span>01</span><span>{{ t('motionSource') }}</span></div>
        <blockquote :lang="locale === 'en' ? 'en' : 'es'">{{ t('motionInput') }}</blockquote>
      </div>
      <div class="motion-transfer" aria-hidden="true"><span></span><LockKeyhole :size="17"/><ArrowRight :size="17"/></div>
      <div class="motion-lane target-lane">
        <div class="lane-meta"><span>02</span><span>{{ t('motionTarget') }}</span></div>
        <blockquote :lang="locale === 'en' ? 'es' : 'en'">{{ t('motionOutput') }}</blockquote>
      </div>
    </div>
    <p class="motion-caption">{{ t('motionCaption') }}</p>
  </section>
</template>
