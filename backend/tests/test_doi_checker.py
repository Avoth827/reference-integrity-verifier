from unittest.mock import MagicMock, patch

import pytest
import requests

from app.services.doi_checker import check_doi
from app.services.metadata_comparison import compare_metadata


DOI = "10.1093/mind/LIX.236.433"
CROSSREF_URL = f"https://api.crossref.org/works/{DOI}"


def crossref_message(**overrides):
    message = {
        "title": ["Computing Machinery and Intelligence"],
        "author": [{"given": "Alan M.", "family": "Turing"}],
        "published": {"date-parts": [[1950, 10, 1]]},
        "DOI": DOI,
        "URL": f"https://doi.org/{DOI}",
    }
    message.update(overrides)
    return message


def make_response(json_body=None, status_code=200, json_error=None):
    response = MagicMock()
    response.status_code = status_code

    if status_code >= 400:
        response.raise_for_status.side_effect = requests.HTTPError(f"{status_code} Error")
    else:
        response.raise_for_status.return_value = None

    if json_error:
        response.json.side_effect = json_error
    else:
        response.json.return_value = json_body

    return response


def check_with_response(response, doi=DOI):
    with patch("app.services.doi_checker.requests.get") as mock_get:
        mock_get.return_value = response
        result = check_doi(doi)
    return result, mock_get


# ---------- empty input ----------

@pytest.mark.parametrize("doi", [None, ""])
def test_empty_doi_returns_none_without_request(doi):
    with patch("app.services.doi_checker.requests.get") as mock_get:
        assert check_doi(doi) is None
        mock_get.assert_not_called()


# ---------- DOI normalisation / request ----------

@pytest.mark.parametrize("raw_doi", [
    DOI,
    f"https://doi.org/{DOI}",
    f"http://doi.org/{DOI}",
])
def test_doi_prefixes_are_stripped_before_lookup(raw_doi):
    _, mock_get = check_with_response(make_response({"message": crossref_message()}), doi=raw_doi)

    args, kwargs = mock_get.call_args
    assert args[0] == CROSSREF_URL
    assert kwargs["timeout"] == 10


# ---------- successful parsing ----------

def test_parses_crossref_response():
    result, _ = check_with_response(make_response({"message": crossref_message()}))

    assert result == {
        "title": "Computing Machinery and Intelligence",
        "author": [{"given": "Alan M.", "family": "Turing"}],
        "year": 1950,
        "doi": DOI,
        "url": f"https://doi.org/{DOI}",
    }


@pytest.mark.parametrize("date_key", ["published-print", "published-online"])
def test_year_falls_back_to_print_or_online_date(date_key):
    message = crossref_message()
    del message["published"]
    message[date_key] = {"date-parts": [[2019, 5]]}

    result, _ = check_with_response(make_response({"message": message}))

    assert result["year"] == 2019


def test_published_takes_priority_over_print_and_online():
    message = crossref_message(**{
        "published": {"date-parts": [[2020]]},
        "published-print": {"date-parts": [[2021]]},
        "published-online": {"date-parts": [[2019]]},
    })
    result, _ = check_with_response(make_response({"message": message}))

    assert result["year"] == 2020


def test_missing_dates_give_none_year():
    message = crossref_message()
    del message["published"]

    result, _ = check_with_response(make_response({"message": message}))

    assert result["year"] is None


def test_missing_optional_fields_use_defaults():
    result, _ = check_with_response(make_response({"message": {}}))

    assert result == {"title": "", "author": [], "year": None, "doi": "", "url": ""}


# ---------- error handling ----------

@pytest.mark.parametrize("status_code", [404, 500])
def test_http_error_returns_none(status_code):
    result, _ = check_with_response(make_response(status_code=status_code))

    assert result is None


@pytest.mark.parametrize("exc", [requests.Timeout("timed out"), requests.ConnectionError("down")])
def test_network_errors_return_none(exc):
    with patch("app.services.doi_checker.requests.get", side_effect=exc):
        assert check_doi(DOI) is None


def test_invalid_json_returns_none():
    result, _ = check_with_response(make_response(json_error=ValueError("bad json")))

    assert result is None


def test_response_without_message_key_returns_none():
    result, _ = check_with_response(make_response({"status": "ok"}))

    assert result is None


# ---------- works with metadata comparison ----------

def test_crossref_result_verifies_matching_reference():
    result, _ = check_with_response(make_response({"message": crossref_message()}))

    reference = {
        "entry_type": "article",
        "title": "Computing Machinery and Intelligence",
        "author": "Turing, Alan M.",
        "journal": "Mind",
        "year": "1950",
        "doi": DOI,
    }

    assert compare_metadata(reference, result)["status"] == "Verified"


def test_crossref_result_flags_wrong_year():
    result, _ = check_with_response(make_response({"message": crossref_message()}))

    reference = {
        "entry_type": "article",
        "title": "Computing Machinery and Intelligence",
        "author": "Turing, Alan M.",
        "journal": "Mind",
        "year": "1951",
        "doi": DOI,
    }

    comparison = compare_metadata(reference, result)
    assert comparison["status"] == "Possible Match"
    assert comparison["mismatched_fields"] == ["year"]


# ---------- known gaps (documented, not yet fixed) ----------

@pytest.mark.xfail(reason="'doi:' and dx.doi.org prefixes and surrounding whitespace are not stripped", strict=True)
@pytest.mark.parametrize("raw_doi", [f"doi:{DOI}", f"https://dx.doi.org/{DOI}", f"  {DOI}  "])
def test_other_doi_formats_are_normalised(raw_doi):
    _, mock_get = check_with_response(make_response({"message": crossref_message()}), doi=raw_doi)

    assert mock_get.call_args[0][0] == CROSSREF_URL


@pytest.mark.xfail(reason="An empty Crossref title list raises IndexError, so the whole result is discarded", strict=True)
def test_empty_title_list_still_returns_metadata():
    result, _ = check_with_response(make_response({"message": crossref_message(title=[])}))

    assert result is not None
    assert result["year"] == 1950
