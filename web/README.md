# Translation website

Run `npm ci`, then `npm run dev`. Build and verify with `npm run build && npm test` (install Playwright Chromium if needed).

- `src/App.vue` wires together the page and shared navigation.
- `src/features/landing/` owns the opening and the scroll example.
- `src/features/translator/` owns the playground and lazy model worker.
- `src/features/benchmarks/` reads the versioned benchmark artifact in the repository.
- `src/locales/` contains the English and Spanish UI copy.
- `src/styles/` contains shared styles.
- `tests/browser/` contains browser acceptance tests and optional real-model smokes.
- `scripts/benchmarks/` contains opt-in quality and speed measurement scripts.
- `public/` holds static runtime assets; don't commit full translation model weights (the small detector weights are intentional).

See [browser runtime notes](../docs/web-runtime.md) for model variants and local inference.

## Margen

The page borrows the layout of a bilingual book: an editable parallel-text spread as the opening, a fold-out margin note, and a model index appendix. The first spread shows an illustrative pair without filling the input. The optional mode selector separates settings from translation direction and interface language. No model files are requested until submission. Both themes keep the same reading order. Reduced-motion users see the full example without animated proof marks.

## Scroll animation

The landing uses original markup and a small scroll timeline generated using [Cinetic Studio](https://github.com/Leonxlnx/cinetic), MIT, revision `ba59853731b5c1a8053fcdc979120f62921ce040`. Its `motion.sweep` sets the timing of the source, transfer and result phases. The site only ships the generated keyframes; the Cinetic code, media and Python are not browser dependencies.

To regenerate: install NumPy into a Python virtual environment, check out the above revision into a separate directory, then run `python scripts/motion/build-timeline.py /path/to/cinetic` from `web/`.

Language checks use small local A1 weights loaded on the first Translate action. The optional hint waits only briefly before translation proceeds, can abstain, and never changes direction without user confirmation. Detection does not send input anywhere and is separate from the Small v67 translation worker.
