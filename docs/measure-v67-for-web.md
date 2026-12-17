# Medir Small v67 para la web (chrF++ y velocidades) — instrucciones para el agente en la PC con Xeon

El gráfico web de https://nglmercer.github.io/es-en-translate/ ya muestra **Small v67 solo en BLEU**.
Faltan sus datos de **chrF++**, **CPU frases/s** y **GPU frases/s** porque la familia v67 se publicó
solo con BLEU (`release/metrics.json`). Este documento es la tarea completa para obtenerlos en la PC
con la Xeon, rellenar `artifacts/es-en-translate/benchmarks.json` y abrir el PR.

## Objetivo

1. Evaluar `melser/es-en-translate-small-en-es-v67` y `melser/es-en-translate-small-es-en-v67`
   (CTranslate2 INT8, beam 2) en FLORES-200 devtest (1012), WMT24++ es-MX (959) y OPUS test (300),
   ambas direcciones, para obtener **chrF++** (el BLEU ya está publicado y sirve de control).
2. Medir velocidad en el harness de los gráficos: OPUS 300, CPU `batch_size=64, inter_threads=1,
   intra_threads=4` y, si hay GPU, CUDA `batch_size=256`.
3. Completar la entrada `models.smallv67` de `artifacts/es-en-translate/benchmarks.json`, ajustar
   la web para mostrar Small v67 también en chrF++/CPU/GPU y abrir un PR contra `main`.

## Reglas

- No inventes ni copies números de otros modelos. Todo número del PR sale de una corrida real en esta PC.
- No modifiques los BLEU ya publicados de `smallv67` ni `release/metrics.json`.
- Si un paso falla o un resultado no cuadra con el control de BLEU (paso 4), detente y reporta en el PR.
- Trabaja en una rama nueva y abre PR. No hagas push directo a `main`.

## Paso 0 — Entorno

```bash
git clone https://github.com/nglmercer/es-en-translate.git
cd es-en-translate
git checkout -b measure/small-v67-web
uv venv --python 3.11 .venv
source .venv/bin/activate
# Conjunto mínimo para evaluar CTranslate2 en CPU (no hace falta torch CUDA):
uv pip install "ctranslate2==4.5.0" "datasets==3.1.0" "transformers==4.46.3" \
  "sentencepiece==0.2.0" "sacrebleu==2.4.3" "huggingface-hub==0.36.2"
hf auth login   # solo si el download pide sesión; los repos v67 son públicos
lscpu | grep -E "Model name|^CPU\(s\)"   # anota la CPU exacta para el PR
nvidia-smi -L 2>/dev/null || echo "sin GPU"
```

## Paso 1 — Descargar los modelos

```bash
hf download melser/es-en-translate-small-en-es-v67 --local-dir models/small-en-es
hf download melser/es-en-translate-small-es-en-v67 --local-dir models/small-es-en
ls models/small-en-es/ctranslate2/small-en-es-int8/model.bin
```

## Paso 2 — Construir los archivos de prueba (`data/*.jsonl`, formato `{"en": ..., "es": ...}`)

El repo no incluye los test sets (están en `data/`, excluido por `.gitignore`). Reconstrúyelos desde
las fuentes oficiales y verifica los conteos exactos antes de evaluar:

| Archivo | Fuente oficial | Filas exactas |
| --- | --- | --- |
| `data/flores1012.jsonl` | FLORES-200 devtest (1012 frases, pares en/es) | 1012 |
| `data/wmt24pp959.jsonl` | WMT24++ es-MX (959 segmentos, pares en/es) | 959 |
| `data/opus300.jsonl` | Primeras 300 filas del split test de `Helsinki-NLP/opus-100` (en-es) | 300 |

```bash
mkdir -p data
python3 - <<'EOF'
import json
from datasets import load_dataset

def write(path, rows):
    assert len(rows) == expected[path], (path, len(rows))
    with open(path, "w", encoding="utf-8") as f:
        for en, es in rows:
            f.write(json.dumps({"en": en, "es": es}, ensure_ascii=False) + "\n")

expected = {"data/flores1012.jsonl": 1012, "data/wmt24pp959.jsonl": 959, "data/opus300.jsonl": 300}

# FLORES-200 devtest: adapta la carga a la fuente oficial que uses (p. ej. el dataset
# `facebook/flores` o la descarga oficial de FLORES-200); quédate solo con en/es devtest.
ds = load_dataset("facebook/flores", "all", split="devtest")  # ajusta config/columnas si difiere
write("data/flores1012.jsonl", [(r["en"], r["es"]) for r in ds])

# WMT24++ es-MX: descarga oficial de WMT24++ (configuración es-MX), columnas source/target en/es.
# ... (misma normalización a {"en","es"})

# OPUS test: primeras 300 del test de opus-100.
ds = load_dataset("Helsinki-NLP/opus-100", "en-es", split="test").select(range(300))
write("data/opus300.jsonl", [(r["translation"]["en"], r["translation"]["es"]) for r in ds])
EOF
wc -l data/flores1012.jsonl data/wmt24pp959.jsonl data/opus300.jsonl
```

> Si la carga de FLORES o WMT24++ difiere de este esqueleto, adapta el código de carga, pero el
> resultado debe ser exactamente `{"en","es"}` con 1012/959/300 filas. Documenta en el PR qué
> fuente y versión usaste.

## Paso 3 — Calentamiento (descartar)

```bash
python scripts/evaluate_ct2_directional.py \
  --model models/small-en-es/ctranslate2/small-en-es-int8 --tokenizer models/small-en-es \
  --direction en-es --test-file data/opus300.jsonl --out /tmp/warmup.json \
  --max-samples 64 --batch-size 64 --beam-size 2 --max-len 256 \
  --inter-threads 1 --intra-threads 4 --device cpu
```

## Paso 4 — Evaluar calidad (chrF++) y velocidad CPU

Una corrida por dirección y dataset. Ojo: `--max-samples` debe ser el total del dataset
(el default 100 truncaría los resultados). La corrida OPUS 300 con estos parámetros es
exactamente la medición CPU de los gráficos (`sentences_per_second`).

```bash
for spec in "flores1012 1012" "wmt24pp959 959" "opus300 300"; do
  set -- $spec; name=$1; n=$2
  for d in en-es es-en; do
    python scripts/evaluate_ct2_directional.py \
      --model models/small-$d/ctranslate2/small-$d-int8 --tokenizer models/small-$d \
      --direction $d --test-file data/$name.jsonl \
      --out artifacts/es-en-translate/smallv67-$name-beam2.json \
      --max-samples $n --batch-size 64 --beam-size 2 --max-len 256 \
      --inter-threads 1 --intra-threads 4 --device cpu
  done
done
```

**Puerta de control (obligatoria):** el BLEU reproducido debe coincidir con el ya publicado
(en `benchmarks.json` → `smallv67`, desde `release/metrics.json`) con tolerancia ±0.1:

| Dataset | EN→ES BLEU | ES→EN BLEU |
| --- | --- | --- |
| FLORES-200 (1012) | 27.47 | 27.77 |
| WMT24++ (959) | 39.73 | 38.08 |
| OPUS (300) | 40.19 | 41.72 |

Si un BLEU difiere en más de 0.5, el test file o los parámetros están mal: detente, revisa y
explica en el PR. No sobrescribas los BLEU publicados.

## Paso 5 — Velocidad GPU (solo si hay GPU, p. ej. Tesla T4)

```bash
nvidia-smi -L   # si no hay GPU, salta este paso y dilo en el PR
for d in en-es es-en; do
  python scripts/evaluate_ct2_directional.py \
    --model models/small-$d/ctranslate2/small-$d-int8 --tokenizer models/small-$d \
    --direction $d --test-file data/opus300.jsonl --out /tmp/smallv67-gpu-$d.json \
    --max-samples 300 --batch-size 256 --beam-size 2 --max-len 256 \
    --inter-threads 1 --intra-threads 4 --device cuda
done
```

## Paso 6 — Rellenar `benchmarks.json`

En `artifacts/es-en-translate/benchmarks.json`, entrada `models.smallv67`, agrega por dataset y
dirección `chrf++`, `seconds` y `sentences_per_second` desde los JSON del paso 4 (sin tocar
`bleu` ni `n`), y los campos de velocidad del harness. Queda así (valores de ejemplo):

```json
"smallv67": {
  "description": "... (sin cambios)",
  "parameters_per_direction": 77943296,
  "artifact_size_mb_per_direction": 87,
  "opus300": {
    "en-es": { "bleu": 40.19, "chrf++": 0.00, "n": 300, "seconds": 0.00, "sentences_per_second": 0.00 },
    "es-en": { "bleu": 41.72, "chrf++": 0.00, "n": 300, "seconds": 0.00, "sentences_per_second": 0.00 }
  },
  "flores1012": { "...": "igual, con chrF++ medido" },
  "cpu_batch64_opus300_sentences_per_second": { "en-es": 0.0, "es-en": 0.0 },
  "cuda_batch256_opus300_sentences_per_second": { "en-es": 0.0, "es-en": 0.0 },
  "wmt24pp959": { "...": "igual, con chrF++ medido" }
}
```

`cpu_batch64_opus300_sentences_per_second` = `sentences_per_second` de la corrida OPUS 300 del
paso 4. `cuda_...` = `sentences_per_second` del paso 5 (omitir el campo si no hubo GPU).
Si tu CPU no es la Xeon Platinum 8259CL de 8 núcleos que declara `settings.hardware.cpu`,
no la sobrescribas en silencio: anota la CPU real en el cuerpo del PR y propón el ajuste ahí.

## Paso 7 — Mostrar Small v67 en chrF++/CPU/GPU en la web

En `web/src/App.vue`, el bloque `if (m === 'bleu')` de `rows` agrega Small v67 solo en BLEU.
Extiende el mismo patrón condicional: agregarla en chrF++ si `chrf++` existe en los datos, y en
CPU/GPU si existen los campos de velocidad (nunca dejar `undefined`/`NaN` en el gráfico).
En `web/test.mjs`, ajusta los conteos de barras esperados (BLEU 5; chrF++ 5 si se agregó;
CPU/GPU 4 si se agregó la fila, 3 si no) y verifica:

```bash
cd web && npm ci && npm run build && npm test
```

## Paso 8 — Abrir el PR

```bash
git add artifacts/es-en-translate/benchmarks.json artifacts/es-en-translate/smallv67-*-beam2.json \
  web/src/App.vue web/test.mjs
git commit -m "Measure Small v67 chrF++ and CPU/GPU speed for web charts"
git push -u origin measure/small-v67-web
gh pr create --base main --title "Measure Small v67 chrF++ and speeds for web charts" --body "..."
```

Cuerpo del PR (incluir todo esto):

- Hardware: salida de `lscpu` (modelo de CPU y núcleos) y `nvidia-smi -L` (o "sin GPU").
- Fuente de cada test set (FLORES/WMT24++/OPUS) y conteos verificados (1012/959/300).
- Tabla de resultados: BLEU reproducido vs publicado (puerta del paso 4), chrF++ y frases/s.
- Comandos exactos corridos y cualquier desviación respecto a este documento.
- Salida de `npm run build` y `npm test`.

## Referencias en el repo

- Datos v67 y BLEU publicados: `release/metrics.json`, `release/README.md`
- Evaluador: `scripts/evaluate_ct2_directional.py` (usa `evaluate_direction` en
  `scripts/evaluate_opus_ct2.py`, que ya calcula BLEU + chrF++ + tiempos)
- Esquema de salida esperado: `artifacts/es-en-translate/small-flores1012-beam2.json` (formato de los v3)
- Ajustes de los gráficos: `artifacts/es-en-translate/benchmarks.json` → `settings`
