"""R16, R24: le domande si leggono; per ogni domanda con fonte, fonte e articolo attesi tra i primi k risultati."""

import re
from datetime import date

import pytest
import yaml

from grounded_payroll_agent import config
from grounded_payroll_agent.numbers import cardinal_word, ordinal_word, to_number
from grounded_payroll_agent.sources import load_sources

K = 5
TYPES = {"value", "source", "refusal", "conflict"}


def load_questions() -> list[dict]:
    return yaml.safe_load(config.QUESTIONS_FILE.read_text(encoding="utf-8"))["domande"]


QUESTIONS = load_questions()
SOURCE_IDS = {s.id for s in load_sources()}


def _values_in(quote: str) -> list[float]:
    return [to_number(n) for n in re.findall(r"\d[\d.]*(?:,\d+)?", quote)]


@pytest.mark.parametrize("q", QUESTIONS, ids=lambda q: q["id"])
def test_expected_values_are_quoted_verbatim(q):
    """D4, R16: ogni valore atteso ha la frase della fonte, che esiste alla lettera nel testo scaricato."""
    values = q["valori_attesi"]
    if q["tipo"] in {"value", "conflict"}:
        assert values
    else:
        assert not values
    for v in values:
        source = v.get("fonte") or q["fonte_attesa"]
        text = (config.TEXTS_DIR / f"{source}.txt").read_text(encoding="utf-8")
        assert v["frase"] in text
        n = v["valore"]
        if n in _values_in(v["frase"]):
            continue
        assert n == int(n) and 0 < n < 1000, v
        assert cardinal_word(int(n)) in v["frase"] or ordinal_word(int(n)) in v["frase"], v
    if q["tipo"] == "conflict":
        assert {v.get("fonte") or q["fonte_attesa"] for v in values} == set(q["fonti_in_conflitto"])


def test_questions_are_well_formed():
    assert len(QUESTIONS) == 17
    assert len({q["id"] for q in QUESTIONS}) == 17
    for q in QUESTIONS:
        assert q["tipo"] in TYPES
        assert isinstance(q["data"], date)
        assert q["fonte_attesa"] is None or q["fonte_attesa"] in SOURCE_IDS
        if q["recupero"]:
            assert q["fonte_attesa"] is not None


@pytest.fixture(scope="module")
def index(tmp_path_factory):
    from grounded_payroll_agent.ingest import make_chunks
    from grounded_payroll_agent.store import FastEmbedder, build_index, open_client

    chunks = []
    for s in load_sources():
        text = (config.TEXTS_DIR / f"{s.id}.txt").read_text(encoding="utf-8")
        chunks += make_chunks(s, text, version="test")
    client = open_client(tmp_path_factory.mktemp("qdrant"))
    embedder = FastEmbedder()
    build_index(client, chunks, embedder)
    yield client, embedder
    client.close()


@pytest.mark.retrieval
@pytest.mark.parametrize("q", [q for q in QUESTIONS if q["recupero"]], ids=lambda q: q["id"])
def test_expected_source_in_top_k(index, q):
    from grounded_payroll_agent.store import search

    client, embedder = index
    hits = search(client, embedder, q["domanda"], q["data"], k=K)
    found = [(h["source_id"], h["ref"]) for h in hits]
    expected_ref = q["riferimento_atteso"]
    assert any(
        sid == q["fonte_attesa"] and (expected_ref is None or ref == expected_ref) for sid, ref in found
    ), found
