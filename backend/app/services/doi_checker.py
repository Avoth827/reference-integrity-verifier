import requests


def check_doi(doi):
    if not doi:
        return None

    if doi.startswith("https://doi.org/"):
        doi = doi.replace("https://doi.org/", "", 1)
    elif doi.startswith("http://doi.org/"):
        doi = doi.replace("http://doi.org/", "", 1) 

    url = f"https://api.crossref.org/works/{doi}"

    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()

        data = response.json()["message"]

        data_info = (
            data.get("published")
            or data.get("published-print")
            or data.get("published-online")
            or {}
        )


        date_parts = data_info.get("date-parts", [[None]])
        year = date_parts[0][0] if date_parts and date_parts[0] else None



        return {
            "title": data.get("title", [""])[0],
            "author": data.get("author", []),
            "year": year,
            "doi": data.get("DOI", ""),
            "url": data.get("URL", "")
        }


    except (requests.RequestException, ValueError, KeyError, IndexError):
        return None

