from unittest.mock import MagicMock, patch

import pytest
import requests

from app.services.url_scraper import scrape_url


URL = "https://example.com/article"


def make_response(html, status_code=200):
    response = MagicMock()
    response.text = html
    response.status_code = status_code

    if status_code >= 400:
        response.raise_for_status.side_effect = requests.HTTPError(f"{status_code} Error")
    else:
        response.raise_for_status.return_value = None

    return response


def scrape_with_html(html, status_code=200):
    with patch("app.services.url_scraper.requests.get") as mock_get:
        mock_get.return_value = make_response(html, status_code)
        result = scrape_url(URL)
    return result, mock_get


# ---------- empty input ----------

@pytest.mark.parametrize("url", [None, ""])
def test_empty_url_returns_none_without_request(url):
    with patch("app.services.url_scraper.requests.get") as mock_get:
        assert scrape_url(url) is None
        mock_get.assert_not_called()


# ---------- request behaviour ----------

def test_request_uses_timeout_and_user_agent():
    _, mock_get = scrape_with_html("<html><head><title>T</title></head></html>")

    mock_get.assert_called_once()
    args, kwargs = mock_get.call_args
    assert args[0] == URL
    assert kwargs["timeout"] == 10
    assert kwargs["headers"]["User-Agent"] == "ReferenceIntegrityVerifier/1.0"


# ---------- metadata extraction ----------

def test_extracts_citation_meta_tags():
    html = """
    <html><head>
        <title>Page Title | Publisher</title>
        <meta name="citation_title" content="Computing Machinery and Intelligence">
        <meta name="citation_author" content="Turing, Alan M.">
        <meta name="citation_publication_date" content="1950/10/01">
        <meta name="description" content="A classic paper.">
    </head></html>
    """
    result, _ = scrape_with_html(html)

    assert result == {
        "title": "Computing Machinery and Intelligence",
        "author": "Turing, Alan M.",
        "year": "1950",
        "description": "A classic paper.",
        "url": URL,
    }


def test_falls_back_to_open_graph_tags():
    html = """
    <html><head>
        <title>Fallback Title</title>
        <meta property="og:title" content="OG Title">
        <meta name="author" content="Jane Smith">
        <meta property="article:published_time" content="2021-03-04T10:00:00Z">
    </head></html>
    """
    result, _ = scrape_with_html(html)

    assert result["title"] == "OG Title"
    assert result["author"] == "Jane Smith"
    assert result["year"] == "2021"


def test_citation_title_takes_priority_over_og_title():
    html = """
    <html><head>
        <meta property="og:title" content="OG Title">
        <meta name="citation_title" content="Citation Title">
    </head></html>
    """
    result, _ = scrape_with_html(html)

    assert result["title"] == "Citation Title"


def test_falls_back_to_html_title_tag():
    html = "<html><head><title>  Plain Title  </title></head></html>"
    result, _ = scrape_with_html(html)

    assert result["title"] == "Plain Title"


def test_page_with_no_metadata_returns_empty_fields():
    result, _ = scrape_with_html("<html><body><p>nothing here</p></body></html>")

    assert result == {
        "title": "",
        "author": "",
        "year": "",
        "description": "",
        "url": URL,
    }


def test_meta_names_are_case_insensitive():
    html = '<html><head><meta name="Citation_Title" content="Mixed Case"></head></html>'
    result, _ = scrape_with_html(html)

    assert result["title"] == "Mixed Case"


def test_meta_tags_without_content_are_ignored():
    html = """
    <html><head>
        <title>HTML Title</title>
        <meta name="citation_title">
        <meta name="citation_title" content="">
    </head></html>
    """
    result, _ = scrape_with_html(html)

    assert result["title"] == "HTML Title"


# ---------- error handling ----------

@pytest.mark.parametrize("status_code", [404, 500])
def test_http_error_returns_none(status_code):
    result, _ = scrape_with_html("<html></html>", status_code=status_code)

    assert result is None


@pytest.mark.parametrize("exc", [
    requests.Timeout("timed out"),
    requests.ConnectionError("no connection"),
    requests.TooManyRedirects("loop"),
])
def test_network_errors_return_none(exc):
    with patch("app.services.url_scraper.requests.get", side_effect=exc):
        assert scrape_url(URL) is None


# ---------- known gaps (documented, not yet fixed) ----------

@pytest.mark.xfail(reason="Multiple citation_author tags overwrite each other; only the last author is kept", strict=True)
def test_multiple_citation_authors_are_all_kept():
    html = """
    <html><head>
        <meta name="citation_author" content="Smith, John">
        <meta name="citation_author" content="Doe, Jane">
    </head></html>
    """
    result, _ = scrape_with_html(html)

    assert "Smith" in str(result["author"])
    assert "Doe" in str(result["author"])


@pytest.mark.xfail(reason="Year is taken as the first 4 characters, so non-ISO dates give a wrong year", strict=True)
def test_year_extracted_from_non_iso_date():
    html = '<html><head><meta name="citation_publication_date" content="10/01/1950"></head></html>'
    result, _ = scrape_with_html(html)

    assert result["year"] == "1950"
