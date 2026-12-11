import pytest

from app.services.metadata_comparison import get_author_surnames, compare_metadata


def test_get_author_surnames_bibtex_format():
    authors = "Smith, John and Brown, Sarah"

    result = get_author_surnames(authors)

    assert result == {"smith", "brown"}


def test_get_author_surnames_normal_names():
    authors = "John Smith and Sarah Brown"

    result = get_author_surnames(authors)

    assert result == {"smith", "brown"}


def test_get_author_surnames_empty():
    result = get_author_surnames("")

    assert result == set()


def test_get_author_surnames_list():
    authors = [
        {"family": "Smith"},
        {"family": "Brown"}
    ]

    result = get_author_surnames(authors)

    assert result == {"smith", "brown"}


@pytest.mark.parametrize("entry_type, missing_field", [
    ("article", "journal"),
    ("book", "publisher"),
    ("inproceedings", "booktitle"),
    ("online", "url"),
    ("report", "institution")
])

def test_missing_required_field(entry_type, missing_field):
    original = {
        "entry_type": entry_type,
        "title": "Example Publication",
        "author": "Smith, John",
        "journal": "Example Journal",
        "publisher": "Example Publisher",
        "booktitle": "Example Conference",
        "url": "https://example.com",
        "institution": "Example Institution",
        "year": "2025"
    }

    original[missing_field] = ""

    retrieved = {
        "title": "Example Publication",
        "author": [{"family": "Smith"}],
        "year": "2025"
    }

    result = compare_metadata(original, retrieved)

    assert result["status"] == "Incomplete"
    assert missing_field in result["missing_fields"]


def test_compare_metadata_verified():
    original = {
        "entry_type": "article",
        "title": "Example Publication",
        "author": "Smith, John",
        "journal": "Example Journal",
        "year": "2025"
    }

    retrieved = {
        "title": "Example Publication",
        "author": [{"family": "Smith"}],
        "year": "2025"
    }

    result = compare_metadata(original, retrieved)
    assert result["status"] == "Verified"



def test_compare_metadata_title_mismatch():
    original = {
        "entry_type": "article",
        "title": "Example Publication",
        "author": "Smith, John",
        "journal": "Example Journal",
        "year": "2025"
    }

    retrieved = {
        "title": "Different Publication",
        "author": [{"family": "Smith"}],
        "year": "2025"
    }

    result = compare_metadata(original, retrieved)

    assert result["status"] == "Possible Match"
    assert "title" in result["mismatched_fields"]


def test_compare_metadata_author_mismatch():
    original = {
        "entry_type": "article",
        "title": "Example Publication",
        "author": "Smith, John",
        "journal": "Example Journal",
        "year": "2025"
    }

    retrieved = {
        "title": "Example Publication",
        "author": [{"family": "Brown"}],
        "year": "2025"
    }

    result = compare_metadata(original, retrieved)

    assert result["status"] == "Possible Match"
    assert "author" in result["mismatched_fields"]



def test_compare_metadata_year_mismatch():
    original = {
        "entry_type": "article",
        "title": "Example Publication",
        "author": "Smith, John",
        "journal": "Example Journal",
        "year": "2025"
    }

    retrieved = {
        "title": "Example Publication",
        "author": [{"family": "Smith"}],
        "year": "2024"
    }

    result = compare_metadata(original, retrieved)

    assert result["status"] == "Possible Match"
    assert "year" in result["mismatched_fields"]


def test_compare_metadata_not_found():
    original = {
        "entry_type": "article",
        "title": "Example Publication"
    }

    retrieved = None

    result = compare_metadata(original, retrieved)

    assert result["status"] == "Not Found"
    assert result["suggestions"] == "No suggestions available"


