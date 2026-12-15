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

A 2-layer decoder was also trained. It is smaller and slightly faster, but the 3-layer candidate is the default unless the speed difference becomes decisive because it is consistently better in quality. The 24k vocabulary candidate was rejected before training because corpus coverage fell to roughly 94-97% depending on language/direction.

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

The efficient student is not trained from zero. It is initialized from tiny v3 after frequency-aware surgery, then adapted in two phases:

1. 6,000 steps on the directional base-teacher distillation mix (`base_distill_mix-<direction>.jsonl`), batch 64, learning rate 7e-5;
2. a shorter continuation on the diverse parallel web mix (`web_train_mix325k.jsonl`), batch 64, learning rate 4e-5.

The continuation is important: at 2,000 continuation steps the EN→ES decoder2 student improved from 27.53 to 29.73 BLEU on OPUS100, nearly closing the gap to the 30.70 BLEU production 48k student. Final metrics in this document must be read as the quality gate for the accepted artifact.

## Measurements

OPUS100, first 100 rows, beam 2, EN→ES unless noted:

| Model | BLEU | chrF++ | Notes |
|---|---:|---:|---|
| current 48k directional | 30.70 | — | existing production reference |
| naive32 full decoder | 30.37 | — | earlier prefix truncation |
| frequency32 full decoder, zero-shot | 29.81 | 54.66 | no training; validates surgery |
| frequency32 decoder2, 6k distill fine-tune | 27.53 | 53.29 | before diverse-data continuation |
| frequency32 decoder3, 6k distill fine-tune | 28.35 | 54.02 | quality fallback experiment |
| frequency32 decoder2, distill + 4k web continuation | 29.57 | 54.44 | current efficiency-first v2 candidate |
| frequency32 full decoder ES→EN, zero-shot | 35.31 | 57.86 | reverse direction surgery check |

Sizes measured from the q8 exports before gzip:

| Model | q8 ONNX | gzip estimate |
|---|---:|---:|
| current 48k decoder4 | 111.6 MB | 79.4 MB |
| v2 32k decoder2 | 78.1 MB | ~56.2 MB |
| v2 32k decoder3 | ~80 MB | ~59.6 MB |

Node/WASM measurements are sensitive to CPU load; compare only measurements taken in the same session. In the first direct comparison, decoder2 was about 18% faster than the current 48k artifact. Final accepted numbers must come from the trained final artifacts, not uninitialized exports.
