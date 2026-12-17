# Report

This document describes work done on our project (**reference-integrity-verifier**)

**Ashton:** Worked on the frontend functionality for the project.
- Made 9 functions for the frontend, these handle sending the references to the api, reading the uploaded .bib file and showing the results.
- Added .bib file uploading, the result cards and the filters for correct, missing info and not found.
- Made a mock server and a sample .bib file so the frontend could be tested before the backend was done.

**Alesha:** Worked on the backend functionality for the project.
- Set up the flask backend and the routes for the api.
- Made the 5 services for the backend (8 functions), these were the bibtex parser, doi checker, url scraper, keyword search and metadata comparison.
- Wrote the backend readme on how to set it up and use the api.

**Jindvir:** Worked on the tests for the frontend for the project.
- Made 40 automated tests for the frontend, 11 for the api and 29 for the ui.
- Added test fixtures and a readme on how to run the frontend tests.

**Kieran:** Worked on the integration of the frontend and backend for the project.
- Connected the frontend to the actual backend instead of the mock server.
- Updated the routes, config and requirements so the frontend and backend could talk to each other.

**Rupinder:** Worked on the backend tests for the project.
- Made 29 tests for the backend, 6 for the bibtex parser, 10 for metadata comparison, 4 for the parser and comparison working together and 9 for the api.
- Added entry type validation and some other improvements to the backend.
- Set up the github actions workflow for the backend tests and did the design decisions, architecture diagram and readme.

**Mena:** Worked on the backend tests and integration tests for the project.
- Ran tests of the doi checker, url scraper and keyword search, made 63 unit tests in total (15 for doi checker, 13 for url scraper and 35 for keyword search).
- Switched keyword search from openalex to crossref and updated the tests for it.
- Made 3 integration tests for the possible match, missing info and not found references and changed the routes so the whole app could be tested.
- Set up the github actions workflow so the frontend tests run automatically.
