import { createApp } from 'vue'
import '@fontsource-variable/manrope'
import './style.css'
import App from './App.vue'

if ('serviceWorker' in navigator && !crossOriginIsolated) {
  const workerUrl = new URL('coi-sw.js', window.location.href)
  navigator.serviceWorker.register(workerUrl).then(() => {
    if (!navigator.serviceWorker.controller && !sessionStorage.getItem('coi-reload')) {
      sessionStorage.setItem('coi-reload', '1')
      window.location.reload()
    }
  }).catch(() => {})
}

createApp(App).mount('#app')
