# BibTeX Reference Validator — Frontend

A zero-build, vanilla HTML/CSS/JavaScript web interface for validating BibTeX references against a backend API. Users can paste BibTeX directly, upload a `.bib` file, or drag and drop a file to inspect verification status, missing fields, and suggested corrections.

## Frontend Structure

```text
frontend/
├── index.html   # Main page layout and result card <template>
├── style.css    # Layout styling, status badges, and drop-zone states
├── config.js    # Environment configuration (API base URL and timeout)
├── app.js       # Entry point: form handling, .bib file validation, drag-and-drop
├── api.js       # Backend API client (fetch wrapper, timeout, error parsing)
├── ui.js        # DOM rendering for loading, error, empty, and card states
└── sample.bib   # Sample BibTeX entries for quick testing
```

## Prerequisites

- **Python 3** (or any static HTTP server) to serve the frontend locally
- A running BibTeX validation backend reachable at the URL configured in `config.js`

## Quick Start

### 1. Configure the Backend Connection

Open `config.js` and set `API_BASE_URL` to your validation backend (defaults to `http://127.0.0.1:8000`):

```javascript
export const CONFIG = Object.freeze({
    API_BASE_URL: 'http://127.0.0.1:8000',
    API_ENDPOINT: '/api/v1/validate',
    REQUEST_TIMEOUT_MS: 15000,
    MAX_FILE_BYTES: 2 * 1024 * 1024, //2MB 
});
```

### 2. Serve the Frontend

From the project frontend directory, start a local HTTP server on port `5500`:

```bash
python3 -m http.server 5500
```

> **Note:** Do not open `index.html` directly via `file://`. The app uses native ES modules (`type="module"`) and `fetch()`, which require an HTTP server.

### 3. Open the App

Visit `http://localhost:5500` (or `http://127.0.0.1:5500`) in your browser.

---

## How to Use

1. **Provide BibTeX Input** using any of three methods:
   - **Paste** one or more BibTeX entries directly into the text editor.
   - **Upload** a `.bib` file using the file picker.
   - **Drag and drop** a `.bib` file onto the left input panel.
2. **Click Verify** to submit the entries to the backend.
3. **Review Results** in the right panel:
   - Displays the citation key, title, author, year, and status badge for each entry.
   - Links to the entry's `url` (or falls back to `https://doi.org/<doi>` when a DOI is provided).
   - Lists any `missing_fields` when present.
   - Provides an expandable BibTeX block showing `suggested_bibtex` when available, or `raw_bibtex` otherwise.

### Client-Side File Constraints

Uploaded or dropped files are validated in the browser before loading into the editor:
- File extension must be `.bib`
- File must be non-empty plain text (binary files are rejected)
- Maximum file size: **2 MB**

---

## Expected Backend API Contract

The frontend sends a `POST` request to `${CONFIG.API_BASE_URL}${CONFIG.API_ENDPOINT}$`:

**Request (`application/json`):**
```json
{
  "bibtex": "@article{vaswani2017attention, title={Attention Is All You Need}, ...}"
}
```

**Response (`200 OK`):**
`title`, `author`, `year`, `doi`, `url`, `suggested_bibtex`, and `raw_bibtex` can be left blank if missing
```json
{
  "results": [
    {
      "key": "vaswani2017attention",
      "status": "correct",
      "title": "Attention Is All You Need",
      "author": "Vaswani, Ashish et al.",
      "year": "2017",
      "doi": "10.48550/arXiv.1706.03762", //will choose doi over url if doi provided
      "url": "[https://arxiv.org/abs/1706.03762](https://arxiv.org/abs/1706.03762)", //will choose url if doi not provided
      "missing_fields": [],
      "suggested_bibtex": "@inproceedings{...}",
      "raw_bibtex": "@inproceedings{...}"
    }
  ]
}
```

- **Statuses:** Rendered via `data-status` on each result card (e.g., `"correct"`, `"missing_info"`, `"not_found"`).
- **Errors:** Non-2xx responses may return JSON with a `detail` string (or a FastAPI-style array of objects containing `msg` fields), which the UI surfaces directly.
- **CORS:** The backend must allow requests from the frontend's exact origin (scheme, host, and port—e.g., `http://localhost:5500` and `http://127.0.0.1:5500` are treated as separate origins).

