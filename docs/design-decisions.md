# Design Decisions

## 1. Backend Architecture

We decided to use a modular monolithic architecture with Flask because this keeps the application simpler to develop, deploy, and test. We separated the parser, verification, and comparison logic into different Python modules while keeping everything within one application.

## 2. External APIs and Metadata Retrieval

We use external services to look up publication information and check whether references are correct.

Our approach depends on what information is available in each reference:

- **DOI:** If a reference has a DOI, we use the Crossref API to look up its publication information.
- **URL:** If a reference has a URL but no DOI, we use Requests and BeautifulSoup to retrieve and parse information from the webpage.
- **Neither DOI nor URL:** If neither is available, we use OpenAlex to search for a matching publication using available information such as the title, author, and year.

This gives us different ways to find a reference depending on the information provided by the user.

## 3. Frontend Technology

We decided to use vanilla HTML, CSS, and modular JavaScript for the frontend instead of using a larger framework.

We separated some of the JavaScript responsibilities into different files:
- `api.js` handles communication with the backend.
- `ui.js` handles displaying information and updating the page.

This keeps the frontend organized without adding unnecessary complexity.

## 4. BibTeX Input

The website supports two ways of providing references:
- Pasting BibTeX directly into a text area.
- Uploading a `.bib` file.

For uploaded files, the frontend reads the file as text using JavaScript's `file.text()`. Both methods send the BibTeX content to the backend in the same JSON format.

We chose this approach because a `.bib` file is essentially a text file, so there is no need for a separate processing method on the backend.

## 5. Frontend and Backend Communication

The frontend communicates with the Flask backend through a POST request to `/api/validate`.

The frontend sends the raw BibTeX content in a JSON object. The backend processes it and returns the validation results.

We chose JSON because it provides a straightforward way for the frontend and backend to exchange information.

## 6. Validation Statuses

We decided to use four statuses to show users the results of reference validation:

- **Verified (`correct`):** A publication was found and its important metadata matches the original reference.
- **Incomplete (`missing_info`):** Important information, such as the author, title, or year, is missing.
- **Possible Match (`possible_match`):** A similar publication was found, but some information does not match or there is not enough information to confirm it.
- **Not Found (`not_found`):** No reliable matching publication was found.

We use separate statuses so users can understand what happened with each reference instead of only seeing whether it passed or failed.

## 7. Displaying Results

We decided to display each reference in its own card instead of using a table.

Each card can show the citation key, title, author, year, validation status, DOI or URL, and any missing fields. Users can also view the original or suggested BibTeX.

We also included status filters so users can filter references by their validation results.

We chose cards because they give us more room to display information about each reference.

## 8. Suggested Corrections

When a publication is found but some information is missing or does not match, the backend can return suggested BibTeX using the metadata retrieved from the external source.

The idea is to help users improve their references rather than only telling them that something is wrong. Users can review the suggested information before making changes to their original references.

## 10. Scalability

We are targeting a small-scale application that supports multiple users and reasonable file-size limits.

We decided not to design the system for large-scale production use because the main goal is to build a working reference validation application for our project.

If the application needed to support many more users, we could consider additional performance improvements and caching.

## 11. Testing

We use pytest to test the backend parser, metadata retrieval services, comparison logic, and API routes.

We also added GitHub Actions to automatically run the backend tests when relevant changes are pushed or pull requests are created.

This helps us catch problems when making changes and ensures that existing functionality continues to work.
