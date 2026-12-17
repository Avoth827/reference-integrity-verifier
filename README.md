# Reference-integrity-verifier ![Status: Completed](https://img.shields.io/badge/status-completed-brightgreen)

A web-based tool to validate BibTeX (`.bib`) references, verify citation metadata against external academic sources, and identify missing or incorrect information.

## Overview

Academic bibliographies frequently contain broken links, incorrect DOIs, or incomplete metadata. This tool allows users to paste BibTeX entries or upload `.bib` files, cross-references each entry against external databases, and reports the verification status of every citation.

## Features

* **Web Interface:** Paste BibTeX entries or upload `.bib` files through the browser and view a status breakdown for each entry (`Verified`, `Incomplete`, `Possible Match`, `Not Found`).
* **BibTeX Parsing:** Extracts key fields (`author`, `title`, `year`, `doi`, `url`, etc.) from BibTeX entries.
* **Multi-Source Verification:**
  * **DOI Lookup:** Queries the [Crossref API](https://api.crossref.org/swagger-ui/index.html#/) when a DOI is present.
  * **URL Scraping:** Uses Requests and Beautiful Soup to retrieve and parse metadata from web pages when only a URL is provided.
* **Keyword Search:** Uses [Crossref API](https://api.crossref.org/swagger-ui/index.html#/) to search for publications using available information such as title, author, and year when neither a DOI nor a URL is available.
    
## How It Works

1. **Input:** User pastes BibTeX entries or uploads a `.bib` file via the frontend interface.
2. **Parse & Route:** The backend parses individual entries and routes each one based on available identifiers (`DOI` → `URL` → `Keywords`).
3. **Validate:** Retrieved metadata is compared against the original entry to confirm accuracy and flag missing fields.
4. **Review:** Results are returned to the UI, displaying validation statuses and optional metadata updates.

## Getting Started

The application requires both the backend and frontend to run.

For installation and running instructions, see:
* [Backend Setup](backend/README.md)
* [Frontend Setup](frontend/README.md)

## Sample References

Use the provided sample BibTeX file to test the application:

* [Sample references file](sample_references.bib)

## Documentation

* [Backend Documentation](backend/README.md)
* [Frontend Documentation](frontend/README.md)
* [Design Decisions](docs/design-decisions.md)

## Future Improvements

* **Caching:** Reduce repeated API requests for duplicate DOIs and URLs.
* **Scalability:** Improve handling of larger BibTeX files and concurrent requests.
* **Export:** Further improve the review and export of suggested BibTeX corrections.
