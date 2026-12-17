import { francAll } from 'franc-min'

/** Scores are relative distances, not calibrated confidence probabilities. */
function likelyLanguage(text: string, gap: number): string | undefined {
  const [first, second] = francAll(text, { minLength: 12 })
  if (!first || first[0] === 'und') return
  if (second && first[1] - second[1] < gap) return
  return first[0]
}

export function sourceLanguageHint(text: string): 'es' | 'en' | undefined {
  const normalized = text.normalize('NFC')
    .replace(/(?:https?:\/\/|www\.)\S+/giu, ' ')
    .replace(/\S+@\S+\.\S+/gu, ' ')
    .slice(0, 480)
  if ((normalized.match(/\p{L}/gu) ?? []).length < 12) return
  const language = likelyLanguage(normalized, 0.06)
  if (language !== 'spa' && language !== 'eng') return
  // Abstain when a sentence makes a different supported language plausible.
  for (const part of normalized.split(/[.!?…\n]+/u)) {
    const local = likelyLanguage(part.trim(), 0.025)
    if ((local === 'spa' || local === 'eng') && local !== language) return
  }
  return language === 'spa' ? 'es' : 'en'
}
