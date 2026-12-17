export function focusTranslator(event: MouseEvent) {
  // Preserve native browser behavior for modifier-click and fragment scrolling.
  if (event.button !== 0 || event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return
  requestAnimationFrame(() => document.getElementById('source-text')?.focus({ preventScroll: true }))
}
