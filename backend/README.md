# Backend

## Overview

The backend of the Reference Integrity Verifier is built using Python and Flask. It provides a `POST` API endpoint to process BibTeX references, retrieve metadata and compare reference information.

## Backend Structure

```text
backend/
├── app/
│   ├── services/
│   │   ├── bibtex_parser.py
│   │   ├── doi_checker.py
│   │   ├── url_scraper.py
│   │   ├── keyword_search.py
│   │   └── metadata_comparison.py
│   ├── routes.py
│   └── __init__.py
├── tests/
│   ├── test_bibtex_parser.py
│   ├── test_comparison_bibtex_integration.py
│   ├── test_metadata_comparison.py
│   └── test_valid_references.py
├── run.py
└── requirements.txt
```

## Setup

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Run the Backend

```bash
python3 run.py
```

The backend runs at `http://127.0.0.1:5000`.

## API Endpoint

`POST /api/validate`

## Sample BibTeX Input

```bibtex
@article{turing1950,
    author = {Turing, Alan M.},
    title = {Computing Machinery and Intelligence},
    journal = {Mind},
    year = {1950}
}
```

## Test Using curl

```bash
curl -X POST http://127.0.0.1:5000/api/validate \
-H "Content-Type: application/json" \
-d '{"bibtex": "@article{turing1950, author={Turing, Alan M.}, title={Computing Machinery and Intelligence}, journal={Mind}, year={1950}}"}'
```

## How It Works

1. **Receive Input:** Accepts BibTeX entries or a `.bib` file from the frontend.
2. **Parse References:** Extracts reference information such as author, title, year, DOI and URL.
3. **Retrieve Metadata:** Uses DOI lookup, URL scraping, or keyword search to find reference information.
4. **Compare Metadata:** Compares the original reference with retrieved information.
5. **Return Results:** Sends verification results back to the frontend through the API.

## Run Tests

```bash
python -m pytest tests/ -v
```
