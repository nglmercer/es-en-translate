import { ref } from 'vue'

type Theme = 'light' | 'dark'
export function useTheme() {
  const preference = matchMedia('(prefers-color-scheme: dark)')
  let saved: Theme | null = null
  try {
    const value = localStorage.getItem('es-en-theme')
    if (value === 'light' || value === 'dark') saved = value
  } catch { /* Storage can be unavailable. */ }
  const theme = ref<Theme>(saved ?? (preference.matches ? 'dark' : 'light'))
  function apply(value: Theme) {
    theme.value = value
    document.documentElement.dataset.theme = value
    document.querySelector('meta[name="theme-color"]')?.setAttribute('content', value === 'dark' ? '#121a1b' : '#f3f5f6')
  }
  function systemChanged(event: MediaQueryListEvent) {
    if (!saved) apply(event.matches ? 'dark' : 'light')
  }
  preference.addEventListener('change', systemChanged)
  apply(theme.value)
  function toggleTheme() {
    saved = theme.value === 'dark' ? 'light' : 'dark'
    apply(saved)
    try { localStorage.setItem('es-en-theme', saved) } catch { /* Session-only theme. */ }
  }
  return { theme, toggleTheme, disposeTheme: () => preference.removeEventListener('change', systemChanged) }
}
