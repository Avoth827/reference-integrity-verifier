import requests


def check_doi(doi):
    if not doi:
        return None

    url = f"https://api.crossref.org/works/{doi}"

    try:
        response = requests.get(url, timeout=10)

        if response.status_code == 200:
            data = response.json()["message"]

            return {
                "title": data.get("title", [""])[0],
                "author": data.get("author", []),
                "year": data.get("published", {}).get(
                    "date-parts", [[None]]
                )[0][0],
                "doi": data.get("DOI", ""),
                "url": data.get("URL", "")
            }

        return None

    except requests.RequestException:
        return None
