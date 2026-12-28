from __future__ import annotations

import re

from mendeley_mcp_connector.services.bibtex import (
    citation_key,
    escape,
    merge_bibliography,
    render_bibliography,
    verbatim,
)

ARTICLE = {
    "type": "journal",
    "title": "Costs & benefits of 100% fake data",
    "authors": [
        {"first_name": "Ana", "last_name": "Pérez"},
        {"first_name": "Test", "last_name": "Author"},
    ],
    "year": 2024,
    "month": 3,
    "source": "Journal of Fake Studies",
    "volume": "12",
    "issue": "3",
    "pages": "1-10",
    "identifiers": {"doi": "10.1234/fake_2024"},
}


def test_escape_special_characters() -> None:
    assert escape("A & B 50% #1 a_b $5") == r"A \& B 50\% \#1 a\_b \$5"
    assert escape("unbalanced { brace") == "unbalanced brace"


def test_article_entry() -> None:
    text = render_bibliography([ARTICLE])

    assert text.startswith("@article{perez2024costs,\n")
    assert "  title = {Costs \\& benefits of 100\\% fake data}" in text
    assert "  author = {Pérez, Ana and Author, Test}" in text
    assert "  journal = {Journal of Fake Studies}" in text
    assert "  month = mar" not in text  # month is a braced value
    assert "  month = {mar}" in text
    assert "  number = {3}" in text
    assert "  doi = {10.1234/fake_2024}" in text
    assert text.endswith("}\n")


def test_statute_becomes_misc_with_note_and_url() -> None:
    statute = {
        "type": "statute",
        "title": "Fake Act on Example Matters",
        "authors": [{"last_name": "Fictional Parliament"}],
        "year": 2023,
        "source": "Official Fake Gazette",
        "websites": ["https://example.org/fake-act"],
        "accessed": "2026-01-15T00:00:00.000Z",
    }

    text = render_bibliography([statute])

    assert text.startswith("@misc{")
    assert "  author = {{Fictional Parliament}}" in text
    assert "  howpublished = {Official Fake Gazette}" in text
    assert "  url = {https://example.org/fake-act}" in text
    assert "  urldate = {2026-01-15}" in text
    assert "  note = {Statute}" in text


def test_doi_and_url_are_not_escaped() -> None:
    document = {
        "title": "Fake chapter",
        "identifiers": {"doi": "10.1234/978-0-00-000000-0_12"},
        "websites": ["https://example.org/a_b?x=1&y=50%25#top"],
    }

    text = render_bibliography([document])

    assert "  doi = {10.1234/978-0-00-000000-0_12}" in text
    assert "  url = {https://example.org/a_b?x=1&y=50%25#top}" in text


def test_verbatim_cannot_break_the_entry() -> None:
    assert verbatim("https://example.org/{a}\\b\n") == "https://example.org/%7Ba%7D%5Cb"


def test_organisations_are_kept_as_one_name() -> None:
    document = {
        "title": "Fake report",
        "authors": [
            {"last_name": "Ministry of Fake Industry, Trade and Tourism"},
            {"last_name": "Pérez", "first_name": "Ana"},
            {"last_name": " "},
        ],
        "editors": [{"last_name": "Fake & Sons"}],
    }

    text = render_bibliography([document])

    assert "  author = {{Ministry of Fake Industry, Trade and Tourism} and Pérez, Ana}" in text
    assert "  editor = {{Fake \\& Sons}}" in text


def test_duplicate_keys_get_suffixes() -> None:
    text = render_bibliography([ARTICLE, ARTICLE, ARTICLE])
    assert "{perez2024costs," in text
    assert "{perez2024costsa," in text
    assert "{perez2024costsb," in text


def test_merge_makes_keys_unique_across_api_and_generated_entries() -> None:
    api = ["@article{Smith2020,\n  title = {A}\n}", "@article{smith2020,\n  title = {B}\n}"]
    generated = [{"citation_key": "Smith2020", "title": "C"}, {"citation_key": "Smith2020a"}]

    text = merge_bibliography(api, generated)

    keys = re.findall(r"^@\w+\{([^,]*),", text, flags=re.MULTILINE)
    assert keys == ["Smith2020", "smith2020a", "Smith2020b", "Smith2020aa"]
    assert len({k.casefold() for k in keys}) == len(keys)
    assert "title = {B}" in text  # the API entry body is kept as it was


def test_stored_citation_key_is_used() -> None:
    assert citation_key({"citation_key": "Fake:2024 x"}) == "Fake2024x"
    assert citation_key({}) == "item"


def test_empty_bibliography() -> None:
    assert render_bibliography([]) == ""
