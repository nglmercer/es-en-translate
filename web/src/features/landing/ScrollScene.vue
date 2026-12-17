<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { ArrowRight, ChevronDown } from '@lucide/vue'
import { useI18n } from '../../locales/i18n'
import timeline from './timeline.json'

const { locale, t } = useI18n()
const scene = ref<HTMLElement>()
const expanded = ref(false)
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
  if (!expanded.value || !scene.value || media?.matches || !visible) return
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
  <section id="motion" class="motion-section" :class="{ 'is-expanded': expanded }">
    <button type="button" class="fold-note" :aria-expanded="expanded" aria-controls="motion-sheet" @click="expanded = !expanded; schedule()">
      <span><span class="eyebrow">{{ t('motionKicker') }}</span><span class="fold-title">{{ t('motionTitle') }}</span></span>
      <span class="fold-control"><span>{{ t(expanded ? 'closeNote' : 'openNote') }}</span><ChevronDown :size="18" aria-hidden="true"/></span>
    </button>
    <div id="motion-sheet" class="motion-sheet" :inert="!expanded" :aria-hidden="!expanded">
      <div class="motion-mask">
    <div ref="scene" class="motion-content">
      <div class="motion-stage" :style="visual">
        <div class="motion-lane source-lane">
          <div class="lane-meta"><span>01</span><span>{{ t('motionSource') }}</span></div>
          <blockquote :lang="locale === 'en' ? 'en' : 'es'">{{ t('motionInput') }}</blockquote>
        </div>
        <div class="motion-transfer" aria-hidden="true"><span></span><ArrowRight :size="17"/></div>
        <div class="motion-lane target-lane">
          <div class="lane-meta"><span>02</span><span>{{ t('motionTarget') }}</span></div>
          <blockquote :lang="locale === 'en' ? 'es' : 'en'">{{ t('motionOutput') }}</blockquote>
        </div>
      </div>
      <p class="motion-caption">{{ t('motionCaption') }}</p>
    </div>
      </div>
    </div>
  </section>
</template>
