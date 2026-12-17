import { ref, type Ref } from 'vue'

export type Locale = 'en' | 'es'
export const supportedLocales: Locale[] = ['en', 'es']

const messages = {
  en: {
    landingKicker: 'THE BILINGUAL EDITION',
    navTranslate: 'Translate',
    openNote: 'Unfold',
    closeNote: 'Fold',
    datasetFlores: 'Multilingual devtest',
    datasetWmt: 'Mexican Spanish & English',
    datasetOpus: 'Held-out OPUS sample',
    swapTo: 'Switch to {from} → {to}',
    translateAnyway: 'Translate anyway',
    directionHint: 'This looks like {language}. Check the translation direction.',
    modelFileProgress: 'Current model file download',
    interfaceLanguage: 'Interface language',
    sourceText: 'Original text',
    resultText: 'Translation',
    sampleResult: 'Example, not live output',
    samplePrompt: 'Write or paste your text',
    translationOptions: 'Translation mode',
    fastHint: 'Keeps one candidate; quicker.',
    qualityHint: 'Keeps two candidates.',
    landingDetail: 'Translate between English and Spanish. Your text stays on this device.',
    motionKicker: 'THE MARGIN NOTE',
    motionTitle: 'Same thought. New words.',
    motionSource: 'English input',
    motionTarget: 'Spanish output',
    motionInput: 'What if it works?',
    motionOutput: '¿Y si funciona?',
    motionCaption: 'Illustrated example, not live model output.',
    darkMode: 'Use dark mode',
    lightMode: 'Use light mode',
    heroTitle: 'Translate between English and Spanish.',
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
    modelDownload: '{version} · Downloads on first use',
    benchmarkDirection: 'Reverse benchmark direction',
    metricAria: 'Benchmark metric',
    pageTitle: 'Margen · English ↔ Spanish',
    benchmarksKicker: 'THE MODEL INDEX',
    title: 'Model comparison',
    english: 'English',
    spanish: 'Spanish',
    reverseDirection: 'Reverse translation direction',
    beamAria: 'Translation mode',
    fast: 'Fast',
    quality: 'Quality',
    inputAria: 'Text to translate',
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
    noteWmtV67: 'Small v67 chrF++ comes from a separate evaluation. Its WMT24++ BLEU did not exactly reproduce the original; the chart retains the published BLEU.',
    noteWmt: '959 sentences in Mexican Spanish and English. This test set was held out from training.',
    noteOpus: '300 test sentences. Similarity to the training data may favor the smaller models.',
    footerChoose: 'Choose a model name to open its weights on Hugging Face.',
    sourceData: 'Source data',
    sizesNote: 'Sizes show parameters and INT8 storage per direction. Models tested with CTranslate2 INT8, beam size 2.',
  },
  es: {
    landingKicker: 'LA EDICIÓN BILINGÜE',
    navTranslate: 'Traducir',
    openNote: 'Desplegar',
    closeNote: 'Plegar',
    datasetFlores: 'Prueba multilingüe',
    datasetWmt: 'Español de México e inglés',
    datasetOpus: 'Muestra de prueba OPUS',
    swapTo: 'Cambiar a {from} → {to}',
    translateAnyway: 'Traducir de todos modos',
    directionHint: 'El texto parece estar en {language}. Revisa la dirección.',
    modelFileProgress: 'Descarga del archivo actual del modelo',
    interfaceLanguage: 'Idioma de la interfaz',
    sourceText: 'Texto original',
    resultText: 'Traducción',
    sampleResult: 'Ejemplo, no es un resultado en vivo',
    samplePrompt: 'Escribe o pega tu texto',
    translationOptions: 'Modo de traducción',
    fastHint: 'Conserva una opción; más rápido.',
    qualityHint: 'Conserva dos opciones.',
    landingDetail: 'Traduce entre español e inglés. Tu texto se queda en este dispositivo.',
    motionKicker: 'NOTA AL MARGEN',
    motionTitle: 'Misma idea. Otras palabras.',
    motionSource: 'Texto en español',
    motionTarget: 'Resultado en inglés',
    motionInput: '¿Y si funciona?',
    motionOutput: 'What if it works?',
    motionCaption: 'Ejemplo ilustrativo, no generado por el modelo en tiempo real.',
    darkMode: 'Activar modo oscuro',
    lightMode: 'Activar modo claro',
    heroTitle: 'Traduce entre español e inglés.',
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
    modelDownload: '{version} · Se descarga al primer uso',
    benchmarkDirection: 'Invertir dirección de los benchmarks',
    metricAria: 'Métrica de comparación',
    pageTitle: 'Margen · Español ↔ Inglés',
    benchmarksKicker: 'ÍNDICE DE MODELOS',
    title: 'Comparación de modelos',
    english: 'Inglés',
    spanish: 'Español',
    reverseDirection: 'Invertir dirección de traducción',
    beamAria: 'Modo de traducción',
    fast: 'Rápido',
    quality: 'Calidad',
    inputAria: 'Texto a traducir',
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
    noteWmtV67: 'El chrF++ de Small v67 viene de una evaluación aparte. Su BLEU de WMT24++ no reprodujo exactamente el original; el gráfico conserva el BLEU publicado.',
    noteWmt: '959 frases en español de México e inglés. Este conjunto no se usó en el entrenamiento.',
    noteOpus: '300 frases de prueba. La similitud con los datos de entrenamiento puede favorecer a los modelos pequeños.',
    footerChoose: 'Elige un modelo para abrir sus pesos en Hugging Face.',
    sourceData: 'Datos fuente',
    sizesNote: 'Los tamaños muestran parámetros y almacenamiento INT8 por dirección. Modelos probados con CTranslate2 INT8, beam size 2.',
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
