import pytest


from app.services.bibtex_parser import parse_bibtex



def test_parse_valid_article():
    bibtex = """
    @article{turing1950computing,
    author  = {Turing, Alan M.},
    title   = {Computing Machinery and Intelligence},
    journal = {Mind},
    year    = {1950}

    }

    """

    result = parse_bibtex(bibtex)

    assert len(result) == 1
    assert result[0]["key"] == "turing1950computing"
    assert result[0]["entry_type"] == "article"
    assert result[0]["author"] == "Turing, Alan M."
    assert result[0]["title"] == "Computing Machinery and Intelligence"
    assert result[0]["journal"] == "Mind"
    assert result[0]["year"] == "1950"




def test_parse_mutiple_entries():
    bibtex = """
    @article{turing1950computing,
    author  = {Turing, Alan M.},
    title   = {Computing Machinery and Intelligence},
    journal = {Mind},
    year    = {1950}

    }


    @misc{nakamoto2008,
    author = {Nakamoto, Satoshi},
    title  = {Bitcoin: A Peer-to-Peer Electronic Cash System},
    year   = {2008}

    }

    """


    result = parse_bibtex(bibtex)

    assert len(result) == 2
    assert result[0]["key"] == "turing1950computing"
    assert result[0]["entry_type"] == "article"

    assert result[1]["key"] == "nakamoto2008"
    assert result[1]["entry_type"] == "misc"
    assert result[1]["author"] == "Nakamoto, Satoshi"
    assert result[1]["title"] == "Bitcoin: A Peer-to-Peer Electronic Cash System"
    assert result[1]["year"] == "2008"


def test_parse_optional_fields():
    bibtex = """
    @misc{nakamoto2008,
    author = {Nakamoto, Satoshi}

    }

    """


    result = parse_bibtex(bibtex)

    assert len(result) == 1

    assert result[0]["key"] == "nakamoto2008"
    assert result[0]["entry_type"] == "misc"
    assert result[0]["author"] == "Nakamoto, Satoshi"
    assert result[0]["title"] == ""
    assert result[0]["year"] == ""
    assert result[0]["url"] == ""
    assert result[0]["doi"] == ""




def test_parse_all_supported__fields():
    bibtex = """
    @article{ritchie1974unix,
    author  = {Ritchie, Dennis M. and Thompson, Ken},
    title   = {The {UNIX} Time-Sharing System},
    journal = {Communications of the ACM},
    publisher = {Example Publisher},
    booktitle = {Testing Conference},
    year    = {1974},
    volume  = {17},
    number  = {7},
    pages   = {365--375},
    month   = {jul},
    url     = {https://example.com},
    doi     = {10.1145/361011.361061},
    institution = {MRU University}, 

    }

    """

    result = parse_bibtex(bibtex)

    assert len(result) == 1

    assert result[0]["key"] == "ritchie1974unix"
    assert result[0]["entry_type"] == "article"
    assert result[0]["author"] == "Ritchie, Dennis M. and Thompson, Ken"
    assert result[0]["title"] == "The {UNIX} Time-Sharing System"
    assert result[0]["journal"] == "Communications of the ACM"
    assert result[0]["publisher"] == "Example Publisher"
    assert result[0]["booktitle"] == "Testing Conference"
    assert result[0]["year"] == "1974"
    assert result[0]["number"] == "7"
    assert result[0]["volume"] == "17"
    assert result[0]["pages"] == "365--375"
    assert result[0]["month"] == "jul"
    assert result[0]["url"] == "https://example.com"
    assert result[0]["doi"] == "10.1145/361011.361061"
    assert result[0]["institution"] == "MRU University"


def test_parse_empty_input():
    result = parse_bibtex("")

    assert result == []


def test_parse_malformed_bibtex():
    bibtex = """
    @article{turing1950computing,
        author = {Turing, Alan M.,
        title = {Computing Machinery and Intelligence},
        year = {1950}
    """

    references = parse_bibtex(bibtex)

    assert references == []
