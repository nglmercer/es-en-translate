# Browser runtime and web-target models

This project uses a web-specific export instead of trying to run the server-oriented CTranslate2 artifacts in the browser. The recommended production path is:

1. directional Marian students with the vocabulary reduced from 65,001 to 48,001 entries;
2. Transformers.js-compatible merged-decoder ONNX;
3. dynamic int8 (`q8`) for the default WASM runtime;
4. cross-origin isolation so ONNX Runtime Web can use threaded WASM;
5. a Web Worker, browser cache and beam 2 for the default quality/latency balance.

## Why 48k vocabularies

A single bidirectional student was trained and exported, but it was not accepted as the default because the new reverse direction remained much weaker than the directional reference. Directional vocabulary truncation preserves quality without retraining.

OPUS test subset, first 100 sentences, beam 2, PyTorch/Hugging Face before ONNX quantization:

| Model | EN→ES BLEU | ES→EN BLEU | Note |
|---|---:|---:|---|
| full 65k directional | 31.05 | 37.19 | reference tiny v3 with merged fast tokenizer |
| web directional 48k | 30.70 | 37.25 | recommended; essentially no quality loss |
| web directional 32k | 30.37 | 34.76 | smaller/faster, but loses ES→EN quality |
| retrained bidirectional 32k | 29.63 | 23.67 | rejected |

The 48k student has about 60.8M parameters per direction. Its embedding table is much smaller than the original 65k table but keeps the frequent English/Spanish pieces.

## Artifact layout

Each Hugging Face web repository should contain this layout:

```text
README.md
config.json
generation_config.json
special_tokens_map.json
tokenizer.json
tokenizer_config.json
web-model.json
onnx/encoder_model_quantized.onnx
onnx/decoder_model_merged_quantized.onnx
onnx/encoder_model_quantized.onnx.gz
onnx/decoder_model_merged_quantized.onnx.gz
```

Optional experimental WebGPU files can be added as `onnx/encoder_model_q4f16.onnx` and `onnx/decoder_model_merged_q4f16.onnx`, but they are not the default. In a 30-sentence beam-1 smoke test, q8 preserved quality while q4f16 degraded EN→ES quality noticeably:

| Runtime | EN→ES BLEU | ES→EN BLEU |
|---|---:|---:|
| PyTorch fp32 48k | 32.08 | 37.56 |
| ONNX q8 | 32.97 | 40.49 |
| ONNX q4f16 | 28.00 | 38.72 |

The small-sample q8 increase is quantization/test noise, but importantly there is no observed q8 regression. The local Tesla T4 WebGPU adapter also does not expose the optional `shader-f16` feature to Chrome/Dawn, so q4f16 could not be accelerated in this environment.

Approximate download per direction when selected by dtype:

| Artifact | Size before compression | Zip size |
|---|---:|---:|
| q8 WASM | 108 MiB | 77-78 MiB |
| optional q4f16 WebGPU | 128 MiB | not recommended by default |

The browser downloads only the files for the selected dtype, not both variants.

## Lossless download compression

LLM-based compressors such as Voyage AI `ilogs` are designed for predictable text/log streams, not quantized binary tensors. They also need a compressor model and arithmetic-decoding runtime that would be larger and slower than the savings for a ~108 MiB browser artifact. They are therefore not a practical way to distribute these ONNX weights.

Lossless compression is still worthwhile because int8 weight tensors are not random noise. Gzip reduces the q8 payloads from 111.6 MB to 79.4 MB EN→ES and 80.4 MB ES→EN (about 1.4x). XZ is only a few percent smaller and cannot be decoded with browser `DecompressionStream`, so the web runtime uses gzip.

`coi-sw.js` transparently rewrites whole-file `.onnx` requests to `.onnx.gz` when that file exists and decompresses them with the browser-native gzip `DecompressionStream`. Gzip is lossless, so the ONNX bytes are identical after decompression. It falls back to the uncompressed URL otherwise. It also shares the decompressed buffer for concurrent encoder/decoder session creation, avoiding duplicate downloads during first load. Range requests are not compressed because they cannot be mapped through a gzip stream.

Hugging Face serves `.gz` objects as `application/gzip` without a `Content-Encoding: gzip` header, so the browser does not transparently decompress them before the service worker sees the bytes. This was checked against an existing public `.jsonl.gz` object; the response starts with the gzip magic bytes `1f8b`.

The default clean build writes both uncompressed and `.gz` files. The uncompressed files are a compatibility fallback; browsers with the service worker download only the gzip copies. A gzip-only artifact is sufficient for modern browsers and is the configuration validated end-to-end here; use `--gzip-only-artifacts` when fallback compatibility is not needed.

## Publishing

The demo defaults to Small v67 ([EN → ES](https://huggingface.co/melser/es-en-translate-web-small-v67-en-es), [ES → EN](https://huggingface.co/melser/es-en-translate-web-small-v67-es-en)). The original 48k exports below are selected with `?model=v1`:

```bash
hf repo create es-en-translate-webtiny48k-en-es --type model
hf repo create es-en-translate-webtiny48k-es-en --type model
hf upload melser/es-en-translate-webtiny48k-en-es webbuild/release/webtiny48k-en-es-q8 .
hf upload melser/es-en-translate-webtiny48k-es-en webbuild/release/webtiny48k-es-en-q8 .
```

Do not commit the ONNX artifacts to the website git repository. `web/public/models/` is gitignored. The Vite dev server probes local files automatically; opt in with `?local-model` on a production preview. The public site loads the published files directly.

## Measured latency

Chrome on the session Xeon, short sentence `Hello world. How are you?`, beam 1, warm model unless stated otherwise:

| Setup | Warm latency |
|---|---:|
| original 65k tiny q8, no isolation | ~400 ms |
| 32k q8, no isolation | ~200 ms |
| 48k q8, no isolation | ~237-260 ms |
| 48k q8, cross-origin isolated | **~96-135 ms** |

The first load in the local uncompressed test was about 7-10 seconds through the Vite preview server because it includes model download, WASM compilation and session creation. With gzip-only model files served by a plain static server, first load was 5.5-5.6 seconds per direction and warm latency was 83-125 ms. The static access log showed exactly one request for each `.onnx.gz` file even though session creation requests the model more than once. In the earlier uncompressed static-server test, the service worker enabled isolation correctly and warm latency was 88-167 ms before stabilizing near 107 ms. Beam 2 measured 101-119 ms in the browser after warmup. In `scripts/benchmarks/benchmark-local.mjs` under Node on the same machine, five short EN→ES sentences averaged 68.8 ms at beam 1 and 68.2 ms at beam 2. Real first-load time depends on network and device; subsequent loads benefit from the browser cache. The warm numbers are interactive single-sentence latency, not server throughput.

## Cross-origin isolation

Threaded WASM requires `crossOriginIsolated`. The app does two things:

- Vite dev/preview sends `Cross-Origin-Opener-Policy: same-origin` and `Cross-Origin-Embedder-Policy: credentialless`.
- `public/coi-sw.js` installs a service worker that adds those headers on static hosts such as GitHub Pages. The first visit can reload once while the service worker takes control.

`credentialless` is used instead of `require-corp` so public cross-origin model/CDN downloads are less likely to be blocked.

## Reproduction

Create the exact conversion environment. CPU torch is sufficient because export and quantization do not need a GPU:

```bash
python3.10 -m venv .venv-webconvert
. .venv-webconvert/bin/activate
pip install -r requirements-web-convert.txt
```

Run the clean end-to-end build. The model arguments can be local checkpoint directories or the published Hugging Face repository ids; hub repositories are downloaded automatically:

```bash
python scripts/build_web_models.py \
  --en-es-model melser/es-en-translate-tiny-en-es-v3 \
  --es-en-model melser/es-en-translate-tiny-es-en-v3 \
  --work-dir webbuild \
  --overwrite
```

The script recreates the 48k students, exports the merged-decoder ONNX layout, quantizes q8, packages config/tokenizer files, writes deterministic `.onnx.gz` copies and creates `webbuild/release/build-manifest.json` with input hashes, output hashes, sizes and step timings. In the validation rebuild, the reduced 48k EN→ES student was bit-for-bit identical to the manually produced student; the final browser artifacts were then validated end-to-end.

Useful local checks:

```bash
cd web
npm ci
npm run build
npm run preview -- --host 127.0.0.1 --port 4186
node tests/browser/test-translate-local.mjs
node scripts/benchmarks/benchmark-local.mjs public/models/webtiny48k-en-es q8 2 3
```

`npm test` exercises the production UI at desktop and mobile widths and checks worker cancellation, stale responses, clipboard, and locale persistence using a simulated worker. For real inference, run the browser smoke scripts against the built site. Pass `SITE_URL` with `?model=v1&local-model` to test a local 48k export rather than the published default.


## Web v2 export-first models

See [web-v2.md](web-v2.md) for the frequency-vocabulary v2 pipeline. The browser supports these optional local/remote artifact families through the `model` query parameter:

- `?model=v2`: 32k frequency vocabulary, 3 decoder layers; intended production efficiency candidate;
- `?model=v2fast`: 32k frequency vocabulary, 2 decoder layers; experimental lowest-latency variant with worse long-text quality;
- `?model=v2d4`: 32k frequency vocabulary, full 4 decoder layers; quality-preserving compression baseline.

The default without a query parameter remains the validated 48k production artifact.

## Mixed-language input
The direction-specific web checkpoints can repeat or lose content when the text switches languages. Detecting the dominant source language does not validate the translation. The [mixed-input fixture](../web/tests/fixtures/mixed-language-quality.jsonl) records a real failure from Margen with a manually written reference; keep this case out of training.

Before retraining, establish a held-out baseline by direction: same-language spans preserved, no repeated loops, every sentence represented, and no regression on clean parallel text. Compare a sentence-level skip/translate pipeline for clearly monolingual spans against a targeted fine-tune on separate code-switched examples with full target sentences. Report intra-sentence switches separately; a sentence-level router cannot repair them. Re-export and test the quantized browser checkpoints before switching the default.
