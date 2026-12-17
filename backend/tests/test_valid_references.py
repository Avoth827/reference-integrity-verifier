import pytest
from io import BytesIO
from app import create_app
from unittest.mock import patch



def test_health():
    app = create_app()
    client = app.test_client()

    response = client.get("/api")

    assert response.status_code == 200
    assert response.json == {
        "message": "Reference Integrity Verifier API is running",
    }


def test_validate_valid_reference():
    app = create_app()
    client = app.test_client()

    bibtex = """
    @article{turing1950,
        author  = {Turing, Alan M.},
        title   = {Computing Machinery and Intelligence},
        journal = {Mind},
        year    = {1950}
    }
    """

    with patch("app.routes.search_by_keywords") as mock_search:
        mock_search.return_value = {
            "author": "Turing, Alan M.",
            "title": "Computing Machinery and Intelligence",
            "year": "1950"
        }


        response = client.post("/api/validate", json={"bibtex": bibtex})

    assert response.status_code == 200

    data = response.get_json()

    assert data["total_references"] == 1
    assert len(data["results"]) == 1
    assert data["results"][0]["title"] == "Computing Machinery and Intelligence"
    assert data["results"][0]["status"] == "correct"


def test_validate_uploaded_bibtex_file():
    app = create_app()
    client = app.test_client()

    bibtex = """
    @article{turing1950,
        author  = {Turing, Alan M.},
        title   = {Computing Machinery and Intelligence},
        journal = {Mind},
        year    = {1950}
    }
    """

    with patch("app.routes.search_by_keywords") as mock_search:
        mock_search.return_value = {
            "author": "Turing, Alan M.",
            "title": "Computing Machinery and Intelligence",
            "year": "1950"
        }


        response = client.post(
            "/api/validate",
            data={
                "file": (
                BytesIO(bibtex.encode("utf-8")),
                "references.bib",
                "application/octet-stream"

                )
            }
        )


    assert response.status_code == 200

    data = response.get_json()

    assert data["total_references"] == 1
    assert len(data["results"]) == 1
    assert data["results"][0]["title"] == "Computing Machinery and Intelligence"
    assert data["results"][0]["status"] == "correct"



def test_validate_invalid_utf8_file():
    app = create_app()
    client = app.test_client()

    response = client.post(
        "/api/validate",
        data={
            "file": (
                BytesIO(b"\xff\xfe\xfa"),
                "invalid.bib",
                "application/octet-stream"
            )
        }
    )

    assert response.status_code == 400

    assert response.get_json() == {
        "detail": "Uploaded file must use UTF-8 encoding"
    }


def test_validate_empty_bibtex():
    app = create_app()
    client = app.test_client()

    response = client.post(
        "/api/validate",
        json={"bibtex": ""}
    )

    assert response.status_code == 400
    assert response.get_json() == {
        "detail": "No BibTeX content provided"
    }


def test_validate_no_valid_references():
    app = create_app()
    client = app.test_client()

    with patch("app.routes.parse_bibtex") as mock_parser:
        mock_parser.return_value = []

        response = client.post(
            "/api/validate",
            json={"bibtex": "some invalid bibtex content"}
        )

    assert response.status_code == 400
    assert response.get_json() == {
        "detail": "No valid BibTex references found"
    }


def test_validate_reference_with_doi():
    app = create_app()
    client = app.test_client()

    bibtex = """
    @article{turing1950,
        author = {Turing, Alan M.},
        title = {Computing Machinery and Intelligence},
        journal = {Mind},
        year = {1950},
        doi = {10.1093/mind/LIX.236.433}
    }
    """

    with patch("app.routes.check_doi") as mock_doi:
        mock_doi.return_value = {
            "author": "Turing, Alan M.",
            "title": "Computing Machinery and Intelligence",
            "year": "1950"
        }

        response = client.post(
            "/api/validate",
            json={"bibtex": bibtex}
        )

    assert response.status_code == 200
    assert response.get_json()["results"][0]["status"] == "correct"


def test_validate_reference_with_url_scraper():
    app = create_app()
    client = app.test_client()

    bibtex = """
    @article{turing1950,
        author = {Turing, Alan M.},
        title = {Computing Machinery and Intelligence},
        journal = {Mind},
        year = {1950},
        url = {https://example.com}
    }
    """

    with patch("app.routes.scrape_url") as mock_url_scraper:
        mock_url_scraper.return_value = {
            "author": "Turing, Alan M.",
            "title": "Computing Machinery and Intelligence",
            "year": "1950"
        }

        response = client.post(
            "/api/validate",
            json={"bibtex": bibtex}
        )

    assert response.status_code == 200
    assert response.get_json()["results"][0]["status"] == "correct"



def test_validate_multiple_valid_reference():
    app = create_app()
    client = app.test_client()

    bibtex = """
    @article{turing1950,
        author  = {Turing, Alan M.},
        title   = {Computing Machinery and Intelligence},
        journal = {Mind},
        year    = {1950}
    }


    @book{knuth1984texbook,
        author    = {Knuth, Donald E.},
        title     = {The Textbook},
        publisher = {Addison-Wesley},
        year      = {1984}
     }


    """

    with patch("app.routes.search_by_keywords") as mock_search:
        mock_search.side_effect = [
            {
                "author": "Turing, Alan M.",
                "title": "Computing Machinery and Intelligence",
                "year": "1950"
            },

            {
                "author": "Knuth, Donald E.",
                "title": "The Textbook",
                "year": "1984"
            }
        ]


        response = client.post("/api/validate", json={"bibtex": bibtex})

    assert response.status_code == 200

    data = response.get_json()

    assert data["total_references"] == 2
    assert len(data["results"]) == 2
    assert data["results"][0]["title"] == "Computing Machinery and Intelligence"
    assert data["results"][0]["status"] == "correct"
    assert data["results"][1]["title"] == "The Textbook"
    assert data["results"][1]["status"] == "correct"

# Tests for integration

def test_validate_possible_match_reference():
    app = create_app()
    client = app.test_client()

    bibtex = """
    @article{turing1950, 
        author = {Turing, Alan M.},
        title = {Computing Machinery and Intelligience},
        journal = {Mind},
        year = {1950}
    }
    """

    # retrieved year is different
    with patch("app.routes.search_by_keywords") as mock_search:
        mock_search.return_value = {
            "author" : "Turing, Alan M.",
            "title": "Computing Machinery and Intelligience",
            "year": "1951"
        }    

        response = client.post("/api/validate", json={"bibtex": bibtex})

    assert response.status_code == 200

    data = response.get_json()

    assert data["results"][0]["status"] == "possible_match"
    assert data["results"][0]["mismatched_fields"] == ["year"]

def test_validate_missing_info_reference():
    app = create_app()
    client = app.test_client()

    # article with no journal
    bibtex = """
    @article{turing1950,
            author  = {Turing, Alan M.},
            title   = {Computing Machinery and Intelligence},
            year    = {1950}
    }
    """

    with patch("app.routes.search_by_keywords") as mock_search:
        mock_search.return_value  = {
            "author": "Turing, Alan M.",
            "title": "Computing Machinery and Intelligience",
            "year": "1950"
        }

        response = client.post("/api/validate", json={"bibtex": bibtex})

    assert response.status_code == 200

    data = response.get_json()

    assert data["results"][0]["status"] == "missing_info"
    assert data["results"][0]["missing_fields"] == ["journal"]

def test_validate_not_found_references():
    app = create_app()
    client = app.test_client()

    bibtex = """
    @article{turing1950,
            author  = {Turing, Alan M.},
            title   = {Computing Machinery and Intelligence},
            journal = {Mind},
            year    = {1950}
    }
    """

    # nothing found online
    with patch("app.routes.search_by_keywords") as mock_search:
        mock_search.return_value  = None
        response = client.post("/api/validate", json={"bibtex": bibtex})

    assert response.status_code == 200

    data = response.get_json()

    assert data["results"][0]["status"] == "not_found"
    assert data["results"][0]["suggestions"] == "No suggestions available"
