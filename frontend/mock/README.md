# Mock Validation Server

A local Flask mock backend for testing the BibTeX Reference Validator frontend without running the full validation service.

## Setup & Run

From `frontend/mock/`:

```bash
python -m venv .venv
source .venv/bin/activate      # Windows (PowerShell): .venv\Scripts\Activate.ps1
pip install -r requirements.txt
flask --app mock_server run --port 8000 --debug
```

*(Alternatively, run `python mock_server.py` directly after activating `.venv`.)*

The server listens on `http://127.0.0.1:8000` (matching the default `API_BASE_URL` in `frontend/config.js`), logs incoming requests to the terminal, and exposes `POST /api/validate`.

## Testing Edge Cases

Include either keyword anywhere in the submitted BibTeX input to trigger special responses:

- `trigger_empty` — Returns `{ "results": [] }` to test the empty-results state.
- `trigger_error` — Returns HTTP `500` with a JSON `detail` error message.

## Stopping

Press `Ctrl+C` to stop the server, then run `deactivate` to exit the virtual environment.