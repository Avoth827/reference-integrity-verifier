import requests


def search_by_keywords(title, author=None, year=None):
    if not title:
        return None

    try:
        response = requests.get(
            "https://api.openalex.org/works",
            params={
                "search": title,
                "per-page": 5
            },
            timeout=10
        )

        response.raise_for_status()

        results = response.json().get("results", [])

        if not results:
            return None

        work = results[0]

        authors = [
            item["author"]["display_name"]
            for item in work.get("authorships", [])
        ]

        return {
            "title": work.get("title", ""),
            "author": authors,
            "year": work.get("publication_year"),
            "doi": work.get("doi", ""),
            "url": work.get("id", "")
        }

    except requests.RequestException:
        return None
