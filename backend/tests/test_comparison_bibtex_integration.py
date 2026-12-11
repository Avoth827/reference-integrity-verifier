from app.services.bibtex_parser import parse_bibtex
from app.services.metadata_comparison import compare_metadata


def test_parse_compare_verified_reference():
    bibtex = """
    @article{turing1950computing,
    author  = {Turing, Alan M.},
    title   = {Computing Machinery and Intelligence},
    journal = {Mind},
    year    = {1950}

    } """

    parsed = parse_bibtex(bibtex)


    retrieved = {
        "author": "Turing, Alan M.",
        "title": "Computing Machinery and Intelligence",
        "year": "1950"
    }

    result = compare_metadata(parsed[0], retrieved)

    assert len(parsed) == 1
    assert result["status"] == "Verified"


import pytest


from app.services.bibtex_parser import parse_bibtex
from app.services.metadata_comparison import compare_metadata


def test_parse_compare_not_found_reference():
    bibtex = """
    @article{turing1950computing,
    author  = {Turing, Alan M.},
    title   = {Computing Machinery and Intelligence},
    journal = {Mind},
    year    = {1950}

    } """

    parsed = parse_bibtex(bibtex)


    retrieved = None

    result = compare_metadata(parsed[0], retrieved)

    assert len(parsed) == 1
    assert result["status"] == "Not Found"


def test_parse_compare_mismatch_reference():
    bibtex = """
    @article{turing1950computing,
    author  = {Turing, Alan M.},
    title   = {Computing Machinery and Intelligence},
    journal = {Mind},
    year    = {1950}

    } """

    parsed = parse_bibtex(bibtex)


    retrieved = {
        "author": "Turing, Alan M.",
        "title": "Computing Machine and Intelligence",
        "year": "1900"
    }

    result = compare_metadata(parsed[0], retrieved)

    assert len(parsed) == 1
    assert result["status"] == "Possible Match"
    assert set(result["mismatched_fields"]) == {"title", "year"}


def test_parse_compare_multiple_reference():
    bibtex = """
    @article{turing1950computing,
    author  = {Turing, Alan M.},
    title   = {Computing Machinery and Intelligence},
    journal = {Mind},
    year    = {1950}

    }

    @book{knuth1984texbook,
    author    = {Knuth, Donald E.},
    title     = {The Art of Computer Programming},
    publisher = {Addison-Wesley},
    year      = {1984}

    } """

    parsed = parse_bibtex(bibtex)


    retrieved_article = {
        "author": "Turing, Alan M.",
        "title": "Computing Machinery and Intelligence",
        "year": "1950"
    }

    retrieved_book = {
        "author": "Knuth, Donald E.",
        "title": "The Textbook",
        "year": "1984"
    }

    article_result = compare_metadata(parsed[0], retrieved_article)
    book_result = compare_metadata(parsed[1], retrieved_book)

    assert len(parsed) == 2
    assert article_result["status"] == "Verified"
    assert book_result["status"] == "Possible Match"
    assert set(book_result["mismatched_fields"]) == {"title"}
