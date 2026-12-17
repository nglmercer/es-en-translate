import { ref, type Ref } from 'vue'

export type Locale = 'en' | 'es'
export const supportedLocales: Locale[] = ['en', 'es']

const messages = {
  en: {
    landingKicker: 'OPEN TRANSLATION MODELS',
    landingLead: 'Two languages.',
    landingAccent: 'One browser.',
    landingDetail: 'Translate English and Spanish on your device. No account, and your text never leaves this page.',
    openPlayground: 'Try the playground',
    seeTranslation: 'See how it works',
    artCaption: 'LOCAL BY DESIGN',
    motionKicker: 'IN MOTION',
    motionTitle: 'See a sentence change',
    motionDetail: 'The model downloads once per language direction. Translation runs in your browser.',
    motionSource: 'English input',
    motionTarget: 'Spanish output',
    motionInput: 'Good ideas travel.',
    motionOutput: 'Las buenas ideas viajan.',
    motionCaption: 'Illustrated example. Scroll to reveal the translation, or try your own below.',
    playgroundTitle: 'Playground',
    darkMode: 'Use dark mode',
    lightMode: 'Use light mode',
    heroTitle: 'Translate between English and Spanish.',
    heroDetail: 'Your text stays in your browser. No account needed.',
    privacyLabel: 'LOCAL TRANSLATION',
    benchmarksNav: 'Benchmarks',
    viewBenchmarks: 'Explore benchmarks',
    skipLink: 'Skip to translator',
    navAria: 'Main navigation',
    example: 'Try an example',
    clear: 'Clear',
    copy: 'Copy',
    copied: 'Copied',
    copyError: 'Could not copy. You can select the text instead.',
    cancel: 'Cancel',
    friendlyError: 'Translation failed. Check your connection and try again.',
    modelDownload: 'Model: {version}. The first translation downloads model files.',
    benchmarkDirection: 'Reverse benchmark direction',
    metricAria: 'Benchmark metric',
    pageTitle: 'ES ↔ EN Translate · Model benchmarks',
    benchmarksKicker: 'TRANSLATION BENCHMARKS',
    title: 'Model comparison',
    english: 'English',
    spanish: 'Spanish',
    reverseDirection: 'Reverse translation direction',
    demoAria: 'Local translation demo',
    demoKicker: 'IN-BROWSER TRANSLATION',
    demoTitle: 'Local demo',
    beamAria: 'Beam size',
    fast: 'Fast',
    quality: 'Quality',
    inputAria: 'Text to translate',
    inputPlaceholder: 'Write text to translate',
    translating: 'Translating…',
    translate: 'Translate locally',
    statusNotLoaded: 'Model not loaded yet',
    statusLoading: 'Loading model…',
    statusReady: 'Ready',
    statusError: 'Error: {error}',
    statusModel: 'model',
    outputPlaceholder: 'Translation will appear here.',
    benchmarksAria: 'Translation benchmarks',
    datasetAria: 'Dataset',
    sentencesPerSecond: 'Sentences per second',
    score: 'score',
    higherBetter: 'Higher is better ↑',
    openOnHf: 'Open {name} on Hugging Face',
    reference: 'Reference',
    noteSpeed: '. OPUS batch throughput. Hy-MT3 used a different runtime and is excluded.',
    noteFlores: '1,012 devtest sentences. Training included FLORES dev, a separate split with a similar style.',
    noteWmt: '959 sentences in Mexican Spanish and English. This test set was held out from training.',
    noteOpus: '300 test sentences. Similarity to the training data may favor the smaller models.',
    footerChoose: 'Choose a model name to open its weights on Hugging Face.',
    sourceData: 'Source data',
    sizesNote: 'Sizes show parameters and INT8 storage per direction. Models tested with CTranslate2 INT8, beam size 2.',
    languageAria: 'Language',
  },
  es: {
    landingKicker: 'MODELOS DE TRADUCCIÓN ABIERTOS',
    landingLead: 'Dos idiomas.',
    landingAccent: 'Un navegador.',
    landingDetail: 'Traduce entre inglés y español en tu dispositivo. Sin cuenta y sin enviar tu texto fuera de esta página.',
    openPlayground: 'Probar el traductor',
    seeTranslation: 'Ver cómo funciona',
    artCaption: 'TRADUCCIÓN LOCAL',
    motionKicker: 'EN MOVIMIENTO',
    motionTitle: 'Mira cómo cambia una frase',
    motionDetail: 'El modelo se descarga por cada dirección de idioma. La traducción se ejecuta en tu navegador.',
    motionSource: 'Texto en español',
    motionTarget: 'Resultado en inglés',
    motionInput: 'Las buenas ideas viajan.',
    motionOutput: 'Good ideas travel.',
    motionCaption: 'Ejemplo ilustrativo. Desplázate para revelar la traducción o prueba la tuya abajo.',
    playgroundTitle: 'Traductor',
    darkMode: 'Activar modo oscuro',
    lightMode: 'Activar modo claro',
    heroTitle: 'Traduce entre español e inglés.',
    heroDetail: 'Tu texto se queda en el navegador. No necesitas una cuenta.',
    privacyLabel: 'TRADUCCIÓN LOCAL',
    benchmarksNav: 'Benchmarks',
    viewBenchmarks: 'Explorar benchmarks',
    skipLink: 'Ir al traductor',
    navAria: 'Navegación principal',
    example: 'Probar ejemplo',
    clear: 'Borrar',
    copy: 'Copiar',
    copied: 'Copiado',
    copyError: 'No se pudo copiar. Puedes seleccionar el texto.',
    cancel: 'Cancelar',
    friendlyError: 'No se pudo traducir. Revisa la conexión y vuelve a intentarlo.',
    modelDownload: 'Modelo: {version}. La primera traducción descarga los archivos del modelo.',
    benchmarkDirection: 'Invertir dirección de los benchmarks',
    metricAria: 'Métrica de comparación',
    pageTitle: 'ES ↔ EN Translate · Benchmarks de modelos',
    benchmarksKicker: 'BENCHMARKS DE TRADUCCIÓN',
    title: 'Comparación de modelos',
    english: 'Inglés',
    spanish: 'Español',
    reverseDirection: 'Invertir dirección de traducción',
    demoAria: 'Demo de traducción local',
    demoKicker: 'TRADUCCIÓN EN EL NAVEGADOR',
    demoTitle: 'Demo local',
    beamAria: 'Tamaño del beam',
    fast: 'Rápido',
    quality: 'Calidad',
    inputAria: 'Texto a traducir',
    inputPlaceholder: 'Escribe el texto a traducir',
    translating: 'Traduciendo…',
    translate: 'Traducir localmente',
    statusNotLoaded: 'Modelo aún no cargado',
    statusLoading: 'Cargando modelo…',
    statusReady: 'Listo',
    statusError: 'Error: {error}',
    statusModel: 'modelo',
    outputPlaceholder: 'La traducción aparecerá aquí.',
    benchmarksAria: 'Benchmarks de traducción',
    datasetAria: 'Conjunto de datos',
    sentencesPerSecond: 'Frases por segundo',
    score: 'puntuación',
    higherBetter: 'Más es mejor ↑',
    openOnHf: 'Abrir {name} en Hugging Face',
    reference: 'Referencia',
    noteSpeed: '. Rendimiento por lotes en OPUS. Hy-MT3 usa otro runtime y queda excluido.',
    noteFlores: '1012 frases de devtest. El entrenamiento incluyó FLORES dev, un conjunto separado de estilo similar.',
    noteWmt: '959 frases en español de México e inglés. Este conjunto no se usó en el entrenamiento.',
    noteOpus: '300 frases de prueba. La similitud con los datos de entrenamiento puede favorecer a los modelos pequeños.',
    footerChoose: 'Elige un modelo para abrir sus pesos en Hugging Face.',
    sourceData: 'Datos fuente',
    sizesNote: 'Los tamaños muestran parámetros y almacenamiento INT8 por dirección. Modelos probados con CTranslate2 INT8, beam size 2.',
    languageAria: 'Idioma',
  },
} as const satisfies Record<Locale, Record<string, string>>

export type MessageKey = keyof typeof messages.en
type Params = Record<string, string | number>

const storageKey = 'es-en-locale'

function detectLocale(): Locale {
  if (typeof window === 'undefined') return 'en'
  const query = new URLSearchParams(window.location.search).get('lang')
  if (query === 'en' || query === 'es') return query
  try {
    const saved = window.localStorage.getItem(storageKey)
    if (saved === 'en' || saved === 'es') return saved
  } catch { /* storage unavailable */ }
  return navigator.language?.toLowerCase().startsWith('es') ? 'es' : 'en'
}

const locale: Ref<Locale> = ref(detectLocale())

function applyLocale(loc: Locale) {
  if (typeof document !== 'undefined') {
    document.documentElement.lang = loc
    document.title = messages[loc].pageTitle
  }
}
applyLocale(locale.value)

function setLocale(loc: Locale) {
  if (!supportedLocales.includes(loc)) return
  locale.value = loc
  try { window.localStorage.setItem(storageKey, loc) } catch { /* storage unavailable */ }
  applyLocale(loc)
  const url = new URL(window.location.href)
  url.searchParams.set('lang', loc)
  try { window.history.replaceState(window.history.state, '', url) } catch { /* Navigation unavailable. */ }
}

function t(key: MessageKey, params?: Params): string {
  let text: string = messages[locale.value][key]
  if (params) {
    for (const [name, value] of Object.entries(params)) {
      text = text.replaceAll(`{${name}}`, String(value))
    }
  }
  return text
}

export function useI18n() {
  return { locale, t, setLocale }
}
