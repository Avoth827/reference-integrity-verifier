def get_author_surnames(author_data):
    surnames = set()

    if isinstance(author_data, str):
        authors = author_data.split(" and ")

        for author in authors:
            author = author.strip()

            if "," in author:
                surname = author.split(",")[0].strip()
            else:
                surname = author.split()[-1] if author else ""

            if surname:
                surnames.add(surname.lower())

    elif isinstance(author_data, list):
        for author in author_data:
            if isinstance(author, dict):
                surname = author.get("family", "")
            else:
                parts = str(author).split()
                surname = parts[-1] if parts else ""

            if surname:
                surnames.add(surname.lower())

    return surnames


def compare_metadata(original, retrieved):
    if not retrieved:
        return {
            "status": "Not Found",
            "suggestions": {}
        }

    important_fields = ["title", "author", "year"]

    missing_fields = [
        field for field in important_fields
        if not original.get(field)
    ]

    if missing_fields:
        return {
            "status": "Incomplete",
            "missing_fields": missing_fields,
            "suggestions": retrieved
        }

    mismatches = []

    original_title = str(original.get("title", "")).strip().lower()
    retrieved_title = str(retrieved.get("title", "")).strip().lower()

    if original_title != retrieved_title:
        mismatches.append("title")

    original_authors = get_author_surnames(original.get("author"))
    retrieved_authors = get_author_surnames(retrieved.get("author"))

    if not original_authors.issubset(retrieved_authors):
        mismatches.append("author")

    original_year = str(original.get("year", ""))
    retrieved_year = str(retrieved.get("year", ""))

    if original_year != retrieved_year:
        mismatches.append("year")

    if mismatches:
        return {
            "status": "Possible Match",
            "mismatched_fields": mismatches,
            "suggestions": retrieved
        }

    return {
        "status": "Verified",
        "suggestions": {}
    }
