from unittest.mock import MagicMock, patch

import pytest
import requests

from app.services.keyword_search import get_year, search_by_keywords, title_similarity


CROSSREF_URL = "https://api.crossref.org/works"
TITLE = "Computing Machinery and Intelligence"
DOI = "10.1093/mind/LIX.236.433"


def crossref_work(**overrides):
    work = {
        "title": [TITLE],
        "author": [{"given": "Alan M.", "family": "Turing"}],
        "published": {"date-parts": [[1950, 10, 1]]},
        "DOI": DOI,
        "URL": f"https://doi.org/{DOI}",
    }
    work.update(overrides)
    return work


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


def search_with_works(works, title=TITLE, author=None, year=None):
    with patch("app.services.keyword_search.requests.get") as mock_get:
        mock_get.return_value = make_response({"message": {"items": works}})
        result = search_by_keywords(title, author, year)
    return result, mock_get


# ---------- title_similarity ----------

def test_title_similarity_identical_titles():
    assert title_similarity(TITLE, TITLE) == 1


def test_title_similarity_ignores_case():
    assert title_similarity(TITLE, TITLE.upper()) == 1


def test_title_similarity_partial_overlap():
    # 2 of the 4 words in the first title appear in the second
    assert title_similarity("deep learning for vision", "deep learning") == 0.5


def test_title_similarity_no_overlap():
    assert title_similarity("graph theory", "protein folding") == 0


def test_title_similarity_is_relative_to_first_title():
    # extra words in the retrieved title do not lower the score
    assert title_similarity("deep learning", "deep learning for computer vision") == 1
    assert title_similarity("deep learning for computer vision", "deep learning") == 0.4


@pytest.mark.parametrize("title1, title2", [("", TITLE), (TITLE, ""), ("", ""), ("   ", TITLE)])
def test_title_similarity_empty_title_returns_zero(title1, title2):
    assert title_similarity(title1, title2) == 0


# ---------- get_year ----------

def test_get_year_from_published():
    assert get_year({"published": {"date-parts": [[1950, 10, 1]]}}) == 1950


@pytest.mark.parametrize("date_key", ["published-print", "published-online"])
def test_get_year_falls_back_to_print_or_online(date_key):
    assert get_year({date_key: {"date-parts": [[2019]]}}) == 2019


def test_get_year_prefers_published():
    work = {
        "published": {"date-parts": [[2020]]},
        "published-print": {"date-parts": [[2021]]},
    }
    assert get_year(work) == 2020


@pytest.mark.parametrize("work", [{}, {"published": {}}, {"published": {"date-parts": []}}])
def test_get_year_missing_date_returns_none(work):
    assert get_year(work) is None


# ---------- empty input ----------

@pytest.mark.parametrize("title", [None, ""])
def test_empty_title_returns_none_without_request(title):
    with patch("app.services.keyword_search.requests.get") as mock_get:
        assert search_by_keywords(title, "Turing, Alan", "1950") is None
        mock_get.assert_not_called()


# ---------- request ----------

def test_request_sent_to_crossref_with_title_search():
    _, mock_get = search_with_works([crossref_work()])

    mock_get.assert_called_once_with(
        CROSSREF_URL,
        params={"query.bibliographic": TITLE, "rows": 5},
        timeout=10,
    )


# ---------- successful match ----------

def test_exact_title_match_returns_normalised_result():
    result, _ = search_with_works([crossref_work()])

    assert result == {
        "title": TITLE,
        "author": [{"given": "Alan M.", "family": "Turing"}],
        "year": 1950,
        "doi": DOI,
        "url": f"https://doi.org/{DOI}",
    }


def test_multiple_authors_kept_in_order():
    authors = [
        {"given": "Ashish", "family": "Vaswani"},
        {"given": "Noam", "family": "Shazeer"},
        {"given": "Niki", "family": "Parmar"},
    ]

    result, _ = search_with_works([crossref_work(author=authors)])

    assert result["author"] == authors


def test_author_without_family_name_does_not_crash():
    # e.g. a group author such as a consortium
    work = crossref_work(author=[
        {"name": "Some Research Consortium"},
        {"given": "Alan M.", "family": "Turing"},
    ])

    result, _ = search_with_works([work], author="Turing, Alan")

    assert result is not None


def test_missing_optional_fields_use_defaults():
    work = {"title": [TITLE]}

    result, _ = search_with_works([work])

    assert result == {"title": TITLE, "author": [], "year": None, "doi": "", "url": ""}


@pytest.mark.parametrize("bad_title", [None, []])
def test_work_without_title_is_skipped(bad_title):
    works = [crossref_work(URL="untitled", title=bad_title), crossref_work(URL="good")]

    result, _ = search_with_works(works)

    assert result["url"] == "good"


# ---------- choosing the best result ----------

def test_best_scoring_work_is_chosen():
    weak = crossref_work(URL="weak", title=["Computing Machinery"])
    strong = crossref_work(URL="strong", title=[TITLE])

    result, _ = search_with_works([weak, strong])

    assert result["url"] == "strong"


def test_first_work_wins_a_tie():
    first = crossref_work(URL="first")
    second = crossref_work(URL="second")

    result, _ = search_with_works([first, second])

    assert result["url"] == "first"


def test_matching_year_breaks_title_tie():
    wrong_year = crossref_work(URL="wrong-year", published={"date-parts": [[2001]]})
    right_year = crossref_work(URL="right-year", published={"date-parts": [[1950]]})

    result, _ = search_with_works([wrong_year, right_year], year="1950")

    assert result["url"] == "right-year"


def test_matching_author_breaks_title_tie():
    other = crossref_work(URL="other", author=[{"given": "Someone", "family": "Else"}])
    turing = crossref_work(URL="turing")

    result, _ = search_with_works([other, turing], author="Turing, Alan")

    assert result["url"] == "turing"


def test_year_compared_as_string():
    # BibTeX years are strings, Crossref years are ints
    other = crossref_work(URL="other", published={"date-parts": [[1951]]})
    match = crossref_work(URL="match", published={"date-parts": [[1950]]})

    result, _ = search_with_works([other, match], year=1950)

    assert result["url"] == "match"


def test_author_match_uses_first_author_surname_only():
    work = crossref_work(title=["Computing Machinery"])

    # title similarity 0.5 alone is below the threshold; only the first
    # author ("Smith") is checked, so no author bonus is added
    result, _ = search_with_works([work], author="Smith, John and Turing, Alan")

    assert result is None


def test_author_match_is_case_insensitive():
    work = crossref_work(title=["Computing Machinery"])

    # 0.5 title similarity + 0.2 author bonus passes the 0.6 threshold
    result, _ = search_with_works([work], author="TURING, ALAN")

    assert result is not None


# ---------- threshold ----------

def test_score_exactly_at_threshold_is_accepted():
    # 3 of 5 search words match -> 0.6
    work = crossref_work(title=["alpha beta gamma"])

    result, _ = search_with_works([work], title="alpha beta gamma delta epsilon")

    assert result is not None


def test_low_title_similarity_returns_none():
    # 2 of 5 search words match -> 0.4
    work = crossref_work(title=["alpha beta"])

    result, _ = search_with_works([work], title="alpha beta gamma delta epsilon")

    assert result is None


def test_year_bonus_lifts_score_over_threshold():
    # 0.4 + 0.2 year bonus
    work = crossref_work(title=["alpha beta"], published={"date-parts": [[2020]]})

    result, _ = search_with_works([work], title="alpha beta gamma delta epsilon", year="2020")

    assert result is not None


def test_year_and_author_bonus_lift_score_over_threshold():
    # 0.2 + 0.2 year bonus + 0.2 author bonus
    work = crossref_work(title=["alpha"], published={"date-parts": [[2020]]})

    result, _ = search_with_works(
        [work], title="alpha beta gamma delta epsilon", author="Turing, Alan", year="2020"
    )

    assert result is not None


def test_unrelated_results_return_none():
    works = [
        crossref_work(title=["Protein Folding Dynamics"]),
        crossref_work(title=["A Survey of Graph Theory"]),
    ]

    result, _ = search_with_works(works)

    assert result is None


# ---------- empty / failed responses ----------

def test_no_results_returns_none():
    result, _ = search_with_works([])

    assert result is None


@pytest.mark.parametrize("body", [{}, {"message": {}}])
def test_missing_items_returns_none(body):
    with patch("app.services.keyword_search.requests.get") as mock_get:
        mock_get.return_value = make_response(body)
        assert search_by_keywords(TITLE) is None


@pytest.mark.parametrize("status_code", [400, 404, 429, 500, 503])
def test_http_error_returns_none(status_code):
    with patch("app.services.keyword_search.requests.get") as mock_get:
        mock_get.return_value = make_response(status_code=status_code)
        assert search_by_keywords(TITLE) is None


@pytest.mark.parametrize("error", [
    requests.ConnectionError("connection refused"),
    requests.Timeout("timed out"),
    requests.RequestException("generic failure"),
])
def test_network_error_returns_none(error):
    with patch("app.services.keyword_search.requests.get") as mock_get:
        mock_get.side_effect = error
        assert search_by_keywords(TITLE) is None


def test_invalid_json_returns_none():
    with patch("app.services.keyword_search.requests.get") as mock_get:
        mock_get.return_value = make_response(
            json_error=requests.exceptions.JSONDecodeError("Expecting value", "", 0)
        )
        assert search_by_keywords(TITLE) is None


# ---------- known bugs ----------

@pytest.mark.xfail(strict=True,
                   reason="author bonus only works for 'Surname, Given' BibTeX names; "
                          "'Given Surname' is matched as the whole name")
def test_author_bonus_with_given_name_first_format():
    work = crossref_work(title=["Computing Machinery"])

    result, _ = search_with_works([work], author="Alan Turing")

    assert result is not None
