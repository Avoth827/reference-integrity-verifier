import requests


def title_similarity(title1, title2):
    words1 = set(title1.lower().split())
    words2 = set(title2.lower().split())

    if not words1 or not words2:
        return 0

    matching_words = words1.intersection(words2)

    return len(matching_words)/ len(words1)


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

        best_work = None 
        best_score = 0

        # compare the title with each search result
        for work in results:
           retrieved_title = work.get("title", "")

           score = title_similarity(title, retrieved_title)

          # extra points when year matches
           if year and str(work.get("publication_year")) == str(year):
               score += 0.2

           if author:
              original_author = author.lower().split(" and ")[0]
              original_surname = original_author.split(",")[0].strip()

              retrieved_authors = []

              for item in work.get("authorships", []):
                  author_info = item.get("author")

                  if author_info:
                      retrieved_authors.append(
                          author_info.get("display_name", "").lower()
                  )

              if any(original_surname in name for name in retrieved_authors):
                  score += 0.2


           if score > best_score:
               best_score = score
               best_work = work


        if not best_work or best_score < 0.6:
           return None

        authors = [
            item["author"]["display_name"]
            for item in best_work.get("authorships", [])
            if item.get("author")
        ]

        return {
            "title": best_work.get("title", ""),
            "author": authors,
            "year": best_work.get("publication_year"),
            "doi": best_work.get("doi", ""),
            "url": best_work.get("id", "")
        }

    except requests.RequestException:
        return None
