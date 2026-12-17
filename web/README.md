# Translation website

Run `npm ci`, then `npm run dev`. Build and verify with `npm run build && npm test` (install Playwright Chromium if needed).

- `src/App.vue` wires together the page and shared navigation.
- `src/features/translator/` owns the playground and lazy model worker.
- `src/features/benchmarks/` reads the versioned benchmark artifact in the repository.
- `src/locales/` contains the English and Spanish UI copy.
- `src/styles/` contains shared styles.
- `tests/browser/` contains browser acceptance tests and optional real-model smokes.
- `scripts/benchmarks/` contains opt-in quality and speed measurement scripts.
- `public/` holds static runtime assets; don't commit model weights.

See [browser runtime notes](../docs/web-runtime.md) for model variants and local inference.
