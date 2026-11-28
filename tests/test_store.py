"""R7: la ricerca ibrida restituisce solo parti valide alla data, con al massimo MAX_PER_SOURCE parti per fonte."""

from datetime import date

import pytest

from grounded_payroll_agent.ingest import Chunk
from grounded_payroll_agent.store import MAX_PER_SOURCE, HashEmbedder, build_index, open_client, search, terms


def _chunk(source_id, valid_from, valid_to, text):
    return Chunk(
        source_id=source_id,
        title=source_id,
        ref="paragrafo 1",
        url="https://example.org",
        valid_from=valid_from,
        valid_to=valid_to,
        version="v",
        text=text,
    )


@pytest.fixture
def index(tmp_path):
    client = open_client(tmp_path / "q")
    emb = HashEmbedder()
    build_index(
        client,
        [
            _chunk("circ-2025", 20250101, 20251231, "massimale contributivo annuo 2025"),
            _chunk("circ-2026", 20260101, 20261231, "massimale contributivo annuo 2026"),
            _chunk("legge", 20040901, 99991231, "ferie annuali quattro settimane"),
        ],
        emb,
    )
    yield client, emb
    client.close()


def test_only_parts_valid_at_the_date(index):
    client, emb = index
    ids_2025 = {h["source_id"] for h in search(client, emb, "massimale contributivo", date(2025, 6, 1))}
    ids_2026 = {h["source_id"] for h in search(client, emb, "massimale contributivo", date(2026, 6, 1))}
    assert ids_2025 == {"circ-2025", "legge"}
    assert ids_2026 == {"circ-2026", "legge"}


def test_default_date_is_today(index):
    client, emb = index
    hits = search(client, emb, "ferie")
    assert "legge" in {h["source_id"] for h in hits}


def test_hits_have_citation_fields(index):
    client, emb = index
    hit = search(client, emb, "ferie annuali", date(2026, 1, 1), k=1)[0]
    assert {"source_id", "ref", "url", "valid_from", "valid_to", "text", "score"} <= hit.keys()
    assert hit["source_id"] == "legge"


class ConstEmbedder:
    """Stesso vettore per ogni testo: la ricerca per significato non distingue, decide quella per parole."""

    dim = 4

    def embed(self, texts):
        return [[1.0, 0.0, 0.0, 0.0] for _ in texts]


def test_exact_words_find_the_part(tmp_path):
    client = open_client(tmp_path / "q")
    emb = ConstEmbedder()
    build_index(
        client,
        [_chunk(f"fonte-{i}", 20000101, 99991231, f"testo generico numero {i}") for i in range(6)]
        + [_chunk("codice", 20000101, 99991231, "Art. 2120 trattamento di fine rapporto")],
        emb,
    )
    hits = search(client, emb, "art. 2120", date(2026, 1, 1), k=1)
    client.close()
    assert hits[0]["source_id"] == "codice"


def test_at_most_two_parts_per_source(tmp_path):
    client = open_client(tmp_path / "q")
    emb = HashEmbedder()
    build_index(
        client,
        [_chunk("lunga", 20000101, 99991231, f"ferie annuali parte {i}") for i in range(5)]
        + [_chunk("breve", 20000101, 99991231, "ferie")],
        emb,
    )
    ids = [h["source_id"] for h in search(client, emb, "ferie annuali", date(2026, 1, 1), k=5)]
    client.close()
    assert ids.count("lunga") == MAX_PER_SOURCE
    assert "breve" in ids


def test_terms_keep_numbers_whole_and_drop_stopwords():
    assert terms("Qual è il massimale oltre 50.000 euro?") == ["massimale", "oltre", "50.000", "euro"]
