# Métodos recomendados para entrenar la siguiente iteración

## Conclusión operativa

El mayor cuello de botella actual no es repetir más pasos del mismo fine-tuning. Es la combinación de tres factores:

1. **sesgo de longitud**: el corpus de entrenamiento está dominado por frases cortas, mientras WMT24++ contiene muchos párrafos largos;
2. **dominio**: el teacher sigue siendo superior sobre todo en social y literario; los modelos actuales ya lo superan en parte de news/speech;
3. **arquitectura de decodificación**: la profundidad del decoder domina la latencia autoregresiva, pero podar capas sin reentrenar crea un techo de calidad.

El experimento más importante ya fue validado localmente: una continuación de small EN→ES con datos multi-sentence/long-context mejoró WMT24++ de 37.23 a 39.44 BLEU con max_len 256, sin bajar OPUS ni FLORES. Esto no es una idea teórica; es la primera corrección que debería aplicarse a las demás direcciones/variantes.


## Resultados de la implementación v66

La investigación ya se convirtió en una familia entrenada y evaluada. Las cifras siguientes usan WMT24++ 959 con `max_len=256`, FLORES1012 y OPUS300.

### LengthMix en toda la familia

| Modelo | WMT EN→ES | WMT ES→EN | FLORES EN→ES | FLORES ES→EN |
|---|---:|---:|---:|---:|
| tiny lengthmix | 33.66 | 33.17 | 23.58 | 24.85 |
| small lengthmix | 39.44 | 37.62 | 27.46 | 27.74 |
| base lengthmix | 37.79 | 37.75 | 28.79 | 30.90 |

La corrección de longitud se confirmó en las tres variantes y no se limitó al piloto original. Por eso lengthmix es la base de la familia v66.

### Destilación social EN→ES

Se generaron traducciones sociales con Hy-MT3-1.8B usando beam n-best y monolingual social text. Después se compararon tres filtros: sin filtrar, COMET-QE estricto y COMET-QE permisivo. La variante elegida fue COMET-QE permisivo porque conserva ejemplos informales válidos pero elimina degeneraciones obvias.

| Modelo final EN→ES | WMT | OPUS | FLORES |
|---|---:|---:|---:|
| tiny socialqe | 34.19 | 36.21 | 23.57 |
| small socialqe | 39.73 | 40.19 | 27.47 |
| base socialqe | 38.40 | 39.61 | 28.81 |

La mejora WMT frente a lengthmix fue consistente: tiny +0.53, small +0.29, base +0.45 BLEU. En small/tiny no hubo regresión útil en FLORES/OPUS; base usa 800 pasos totales tras validar la extensión; ya no pierde FLORES frente a lengthmix (28.81 vs 28.79).

### Velocidad de la familia v66

CTranslate2 int8, beam 2, WMT300. Tesla T4 usa batch 96; Xeon CPU usa batch 32 e `intra_threads=4`.

| Modelo | T4 EN→ES | T4 ES→EN | Xeon EN→ES | Xeon ES→EN |
|---|---:|---:|---:|---:|
| tiny | 106.56 | 113.84 | 17.76 | 18.96 |
| small | 83.54 | 86.67 | 14.16 | 15.72 |
| base | 61.63 | 61.58 | 7.71 | 7.65 |

La selección de arquitectura importa más que otra poda: tiny ya ofrece el mejor punto eficiente práctico, small el mejor equilibrio y base la mejor calidad general/FLORES.

### Continuación v67: LengthMix escalado a 100k

La siguiente mejora vino de escalar el método ya validado, no de repetir el mismo ciclo: 80k pares originales + 20k concatenados. ES→EN mejoró en toda la familia.

| Modelo ES→EN | WMT antes | WMT v67 | OPUS v67 | FLORES v67 | Selección |
|---|---:|---:|---:|---:|---|
| tiny | 33.17 | 33.53 | 38.68 | 25.21 | 1000 pasos directos |
| small | 37.62 | 38.08 | 41.72 | 27.77 | soup 50% original+continuación |
| base | 37.75 | 38.48 | 43.36 | 31.20 | dos fases de 1000 pasos |

La continuación forward EN→ES ya no mejoró de forma útil: small quedó igual y base ganó solo +0.10 WMT con una pequeña pérdida FLORES, así que se conserva la v66 en esa dirección. La destilación dirigida reverse con dominio/news quedó casi neutra y no se aceptó sola; el model soup simple fue más útil.

### Resultados negativos importantes

- La adaptación social ES→EN no mejoró: lengthmix small ES→EN quedó en 37.62 WMT frente a 37.38-37.48 de las variantes sociales; social incluso bajó en ese dominio. Por tanto la familia final conserva los checkpoints lengthmix para ES→EN.
- La destilación general ES→EN con Hy-MT3 sobre frases OPUS cortas tampoco transfirió: 37.31 WMT frente a 37.62. Esto confirma que más distillation indiscriminada no es la solución.
- Los datos paralelos TED/Books apenas movieron WMT EN→ES: 39.40 frente a 39.44 de lengthmix. El problema literary/social no se resuelve solo añadiendo dominio paralelo clásico.
- Un decoder3 small destilado mejoró de 25.28 a 31.25 WMT tras 3000 pasos, pero sigue muy por debajo del tiny lengthmix decoder4 de 33.66 y del small completo de 39.44. No es una variante eficiente competitiva. La lección es no seguir podando capas naïvemente: el tiny decoder4 ya domina ese punto de diseño.

## Diagnóstico medido en la familia 64k

### Desbalance de longitud

En `hybrid120k_shuffled.jsonl`, usando el tokenizer small EN→ES:

- mediana aproximada: 22 tokens;
- media: 24.5 tokens;
- solo 0.36% de ejemplos supera 96 tokens;
- solo 0.2% supera 128 tokens.

En WMT24++ EN→ES:

- media: 45.2 tokens;
- 12.2% supera 96 tokens;
- 4.2% supera 128 tokens;
- máximo observado: 234 tokens.

Esto significa que incluso entrenar con `max_len=96` no basta: la longitud máxima existe, pero casi no hay ejemplos largos en la distribución.

### Dominio WMT24++ EN→ES, small v4 evaluado con max_len 256

| Dominio | small v4 | Hy-MT3-1.8B | Lectura |
|---|---:|---:|---|
| literary | 35.54 | 37.72 | teacher claramente mejor |
| news | 38.34 | 35.29 | student ya mejor |
| social | 35.96 | 40.61 | principal déficit de dominio |
| speech | 38.95 | 41.00 | teacher mejor, pero corregible con longitud |

El problema no es uniforme. No hace falta “más datos” indiscriminadamente; hacen falta datos sociales/literarios/largos y mejor balance de longitud.

## Experimento validado: multi-sentence resampling / mixSeq

Se creó `hybrid_lengthmix25.jsonl` con:

- 20,000 pares originales;
- 5,000 pares concatenados de 3-5 frases independientes;
- media de las frases aumentadas: 80 palabras inglesas;
- distribución resultante cercana a WMT: ~10.4% ejemplos >96 tokens y ~3.8% >128 tokens en una muestra;
- seed fija 43.

Después se continuó `small-en-es` v4 durante solo 300 pasos, batch 16, max_len 192, lr 5e-6.

### Resultado EN→ES

| Benchmark | small v4 | small + lengthmix | Delta |
|---|---:|---:|---:|
| WMT24++ 959, max_len 256 | 37.23 | **39.44** | **+2.21** |
| OPUS300 | 39.76 | **40.09** | **+0.33** |
| FLORES1012 | 27.11 | **27.46** | **+0.35** |

Por dominio WMT EN→ES:

| Dominio | small v4 | small + lengthmix | Teacher |
|---|---:|---:|---:|
| literary | 35.54 | 36.52 | 37.72 |
| news | 38.34 | 39.21 | 35.29 |
| social | 35.96 | 36.78 | 40.61 |
| speech | 38.95 | **44.24** | 41.00 |

Por longitud EN→ES:

| Tokens fuente | small v4 | small + lengthmix | Teacher |
|---|---:|---:|---:|
| 0-48 | 35.7 | 36.4 | 40.1 |
| 49-96 | 39.5 | 41.5 | 44.0 |
| 97-128 | 39.1 | 41.3 | 36.5 |
| 129-256 | 31.3 | **36.1** | 20.9 |

Interpretación: la mejora no viene solo de “frases largas”; también mejora bins medios. Pero el efecto más grande está en 129-256 tokens. El teacher sigue mejor en texto corto/social; ahí hace falta dominio y destilación, no solo longitud.

Reproducción del dataset:

```bash
python scripts/create_lengthmix_data.py \
  --input data/hybrid120k_shuffled.jsonl \
  --output data/hybrid_lengthmix25.jsonl \
  --original-count 20000 \
  --augmented-count 5000 \
  --seed 43
```

El script actual reproduce exactamente el dataset del experimento (`sha256 bf3cbcac...`).

## Técnicas investigadas y prioridad práctica

### 1. Multi-sentence resampling / mixSeq — prioridad máxima

Concatena varios pares paralelos independientes para crear ejemplos largos. La literatura reporta mejoras de aproximadamente 0.3-0.76 BLEU en varios pares y reduce degradación por beam search; en nuestro piloto small EN→ES el efecto fue mucho mayor (+2.21 BLEU WMT) porque el desbalance de longitud era grande.

Acción recomendada: aplicar a tiny/small/base en ambas direcciones, pero validando OPUS/FLORES y ejemplos largos manualmente. No convertir todo el corpus en concatenaciones; 15-25% aumentado parece suficiente.

Fuentes: [Multi-Sentence Resampling](https://aclanthology.org/2021.emnlp-main.677/), [mixSeq](https://aclanthology.org/2021.iwslt-1.23/), [Sequence Length is a Domain](https://arxiv.org/abs/2109.07276).

### 2. Distill-Adapt-Distill y mezcla synthetic+reference — prioridad alta

La práctica recomendada no es usar solo una traducción del teacher. Mejor:

1. destilar primero con datos generales;
2. adaptar teacher/modelo al dominio;
3. destilar de nuevo con datos in-domain;
4. continuar con referencias humanas mientras mejore validación.

También es preferible generar varias hipótesis del teacher por frase, seleccionar/ponderar las mejores con referencia o COMET, y mezclar synthetic+original en vez de reemplazar todo lo humano.

Acción recomendada: usar Hy-MT3/base como teacher para crear n-best o múltiples candidatos solo en dominios débiles: social, literario, speech. No regenerar millones de frases indiscriminadamente.

Fuentes: [Distill, Adapt, Distill](https://arxiv.org/html/2003.02877), [Sampling and Filtering of NMT Distillation Data](https://aclanthology.org/2021.naacl-srw.1/), [KD4MT survey](https://arxiv.org/html/2602.15845).

### 3. Filtrado por COMET/QE y selección curricular — prioridad alta

Filtrar con QE puede reducir el corpus a la mitad y aun así mejorar hasta ~1.3-1.7 BLEU en algunos benchmarks. La selección curricular reporta hasta +2.2 BLEU y convergencia ~50% más rápida en ciertos escenarios. La lección práctica no es usar menos datos siempre, sino usar mejor los datos.

Acción recomendada: puntuar el corpus con COMET/QE en la dirección correcta, eliminar el 5-15% peor, pero mantener diversidad de dominio/longitud. Evitar sobrefiltrar frases largas o social, que son precisamente el déficit.

Fuentes: [There's No Data like Better Data](https://aclanthology.org/2023.wmt-1.50/), [Data Selection Curriculum](https://aclanthology.org/2022.findings-emnlp.113/).

### 4. Datos de dominio social/literario/speech — prioridad alta

El teacher no gana en todo; gana sobre todo en social EN→ES y conserva ventaja en literary. Por tanto el siguiente corpus debería construirse por dominio:

- social/informal: comentarios, foros, subtítulos, conversaciones;
- speech: transcripciones largas tipo TED/YouTube/podcast;
- literary: libros/narrativa con licencia adecuada;
- news: no necesita tanta prioridad porque los estudiantes ya superan al teacher en news.

Acción recomendada: crear un paquete de 100k-300k ejemplos balanceado por dominio y longitud, no solo un corpus grande. Medir por dominio antes/después.

### 5. Flexible depth / LayerDrop / NASH — prioridad media-alta para eficiencia

La literatura de compresión indica que el número de capas del decoder es el factor dominante de velocidad. No conviene repetir el pruning ingenuo a 2 capas que ya mostró un techo de calidad. Mejores caminos:

- entrenar con LayerDrop/flexible depth para que un mismo modelo soporte decoder 2/3/4/6;
- usar NASH: encoder más estrecho y decoder más corto, con pruning estructurado durante entrenamiento;
- aplicar group-lasso structured pruning a FFN/heads en vez de borrar capas completas.

Acción recomendada: primero experimento small decoder3 destilado desde base/small v4 con datos lengthmix. Si decoder3 mantiene WMT largo, se convierte en la variante eficiente. Después evaluar flexible-depth solo si necesitamos una sola familia entrenada para varios dispositivos.

Fuentes: [NASH](https://aclanthology.org/2023.findings-emnlp.404/), [Group Lasso pruning](https://aclanthology.org/2021.wmt-1.116/), [flexible depth](https://aclanthology.org/2020.findings-emnlp.385/).

### 6. SSRU decoder y lexical shortlist — prioridad media, más ingeniería

Los sistemas ganadores de eficiencia usan decoders SSRU/AAN o RNN-like, shortlists léxicos, pruning estructurado y cuantización. Un shortlist puede reducir mucho el coste del vocabulario; SSRU reduce la complejidad del decoder de O(n²) a O(n). El problema es que no encajan directamente en Marian/Transformers.js/CTranslate2 sin runtime o arquitectura personalizada.

Acción recomendada: no empezar por aquí. Primero agotar decoder3 + structured pruning + batching/CT2. SSRU/shortlist es una fase de runtime/modelo nuevo si necesitamos máxima velocidad CPU.

Fuentes: [Ludicrously Fast NMT](https://aclanthology.org/D19-5632/), [WMT efficiency pruning/quantization](https://aclanthology.org/2021.wmt-1.74.pdf), [Marian lexical shortlists](https://marian-nmt.github.io/docs/).

### 7. Regularización y hyperparameters — prioridad media-baja ahora

Label smoothing, dropout, attention dropout y layer dropout importan, especialmente con pocos datos. Pero en esta familia el bottleneck medido es distribución/dominio/arquitectura, no simplemente sobreajuste. Cambiar regularización sin arreglar longitud probablemente produce mejoras pequeñas.

Acción recomendada: probar label smoothing 0.1 solo después de fijar la mezcla lengthmix/domain. Evaluar por WMT/FLORES/OPUS y longitud, no por validation loss solamente.

## Roadmap recomendado

### Fase 1 — validada y barata

1. Aplicar lengthmix/MSR a ES→EN small y validar.
2. Aplicar a tiny/base en ambas direcciones.
3. Evaluar siempre WMT con max_len 256 y por dominio/longitud.
4. Aceptar solo si OPUS/FLORES no bajan más de ~0.3 BLEU.

Coste estimado en T4: minutos por dirección para continuaciones de 300 pasos, no horas.

### Fase 2 — dominio dirigido

1. Construir corpus social/literary/speech balanceado.
2. Filtrar con COMET/QE sin eliminar ejemplos largos.
3. Generar n-best teacher solo en esos dominios.
4. Entrenar con mezcla synthetic+human references.

Criterio de éxito: cerrar al menos la mitad del gap social/literario sin perder speech/news.

### Fase 3 — eficiencia estructural

1. Destilar decoder3 usando lengthmix/domain data.
2. Evaluar structured width pruning de FFN/heads.
3. Si decoder3 se mantiene, exportar tiny/small/base eficientes a CT2/ONNX.
4. Dejar SSRU/shortlist para una fase de runtime dedicada.

## Regla de evaluación permanente

No aceptar modelos solo por OPUS o validation loss. La evaluación mínima debe incluir:

- WMT24++ completo 959 por dirección;
- FLORES1012;
- OPUS300 como control de regresión;
- BLEU por dominio y por bins de longitud;
- max_len de evaluación 256 para no truncar párrafos;
- throughput/latencia en el runtime de destino.
