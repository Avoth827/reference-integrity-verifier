import requests
from bs4 import BeautifulSoup


def scrape_url(url):
    if not url:
        return None

    try:
        response = requests.get(
            url,
            timeout=10,
            headers={"User-Agent": "ReferenceIntegrityVerifier/1.0"}
        )

        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        title = soup.title.get_text(strip=True) if soup.title else ""

        metadata = {}

        for tag in soup.find_all("meta"):
            name = tag.get("name") or tag.get("property")
            content = tag.get("content")

            if name and content:
                metadata[name.lower()] = content

        title = (
            metadata.get("citation_title")
            or metadata.get("og:title")
            or (soup.title.get_text(strip=True) if soup.title else "")
        )


        author = (
            metadata.get("citation_author")
            or metadata.get("author", "")
        )


        publication_date = (
            metadata.get("citation_publication_date")
            or metadata.get("article:published_time", "")
        )

        year = publication_date[:4] if publication_date else ''

        return {
            "title": title,
            "author": author,
            "year": year,
            "description": metadata.get("description", ""),
            "url": url
        }

    except (requests.RequestException, ValueError):
        return None
