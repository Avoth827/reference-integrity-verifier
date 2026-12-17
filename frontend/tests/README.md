# Frontend tests

Unit tests (Vitest + jsdom) for `api.js` and `ui.js`. Run from the `frontend/` folder:

```bash
npm install
npm test
```

## Contents
- `unit/api.test.js`  api.js in isolation (fetch mocked): request shape, error parsing, timeout
- `unit/ui.test.js`   ui.js against the real index.html loaded into jsdom
- `fixtures.js`       canned API responses