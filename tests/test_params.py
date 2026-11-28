"""R6, R8: ogni frase citata esiste alla lettera nella fonte; righe multiple e conflitto."""

import re
from datetime import date

import pytest

from grounded_payroll_agent import config
from grounded_payroll_agent.params import format_value, get_parameter, load_params
from grounded_payroll_agent.sources import load_sources

PARAMS = load_params()
SOURCES = {s.id: s for s in load_sources()}


@pytest.mark.parametrize("p", PARAMS, ids=lambda p: f"{p.name}@{p.source}")
def test_quote_exists_verbatim_in_source_text(p):
    text = (config.TEXTS_DIR / f"{p.source}.txt").read_text(encoding="utf-8")
    assert p.quote in text


@pytest.mark.parametrize("p", PARAMS, ids=lambda p: f"{p.name}@{p.source}")
def test_value_is_in_the_quote(p):
    if p.value_written:
        assert p.value_written in p.quote
        return
    numbers = [float(n.replace(".", "").replace(",", ".")) for n in re.findall(r"\d[\d.]*(?:,\d+)?", p.quote)]
    assert p.value in numbers


@pytest.mark.parametrize("p", PARAMS, ids=lambda p: f"{p.name}@{p.source}")
def test_validity_inside_source_validity(p):
    src = SOURCES[p.source]
    assert p.valid_from >= src.valid_from
    if src.valid_to:
        assert p.valid_to is not None and p.valid_to <= src.valid_to


def test_value_by_date():
    r2026 = get_parameter("massimale_contributivo_annuo", date(2026, 3, 1), PARAMS)
    r2025 = get_parameter("massimale_contributivo_annuo", date(2025, 3, 1), PARAMS)
    assert [r["value_text"] for r in r2026["rows"]] == ["122.295,00"]
    assert [r["value_text"] for r in r2025["rows"]] == ["120.607,00"]
    assert not r2026["conflict"]


def test_conflict_when_two_sources_disagree():
    r = get_parameter("irpef_aliquota_secondo_scaglione", date(2026, 3, 1), PARAMS)
    assert r["conflict"] is True
    assert sorted({row["value"] for row in r["rows"]}) == [33.0, 35.0]
    assert {row["source"] for row in r["rows"]} == {"tuir-dpr-917-1986", "ade-scheda-irpef"}


def test_no_value_after_tuir_abrogation():
    r = get_parameter("irpef_aliquota_terzo_scaglione", date(2027, 3, 1), PARAMS)
    assert r["found"] is False and "Nessun valore" in r["error"]


def test_unknown_parameter():
    r = get_parameter("aliquota_inventata", date(2026, 3, 1), PARAMS)
    assert r["found"] is False and "sconosciuto" in r["error"]


@pytest.mark.parametrize(
    ("value", "text"),
    [(122295.0, "122.295,00"), (58.13, "58,13"), (4.0, "4"), (13.5, "13,5"), (66.66, "66,66")],
)
def test_format_value(value, text):
    assert format_value(value) == text


@pytest.mark.parametrize("p", PARAMS, ids=lambda p: f"{p.name}@{p.source}")
def test_rows_carry_the_source_url(p):
    rows = get_parameter(p.name, p.valid_from)["rows"]
    row = next(r for r in rows if r["source"] == p.source)
    assert row["url"].startswith("https://")
    assert row["url"] in {SOURCES[p.source].url, *(a.url for a in SOURCES[p.source].articles)}
