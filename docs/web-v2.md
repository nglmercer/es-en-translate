# Web v2 model design

The v2 student is designed around the browser artifact instead of adapting a server checkpoint afterward. The design rule is that no architecture is trained for hours until these gates pass:

1. tokenizer ids, embeddings and `final_logits_bias` are remapped and verified row by row;
2. the merged-decoder ONNX export succeeds with the exact Transformers.js layout;
3. q8 quantization succeeds and the package loads in `@huggingface/transformers`;
4. quality, token-length inflation, download size and latency are measured against the current 48k model on the same machine.

## Architecture

The current v2 candidate is directional and Marian-compatible:

- shared encoder/decoder vocabulary reduced to 32k pieces by corpus frequency;
- encoder: 6 layers, width 512, FFN 2048;
- decoder: 3 layers instead of 4, width 512, FFN 2048;
- sinusoidal positions, tied embeddings, dynamic-int8 q8 WASM;
- no custom ONNX operators or runtime patches.

The initial efficiency-first candidate used a 2-layer decoder. Testing then exposed a real capacity ceiling: even after distillation and diverse-data continuations it stayed near 24-25 BLEU on WMT24++ long news sentences, while a 3-layer student with much less adaptation already reached 29.14 BLEU in EN→ES. The full 4-layer frequency student reached 29.42 BLEU zero-shot. For that reason the production candidate is the 3-layer decoder; the 2-layer version is retained only as an experimental short-text/fast variant. The 24k vocabulary candidate was rejected before training because corpus coverage fell to roughly 94-97% depending on language/direction.

## Vocabulary surgery

The first implementation reordered embeddings but left Marian's learned `final_logits_bias` in the original order. That produced fluent-looking but corrupted outputs dominated by commas. `create_frequency_vocab_student.py` now remaps both tensors, writes `vocab-map.json`, and `validate_frequency_student.py` checks every row before conversion or training.

The frequency data covers 324,982 parallel rows and 12.3M tokens. At 32k pieces the balanced vocabulary covers 97.83% of tokens versus 96.80% for naive prefix truncation. Source-weighted selection was tested but did not improve zero-shot quality, so the default weight is 1.0.

## Export fixes required for clean v2 builds

The conversion path now handles two cases that previously caused confusing failures:

- local checkpoint directories are converted into safe output directory names instead of absolute-path-like export names;
- `--tokenizer_id` is honored when generating Marian `tokenizer.json`, and tokenizer config files are saved even when the model checkpoint itself does not contain tokenizer files;
- conversion accepts an explicit `--output_name`, avoiding collisions when both directional checkpoints are named `final`.

`scripts/build_web_models.py --student-method existing` can export a trained v2 checkpoint without applying vocabulary surgery a second time. `--student-method frequency` remains available for producing the initialized student from an original checkpoint.


## Training recipe used for the candidate

The efficient student is not trained from zero. It is initialized from tiny v3 after frequency-aware surgery. The accepted decoder3 recipe then uses diverse parallel data rather than only train-like OPUS text:

- EN→ES: 6,000 steps on the directional base-teacher distillation mix, then 2,500 steps on `hybrid120k_flores_mix.jsonl` (news/COMET-filtered/FLORES-style diverse parallel data), batch 64;
- ES→EN: 2,000 steps on the same hybrid mixture directly from the initialized decoder3 student, batch 64.

Longer decoder2 continuations were also trained, including OPUS-heavy and hybrid continuations. They recovered OPUS100 but stayed near 24-25 BLEU on WMT24++300, exposing a capacity ceiling rather than a data-schedule problem. That is why decoder3 is the accepted v2 architecture.

## Architecture comparison

OPUS100 is a short, train-like test; WMT24++300 contains longer held-out news/social/literary text and exposed the capacity limit much better.

| Variant | OPUS100 EN→ES | WMT24++300 EN→ES | gzip q8 | Interpretation |
|---|---:|---:|---:|---|
| 48k decoder4 production | 30.70 | 30.77 | 79.4 MB | quality reference |
| 32k decoder4 zero-shot | 29.81 | 29.42 | ~63.0 MB | quality-safe compression baseline |
| 32k decoder3, initial 6k distill | 28.35 | 29.14 | 59.5-60.2 MB final | best quality/efficiency candidate |
| 32k decoder2, long hybrid training | 29.85 | 24.37 | ~56.2 MB | fast but rejected for general-purpose quality |

The OPUS score alone would have made decoder2 look acceptable. The WMT result is the reason the v2 gate uses more than one distribution and longer sentences.

## Measurements

Final PyTorch validation, beam 2:

| Model | OPUS100 EN→ES | OPUS100 ES→EN | WMT24++300 EN→ES | WMT24++300 ES→EN |
|---|---:|---:|---:|---:|
| current 48k decoder4 production | 30.70 | 37.25 | 30.77 | 29.09 |
| v2 32k decoder3 final | 29.83 | 32.96 | 29.48 | 28.16 |

The accepted v2 model is therefore within 0.87-1.29 BLEU of the production artifact on the harder long-text WMT test, while reducing the compressed browser download by about 25%. OPUS100 remains better for the 48k model, especially ES→EN, because that test is closer to the original training distribution.


ONNX q8 validation on the same OPUS100 rows remained close to PyTorch: EN→ES 29.44 vs 29.83 BLEU; ES→EN 32.33 vs 32.96 BLEU. The gzip artifacts are lossless-verified by SHA256 before the uncompressed files are removed.

Sizes measured from q8 exports:

| Model | q8 ONNX | gzip artifact |
|---|---:|---:|
| current 48k decoder4 | 111.6 MB | 79-80 MB per direction |
| v2 32k decoder3 | 82.5 MB | 59.5 MB EN→ES; 60.2 MB ES→EN |


Final Node/WASM q8 comparison on the otherwise idle Xeon, beam 2, five timed runs after load:

| Direction | current 48k mean / load | v2 32k decoder3 mean / load |
|---|---:|---:|
| EN→ES | 69.4 ms / 806 ms | 61.6 ms / 614 ms |
| ES→EN | 80.1 ms / 856 ms | 57.4 ms / 627 ms |

These are single-session interactive-style measurements, not server throughput. The largest consistent win is download/model initialization; per-sentence speed improves roughly 11-28% depending on direction.

## Browser validation

The gzip-only 32k decoder4 artifact was validated in Chrome through the service-worker path at `?model=v2d4`: first translation 4.65 s including download/decompression, then 115-136 ms warm on the session Xeon while training jobs were still running. Output was correct: `Hello world. How are you?` -> `Hola mundo. ¿Cómo estás?`.

The final gzip-only decoder3 artifact was also validated at `?model=v2`: first translation 4.50 s including download/decompression, then 68-104 ms warm. Output remained `Hola mundo. ¿Cómo estás?`.

This test exposed two local-runtime edge cases now fixed in the service worker/bootstrap:

- some static servers already apply `Content-Encoding: gzip` to `.onnx.gz`, so the response may already be decompressed; the worker now checks the gzip magic bytes before invoking `DecompressionStream`;
- local Vite preview already sends cross-origin-isolation headers, so the old `!crossOriginIsolated` guard prevented service-worker registration entirely; registration is now unconditional, with the one-time reload still used so the page becomes controlled.
