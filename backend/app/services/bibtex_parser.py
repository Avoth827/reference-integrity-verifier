import bibtexparser


def parse_bibtex(bibtex_content):
    library = bibtexparser.loads(bibtex_content)

    references = []

    for entry in library.entries:
        references.append({
            "key": entry.get("ID", ""),
            "entry_type": entry.get("ENTRYTYPE", "").lower(),
            "title": entry.get("title", ""),
            "author": entry.get("author", ""),
            "year": entry.get("year", ""),
            "journal": entry.get("journal", ""),
            "publisher": entry.get("publisher", ""),
            "booktitle": entry.get("booktitle", ""),
            "volume": entry.get("volume", ""),
            "number": entry.get("number", ""),
            "pages": entry.get("pages", ""),
            "month": entry.get("month", ""),
            "institution": entry.get("institution", ""),
            "doi": entry.get("doi", ""),
            "url": entry.get("url", ""),
            "status": "Pending"
        })

    return references
