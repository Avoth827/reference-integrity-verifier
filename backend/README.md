# Backend 


 **Overview**
 
The backend of the Reference Integrity Verifier is built using Python and Flask. It provides API endpoint `POST` to process BibTeX references, retrieve metadata and compare reference information.


**Setup**

Create and activate a virtual environment:

`python -m venv .venv`

`source .venv/bin/activate`

Install dependencies:

`pip install -r requirements.txt`

Run the Backend

`python3 run.py`

The backend runs at http://127.0.0.1:5000.


**How It Works**

Receive Input: Accepts .bib file from the frontend

Parse References: Extracts reference information such as author, title, year, DOI and URL.

Retrieve Metadata: Uses DOI lookup, URL scraping or keyword search to find reference information.

Compare Metadata: Compares the original reference with retrieved information.

Return Results: Sends verification results back to the frontend through the API.


**Run Tests**

python -m pytest tests/ -v
