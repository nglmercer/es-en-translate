# Transformers.js conversion helpers

Vendored from Apache-2.0 `huggingface/transformers.js` branch `v3`, with local fixes for fast Marian tokenizers, current `onnxruntime` imports and q4f16 shape inference. Use from the repository root:

```bash
python -m scripts.transformersjs.convert \
  --model_id <local-model-or-hub-id> \
  --task text2text-generation-with-past \
  --output_parent_dir <output-dir> \
  --skip_validation true
```

Quantize the encoder and merged decoder needed by the browser:

```bash
python -m scripts.transformersjs.quantize \
  --input_folder <export>/onnx \
  --output_folder <export>/q8 \
  --modes q8 --per_channel true --reduce_range true
```

For the optional WebGPU artifact, produce q4f16, then repair the fp16 input/output casts and remove duplicated branch initializers:

```bash
python -m scripts.transformersjs.quantize \
  --input_folder <export>/onnx \
  --output_folder <export>/q4tmp \
  --modes q4f16 --block_size 32 --is_symmetric true
python scripts/repair_q4f16_seq2seq.py --input <export>/q4tmp/encoder_model_q4f16.onnx --output encoder_repaired.onnx
python scripts/repair_q4f16_seq2seq.py --input <export>/q4tmp/decoder_model_merged_q4f16.onnx --output decoder_repaired.onnx
python scripts/hoist_duplicate_initializers.py --input decoder_repaired.onnx --output decoder_model_merged_q4f16.onnx
cp encoder_repaired.onnx encoder_model_q4f16.onnx
```

Keep full-precision conversion outputs out of git. Publish only the final quantized ONNX files plus config/tokenizer files.
