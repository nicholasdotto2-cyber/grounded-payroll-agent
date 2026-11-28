"""R1, R2: fonti.yaml e pulizia di Normattiva, PDF e HTML."""

from datetime import date
from pathlib import Path

from grounded_payroll_agent import config
from grounded_payroll_agent.sources import (
    Article,
    Source,
    build_text,
    html_to_text,
    load_sources,
    normattiva_article_text,
    pdf_to_text,
    select_commi,
)

FX = Path(__file__).parent / "fixtures"


def test_fonti_yaml_has_10_valid_sources():
    sources = load_sources()
    assert len(sources) == 10
    for s in sources:
        assert s.url.startswith("https://")
        assert isinstance(s.valid_from, date)
        assert s.valid_to is None or s.valid_to >= s.valid_from


def test_every_source_has_a_text_in_kb():
    ids = {s.id for s in load_sources()}
    files = {p.stem for p in config.TEXTS_DIR.glob("*.txt")}
    assert files == ids


def test_normattiva_urn_page():
    text = normattiva_article_text((FX / "normattiva_dlgs66_art10.html").read_bytes())
    assert "ferie retribuite non inferiore a quattro settimane" in text
    assert "((" not in text and "))" not in text


def test_normattiva_carica_articolo_xhtml():
    text = normattiva_article_text((FX / "normattiva_carica_art377.html").read_bytes())
    assert "si applicano a decorrere dal 1° gennaio 2027" in text


def test_pdf_paragraphs():
    text = pdf_to_text((FX / "inps_circ6_2026_pagina.pdf").read_bytes())
    assert "ragguagliati a 58,13 euro" in text
    assert "\n\n" in text


def test_html_table_rows_and_all_selected_blocks():
    text = html_to_text((FX / "ade_irpef.html").read_bytes(), "div.journal-content-article")
    assert "da 28.001 fino a euro 50.000 | 35% |" in text
    assert "dal 35 al 33 per cento" in text


def test_select_commi_takes_only_the_requested_comma():
    text = "8. Primo testo con 9 parole. 9. Testo del nove. 10. Testo del dieci."
    assert select_commi(text, [9]) == "9. Testo del nove."


def test_build_text_sections_per_article():
    src = Source(
        id="x",
        title="Titolo",
        kind="legge",
        format="normattiva",
        url="https://example.org/atto",
        valid_from=date(2004, 9, 1),
        articles=[Article("Art. 10", "https://example.org/art10")],
    )
    page = (FX / "normattiva_dlgs66_art10.html").read_bytes()
    text = build_text(src, lambda url: page)
    assert text.startswith("# Titolo\n# https://example.org/atto\n")
    assert "## Art. 10\n" in text
