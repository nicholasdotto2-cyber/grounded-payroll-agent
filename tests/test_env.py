"""Ambiente: le librerie si importano, Qdrant locale filtra per data, il modello di embedding ha la dimensione attesa."""

import pytest
from qdrant_client import QdrantClient, models

from grounded_payroll_agent import config


def test_imports():
    import bs4  # noqa: F401
    import httpx  # noqa: F401
    import langchain_anthropic  # noqa: F401
    import pypdf  # noqa: F401
    import tenacity  # noqa: F401
    import yaml  # noqa: F401
    from langchain.agents import create_agent  # noqa: F401
    from langchain.mcp import MCPAdapter  # noqa: F401
    from mcp.server import MCPServer  # noqa: F401


def test_qdrant_local_with_date_filter(tmp_path):
    client = QdrantClient(path=str(tmp_path / "q"))
    client.create_collection("t", vectors_config=models.VectorParams(size=4, distance=models.Distance.COSINE))
    client.upsert(
        "t",
        points=[
            models.PointStruct(
                id=1, vector=[1, 0, 0, 0], payload={"valid_from": 20250101, "valid_to": 20251231}
            ),
            models.PointStruct(
                id=2, vector=[1, 0, 0, 0], payload={"valid_from": 20260101, "valid_to": 99991231}
            ),
        ],
    )
    day = 20260315
    flt = models.Filter(
        must=[
            models.FieldCondition(key="valid_from", range=models.Range(lte=day)),
            models.FieldCondition(key="valid_to", range=models.Range(gte=day)),
        ]
    )
    hits = client.query_points("t", query=[1, 0, 0, 0], query_filter=flt, limit=5).points
    assert [h.id for h in hits] == [2]
    client.close()


@pytest.mark.retrieval
def test_embedding_dimension():
    from fastembed import TextEmbedding

    model = TextEmbedding(config.EMBED_MODEL, cache_dir=str(config.embed_cache()))
    vectors = list(model.embed(["Quante settimane di ferie spettano?"]))
    assert len(vectors[0]) == config.EMBED_DIM
