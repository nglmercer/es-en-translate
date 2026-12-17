import { onBeforeUnmount, onMounted, watch, type Ref } from 'vue'

/** Use the real DOM layout on browsers without native field-sizing. */
export function useFitTextarea(element: Ref<HTMLTextAreaElement | undefined>, content: Ref<string>) {
  let observer: ResizeObserver | undefined
  let width = -1
  let frame = 0
  let mounted = false
  const nativeSizing = CSS.supports('field-sizing', 'content')

  function measure() {
    frame = 0
    const field = element.value
    if (!mounted || !field) return
    // Reset before measuring so deletion also shrinks the field.
    const scrollTop = field.scrollTop
    field.style.height = '0px'
    const measured = field.scrollHeight
    field.style.height = measured + 'px'
    field.scrollTop = scrollTop
  }
  function schedule() {
    if (!nativeSizing && mounted && !frame) frame = requestAnimationFrame(measure)
  }

  watch(content, schedule, { flush: 'post' })
  onMounted(() => {
    if (nativeSizing || !element.value) return
    mounted = true
    observer = new ResizeObserver(([entry]) => {
      if (entry.contentRect.width === width) return
      width = entry.contentRect.width
      schedule()
    })
    if (element.value.parentElement) observer.observe(element.value.parentElement)
    document.fonts?.ready.then(schedule)
    schedule()
  })
  onBeforeUnmount(() => {
    mounted = false
    observer?.disconnect()
    cancelAnimationFrame(frame)
  })
}
