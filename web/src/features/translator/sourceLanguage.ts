// A deliberately conservative hint, not a language classifier. Require several
// distinct signals and abstain on short, ambiguous or mixed text.
const markers = {
  es: new Set('las los una unas unos para pero porque cuando donde como ahora esto esta estas estos hay podemos quiero tienes como veo nuevas capturas comparo resto corregir solo cambiar colores que del con por'.split(' ')),
  en: new Set('the these those this that with from what when where have would could should into about because and but you your want their there can how not are can see new compare change only'.split(' ')),
}

export function sourceLanguageHint(text: string): 'es' | 'en' | undefined {
  const words = text.toLowerCase().match(/\p{L}+/gu) ?? []
  if (words.length < 5) return
  const unique = [...new Set(words)]
  const es = unique.filter(word => markers.es.has(word)).length
  const en = unique.filter(word => markers.en.has(word)).length
  if (es >= 4 && en <= 1) return 'es'
  if (en >= 4 && es <= 1) return 'en'
}
