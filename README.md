# reference-integrity-verifier ![Status: Work in Progress](https://img.shields.io/badge/status-work%20in%20progress-yellow)
> **Work in Progress:** This project is currently in active planning and early development. Features, architecture, and setup instructions are subject to change.

A web-based tool to validate BibTeX (`.bib`) files, verify citation metadata against external academic APIs, and auto-fill missing fields.

## Overview

Academic bibliographies frequently contain broken links, incorrect DOIs, or incomplete metadata. This tool parses uploaded `.bib` files, cross-references each entry against external databases, and reports the verification status of every citation.

## Features

* **Web Interface:** Upload `.bib` files directly through the browser and view a status breakdown for each entry (`Correct`, `Missing Information`, `Not Found`).
* **BibTeX Parsing:** Extracts key fields (`author`, `title`, `year`, `doi`, `url`, etc.) from uploaded files.
* **Multi-Source Verification:**
  * **DOI Lookup:** Queries the [Crossref API](https://api.crossref.org/swagger-ui/index.html#/) when a DOI is present.
  * **URL Scraping:** Fetches and parses web pages (e.g., via Beautiful Soup) to verify metadata tokens when only a URL is provided.
  * **Keyword Search:** Falls back to title/author keyword searches via external bibliography APIs when neither a DOI nor a URL is available.
* **Auto-Fill & Export *(Planned / Nice-to-Have)*:** Suggests missing fields discovered during verification and allows users to accept updates and download a corrected `.bib` file.

## How It Works

1. **Upload:** User uploads a `.bib` file via the frontend interface.
2. **Parse & Route:** The backend parses individual entries and routes each one based on available identifiers (`DOI` → `URL` → `Keywords`).
3. **Validate:** Retrieved metadata is compared against the original entry to confirm accuracy and flag missing fields.
4. **Review:** Results are returned to the UI, displaying validation statuses and optional metadata updates.

## Open Questions & Scope Considerations (TO DO)

* **External Services:** Determine the exact fallback bibliography APIs (e.g., OpenAlex, Semantic Scholar, DBLP) alongside Crossref.
* **Scale & Concurrency:** Define expected concurrent user load and API rate-limiting strategies (caching, request queuing) for large `.bib` files.
* **Export Workflow:** Finalize how users review and apply suggested field updates before exporting.
