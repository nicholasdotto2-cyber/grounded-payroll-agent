"""R7: indice Qdrant locale e ricerca ibrida (per significato e per parole esatte) filtrata per data."""

from __future__ import annotations

import hashlib
import math
import re
from collections.abc import Sequence
from datetime import date
from pathlib import Path
from typing import Protocol

from qdrant_client import QdrantClient, models

from grounded_payroll_agent import config
from grounded_payroll_agent.ingest import Chunk, day_int

DEFAULT_K = 5
MAX_PER_SOURCE = 2  # una fonte lunga non occupa da sola tutti i primi k risultati
POOL = 50  # candidati per ciascuna delle due ricerche prima della fusione
DENSE, LEXICAL = "dense", "lexical"
BM25_K1, BM25_B = 1.2, 0.75
TOKEN_RE = re.compile(r"\d+(?:[.,]\d+)*|[^\W\d_]+")
STOPWORDS = frozenset(
    [
        "il",
        "lo",
        "la",
        "i",
        "gli",
        "le",
        "un",
        "uno",
        "una",
        "di",
        "a",
        "da",
        "in",
        "con",
        "su",
        "per",
        "tra",
        "fra",
        "e",
        "o",
        "che",
        "del",
        "dello",
        "della",
        "dei",
        "degli",
        "delle",
        "al",
        "allo",
        "alla",
        "ai",
        "agli",
        "alle",
        "dal",
        "dalla",
        "dai",
        "nel",
        "nella",
        "nei",
        "sul",
        "sulla",
        "è",
        "si",
        "come",
        "quale",
        "quali",
        "qual",
        "quanto",
        "quanti",
        "quante",
        "cosa",
        "chi",
        "non",
        "sono",
    ]
)


class Embedder(Protocol):
    dim: int

    def embed(self, texts: Sequence[str]) -> list[list[float]]: ...


class FastEmbedder:
    """Il modello multilingue di fastembed (locale, gratuito). Si carica alla prima chiamata."""

    dim = config.EMBED_DIM

    def __init__(self) -> None:
        self._model = None

    def embed(self, texts: Sequence[str]) -> list[list[float]]:
        if self._model is None:
            from fastembed import TextEmbedding

            self._model = TextEmbedding(config.EMBED_MODEL, cache_dir=str(config.embed_cache()))
        return [v.tolist() for v in self._model.embed(list(texts))]


class HashEmbedder:
    """Embedding finto per i test unitari: vettori da hash delle parole, senza rete."""

    def __init__(self, dim: int = 256) -> None:
        self.dim = dim

    def embed(self, texts: Sequence[str]) -> list[list[float]]:
        out = []
        for text in texts:
            vec = [0.0] * self.dim
            for word in re.findall(r"\w+", text.lower()):
                vec[int(hashlib.md5(word.encode(), usedforsecurity=False).hexdigest(), 16) % self.dim] += 1.0
            norm = math.sqrt(sum(x * x for x in vec)) or 1.0
            out.append([x / norm for x in vec])
        return out


def terms(text: str) -> list[str]:
    """Parole e numeri ("50.000" resta intero), in minuscolo, senza le parole vuote."""
    words = TOKEN_RE.findall(text.lower())
    return [w for w in words if w not in STOPWORDS and (len(w) > 1 or w.isdigit())]


def _term_id(term: str) -> int:
    return int(hashlib.md5(term.encode(), usedforsecurity=False).hexdigest()[:8], 16)


def doc_sparse(text: str, avg_len: float) -> models.SparseVector:
    """Peso BM25 della frequenza di ogni parola nella parte; l'IDF lo aggiunge Qdrant (Modifier.IDF)."""
    counts: dict[int, int] = {}
    words = terms(text)
    for w in words:
        counts[_term_id(w)] = counts.get(_term_id(w), 0) + 1
    norm = BM25_K1 * (1 - BM25_B + BM25_B * len(words) / avg_len)
    return models.SparseVector(
        indices=list(counts), values=[tf * (BM25_K1 + 1) / (tf + norm) for tf in counts.values()]
    )


def query_sparse(text: str) -> models.SparseVector:
    ids = sorted({_term_id(w) for w in terms(text)})
    return models.SparseVector(indices=ids, values=[1.0] * len(ids))


def open_client(path: Path | None = None) -> QdrantClient:
    """Un solo processo alla volta può aprire la cartella dell'indice."""
    return QdrantClient(path=str(path or config.qdrant_path()))


def build_index(
    client: QdrantClient, chunks: list[Chunk], embedder: Embedder, collection: str = config.COLLECTION
) -> int:
    if client.collection_exists(collection):
        client.delete_collection(collection)
    client.create_collection(
        collection,
        vectors_config={DENSE: models.VectorParams(size=embedder.dim, distance=models.Distance.COSINE)},
        sparse_vectors_config={LEXICAL: models.SparseVectorParams(modifier=models.Modifier.IDF)},
    )
    texts = [c.embed_text() for c in chunks]
    vectors = embedder.embed(texts)
    avg_len = sum(len(terms(t)) for t in texts) / max(len(texts), 1) or 1.0
    client.upsert(
        collection,
        points=[
            models.PointStruct(id=i, vector={DENSE: v, LEXICAL: doc_sparse(t, avg_len)}, payload=c.__dict__)
            for i, (c, t, v) in enumerate(zip(chunks, texts, vectors))
        ],
    )
    return len(chunks)


def date_filter(day: date) -> models.Filter:
    d = day_int(day)
    return models.Filter(
        must=[
            models.FieldCondition(key="valid_from", range=models.Range(lte=d)),
            models.FieldCondition(key="valid_to", range=models.Range(gte=d)),
        ]
    )


def search(
    client: QdrantClient,
    embedder: Embedder,
    query: str,
    day: date | None = None,
    k: int = DEFAULT_K,
    collection: str = config.COLLECTION,
) -> list[dict]:
    """Le k parti migliori per la domanda, valide alla data (default: oggi).

    Due ricerche (per significato e per parole esatte) fuse con RRF; al massimo MAX_PER_SOURCE parti per fonte.
    """
    day = day or date.today()
    flt = date_filter(day)
    prefetch = [models.Prefetch(query=embedder.embed([query])[0], using=DENSE, filter=flt, limit=POOL)]
    sparse = query_sparse(query)
    if sparse.indices:
        prefetch.append(models.Prefetch(query=sparse, using=LEXICAL, filter=flt, limit=POOL))
    hits = client.query_points(
        collection,
        prefetch=prefetch,
        query=models.FusionQuery(fusion=models.Fusion.RRF),
        limit=POOL,
        with_payload=True,
    ).points
    out, per_source = [], {}
    for h in hits:
        sid = h.payload["source_id"]
        if per_source.get(sid, 0) < MAX_PER_SOURCE:
            per_source[sid] = per_source.get(sid, 0) + 1
            out.append({**h.payload, "score": round(h.score, 4)})
        if len(out) == k:
            break
    return out
