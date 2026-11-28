"""R3, R4: parti con metadati e versioni con hash."""

import json
from datetime import date

from grounded_payroll_agent.ingest import (
    OPEN_END,
    day_int,
    file_hash,
    make_chunks,
    parse_text_file,
    split_long,
    text_hashes,
    write_version,
)
from grounded_payroll_agent.sources import Article, Source

LAW = "# Titolo\n# https://example.org/atto\n\n## Art. 10\nTesto dell'articolo dieci.\n\n## Art. 11\nTesto undici.\n"
CIRC = "# Circolare\n# https://example.org/c.pdf\n\nPrimo paragrafo.\n\nSecondo paragrafo.\n\nTerzo.\n"


def _src(fmt="normattiva", valid_to=None):
    return Source(
        id="x",
        title="Titolo",
        kind="legge",
        format=fmt,
        url="https://example.org/atto",
        valid_from=date(2026, 1, 1),
        valid_to=valid_to,
        articles=[Article("Art. 10", "https://example.org/art10")],
    )


def test_article_chunks_carry_metadata():
    chunks = make_chunks(_src(), LAW, version="2026-11-26")
    assert [c.ref for c in chunks] == ["Art. 10", "Art. 11"]
    first = chunks[0]
    assert (first.source_id, first.url, first.valid_from, first.valid_to, first.version) == (
        "x",
        "https://example.org/art10",
        20260101,
        OPEN_END,
        "2026-11-26",
    )
    assert chunks[1].url == "https://example.org/atto"


def test_paragraphs_are_grouped_up_to_max_chars():
    chunks = make_chunks(_src("pdf", date(2026, 12, 31)), CIRC, version="v", max_chars=40)
    assert [c.ref for c in chunks] == ["paragrafo 1", "paragrafo 3"]
    assert chunks[0].text == "Primo paragrafo.\nSecondo paragrafo."
    assert chunks[0].valid_to == 20261231


def test_long_text_is_split_by_sentences():
    pieces = split_long("Uno due. Tre quattro. Cinque sei.", max_chars=21)
    assert pieces == ["Uno due. Tre quattro.", "Cinque sei."]


def test_header_lines_are_not_text():
    articles, paragraphs = parse_text_file(CIRC)
    assert articles == [] and paragraphs[0] == "Primo paragrafo."


def test_version_file_has_sha256_of_every_text(tmp_path):
    texts = tmp_path / "testi"
    texts.mkdir()
    (texts / "x.txt").write_text(LAW, encoding="utf-8")
    hashes = text_hashes([_src()], texts)
    path = write_version(hashes, date(2026, 11, 26), tmp_path / "versioni")
    data = json.loads(path.read_text(encoding="utf-8"))
    assert path.name == "2026-11-26.json"
    assert data["fonti"] == {"x": file_hash(texts / "x.txt")}
    assert len(data["fonti"]["x"]) == 64


def test_day_int():
    assert day_int(date(2027, 1, 1)) == 20270101 and day_int(None) == 99991231
