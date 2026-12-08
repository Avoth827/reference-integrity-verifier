import bibtexparser


def parse_bibtex(bibtex_content):
    library = bibtexparser.loads(bibtex_content)

    references = []

    for entry in library.entries:
        references.append({
            "citation_key": entry.get("ID", ""),
            "entry_type": entry.get("ENTRYTYPE", ""),
            "title": entry.get("title", ""),
            "author": entry.get("author", ""),
            "year": entry.get("year", ""),
            "doi": entry.get("doi", ""),
            "url": entry.get("url", ""),
            "status": "Pending"
        })

    return references
