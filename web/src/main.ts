import { createApp } from 'vue'
import '@fontsource-variable/manrope'
import './styles/base.css'
import './styles/theme.css'
import './styles/landing.css'
import './styles/book.css'
import App from './App.vue'

if ('serviceWorker' in navigator) {
  const workerUrl = new URL('coi-sw.js', window.location.href)
  navigator.serviceWorker.register(workerUrl).then(() => {
    if (!crossOriginIsolated && !navigator.serviceWorker.controller && !sessionStorage.getItem('coi-reload')) {
      sessionStorage.setItem('coi-reload', '1')
      window.location.reload()
    }
  }).catch(() => {})
}

createApp(App).mount('#app')
