Backend — Reference Integrity Verifier
Overview
The backend is a Flask-based API that parses BibTeX references and validates their bibliographic metadata using external sources.
Technology Stack
* Python 3.12.10
* Flask 3.1.3
* Werkzeug 3.1.9
* Requests
* BeautifulSoup
* Crossref API
* OpenAlex API
Project Structure
backend/
├── app/
│   ├── __init__.py
│   ├── routes.py
│   └── services/
│       ├── bibtex_parser.py
│       ├── doi_checker.py
│       ├── keyword_search.py
│       ├── url_scraper.py
│       └── metadata_comparison.py
├── requirements.txt
├── run.py
└── README.md
Features
* Parses BibTeX references.
* Checks publication metadata using Crossref when a DOI is available.
* Retrieves webpage metadata when a URL is available.
* Searches for publications using OpenAlex when DOI and URL information are unavailable.
* Compares original reference information with retrieved metadata.
* Identifies missing information and metadata mismatches.
* Provides suggested corrections when available.
API Endpoint
POST /api/validate
Request body:
{
  "bibtex": "@article{test2020, title={Example}, author={Smith, John}, year={2020}}"
}
The response contains validation results, including citation keys, metadata, status, and suggested corrections.
Setup Instructions
1. Create and activate a Python virtual environment.
2. Install dependencies:
pip install -r requirements.txt
3. Start the backend:
python run.py
The development server runs at:
http://127.0.0.1:5000/