# es-en-translate v67 — LengthMix100k + SocialQE

Familia experimental Spanish↔English basada en Marian/OPUS, destilación dirigida y evaluación por longitud/dominio.

## Selección final

- **EN→ES:** checkpoint lengthmix + adaptación social destilada con Hy-MT3-1.8B y filtrado COMET-QE permisivo.
- **ES→EN:** lengthmix escalado a 100k. tiny/base usan continuación directa; small usa un model soup 50% con el checkpoint lengthmix original porque el raw continuation mejoraba WMT pero perdía algo de OPUS.

Los pesos Hugging Face están en `hf/` y los exports CTranslate2 int8 en `../export67/ct2/`.

## Métricas principales

Ver `metrics.json` para el detalle completo. BLEU, CTranslate2 int8, beam 2, WMT24++ 959 con `max_len=256`.

| Modelo | WMT EN→ES | WMT ES→EN | FLORES EN→ES | FLORES ES→EN | OPUS EN→ES | OPUS ES→EN |
|---|---:|---:|---:|---:|---:|---:|
| tiny | 34.19 | 33.53 | 23.57 | 25.21 | 36.21 | 38.68 |
| small | 39.73 | 38.08 | 27.47 | 27.77 | 40.19 | 41.72 |
| base | 38.40 | 38.48 | 28.81 | 31.20 | 39.61 | 43.36 |
| Hy-MT3-1.8B | 38.72 | 39.90 | 27.91 | 28.17 | 34.06 | 36.12 |

Lectura:

- **small EN→ES** supera al teacher en WMT (39.73 vs 38.72) con una fracción del coste.
- **base** es la mejor opción general/FLORES, pero no siempre mejor en WMT social/literario que small.
- **tiny** es la variante eficiente preferida. El experimento small-decoder3 quedó peor que tiny y fue rechazado.

## Velocidad T4 medida

CTranslate2 int8, beam 2, batch 96, WMT300, Tesla T4:

| Dirección | tiny | small | base |
|---|---:|---:|---:|
| EN→ES | 106.56 | 83.54 | 61.63 frases/s |
| ES→EN | 113.84 | 86.67 | 61.58 frases/s |


CPU Xeon medida, CTranslate2 int8, beam 2, batch 32, intra_threads 4:

| Dirección | tiny | small | base |
|---|---:|---:|---:|
| EN→ES | 17.76 | 14.16 | 7.71 frases/s |
| ES→EN | 18.96 | 15.72 | 7.65 frases/s |

## Receta resumida

1. `lengthmix`: 20k pares originales + 5k pares concatenados de 3-5 frases; 300 pasos/dirección, `max_len=192`, LR 5e-6.
2. Social EN→ES: monolingual social text traducido por Hy-MT3-1.8B con beam n-best; selección/filtrado COMET-QE permisivo; mezcla con datos lengthmix; 300 pasos.
3. Base EN→ES usa 800 pasos totales de adaptación social porque la extensión validada mejoró WMT/FLORES frente a 300; tiny/small quedan en 300.
4. ES→EN v67: escalar lengthmix a 80k originales + 20k concatenados. tiny usa 1000 pasos directos; base usa dos fases de 1000; small usa 1000 pasos + model soup 50% con el punto de partida.
5. La adaptación social/general distill ES→EN y la continuación scaled-social EN→ES no dieron mejoras suficientes y fueron rechazadas.
6. Evaluar siempre WMT24++ con `max_len=256`, FLORES1012, OPUS300, dominio y bins de longitud.

## Advertencias

- Los datos sociales provienen de corpora públicos de tweets/reddit y el pipeline de investigación puede no ser adecuado para redistribución comercial sin revisar licencias/privacidad.
- tiny/small conservan vocabulario de 65,001 piezas; base conserva vocabularios OPUS direccionales de ~54.7k.
- Los resultados automáticos no sustituyen evaluación humana, especialmente en informal/social.
