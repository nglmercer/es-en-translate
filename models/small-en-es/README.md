---
language:
- en
- es
license: apache-2.0
pipeline_tag: translation
library_name: transformers
base_model: Helsinki-NLP/opus-mt-en-es
tags:
- translation
- marian
- opus-mt
- spanish
- english
---

# es-en-translate-small-en-es-v67

Marian/OPUS encoder-decoder translation model for en→es, fine-tuned for Spanish-English translation. This is the v67 release of the es-en-translate student family (lengthmix100k + SocialQE).

- Parameters: 77.9M
- Base model: `Helsinki-NLP/opus-mt-en-es`
- Training: Lengthmix (20k original pairs + 5k concatenated 3-5 sentence pairs, 300 steps) followed by social-domain adaptation: monolingual social text translated by hy-mt3-1.8b, permissive comet-qe filtering, mixed with lengthmix data (800 total social adaptation steps for base). Selection for this checkpoint: checkpoint unchanged from v66: the scaled social continuation did not provide a clear improvement and was rejected.
- License: APACHE-2.0. Review the licenses of the underlying OPUS training corpora before redistribution.
- Intended use: Best quality/speed balance for production CPU inference.

## Evaluation

BLEU with the CTranslate2 int8 export, beam 2 (en→es):

- WMT24++ es-MX, 959 sentences, max_len=256: 39.73 BLEU
- FLORES-200 devtest, 1012 sentences: 27.47 BLEU
- OPUS test, 300 sentences: 40.19 BLEU

Measured speed (en→es): 83.54 sentences/s on Tesla T4 (CTranslate2 int8, batch 96); 14.16 sentences/s on Xeon CPU (batch 32, intra_threads 4).

The CTranslate2 int8 export used for deployment benchmarks is in `ctranslate2/small-en-es-int8` in this repository.

## Transformers usage

```python
from transformers import MarianMTModel, MarianTokenizer

name = "melser/es-en-translate-small-en-es-v67"
tokenizer = MarianTokenizer.from_pretrained(name)
model = MarianMTModel.from_pretrained(name)

text = "Hello world. How are you?"
batch = tokenizer([text], return_tensors="pt", padding=True)
generated = model.generate(**batch, num_beams=2, max_new_tokens=128)
print(tokenizer.batch_decode(generated, skip_special_tokens=True)[0])
```

For CTranslate2, use beam size 2 by default; beam size 1 is faster but slightly lower quality.

[Training scripts and evaluation results](https://github.com/nglmercer/es-en-translate) · [Release notes and full metrics](https://github.com/nglmercer/es-en-translate/blob/main/release/README.md)
