import requests


def title_similarity(title1, title2):
    words1 = set(title1.lower().split())
    words2 = set(title2.lower().split())

    if not words1 or not words2:
        return 0

    matching_words = words1.intersection(words2)

    return len(matching_words)/ len(words1)


def get_year(work):
    date_info = (
        work.get("published")
        or work.get("published-print")
        or work.get("published-online")
        or {}
    )

    date_parts = date_info.get("date-parts", [[None]])

    return date_parts[0][0] if date_parts and date_parts[0] else None


def search_by_keywords(title, author=None, year=None):
    if not title:
        return None

    try:
        response = requests.get(
            "https://api.crossref.org/works",
            params={
                "query.bibliographic": title,
                "rows": 5
            },
            timeout=10
        )

        response.raise_for_status()

        results = response.json().get("message", {}).get("items", [])

        if not results:
            return None

        best_work = None 
        best_score = 0

        # compare the title with each search result
        for work in results:
           # crossref gives the title as a list
           titles = work.get("title") or [""]
           retrieved_title = titles[0]

           score = title_similarity(title, retrieved_title)

          # extra points when year matches
           if year and str(get_year(work)) == str(year):
               score += 0.2

           if author:
              original_author = author.lower().split(" and ")[0]
              original_surname = original_author.split(",")[0].strip()

              retrieved_authors = []

              for item in work.get("author", []):
                  retrieved_authors.append(
                      item.get("family", "").lower()
                  )

              if any(original_surname in name for name in retrieved_authors):
                  score += 0.2


           if score > best_score:
               best_score = score
               best_work = work


        if not best_work or best_score < 0.6:
           return None

        best_titles = best_work.get("title") or [""]

        return {
            "title": best_titles[0],
            "author": best_work.get("author", []),
            "year": get_year(best_work),
            "doi": best_work.get("DOI", ""),
            "url": best_work.get("URL", "")
        }

    except requests.RequestException:
        return None
