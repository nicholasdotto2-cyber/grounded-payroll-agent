"""Giro MCP via stdio con langchain.mcp, senza LLM."""

import asyncio
import json
import sys
from pathlib import Path

import pytest
from fastmcp.client.transports import StdioTransport
from langchain.mcp import MCPAdapter

from grounded_payroll_agent import config
from grounded_payroll_agent.ingest import make_chunks
from grounded_payroll_agent.sources import load_sources
from grounded_payroll_agent.store import HashEmbedder, build_index, open_client

ECHO = Path(__file__).parent / "fixtures" / "echo_server.py"


def _run(coro):
    return asyncio.run(asyncio.wait_for(coro, timeout=90))


async def _call(transport, calls):
    async with MCPAdapter(transport) as adapter:
        tools = {t.name: t for t in await adapter.list_tools()}
        out = []
        for name, args in calls:
            blocks = await tools[name].ainvoke(args)
            out.append("".join(b["text"] for b in blocks if b.get("type") == "text"))
        return sorted(tools), out


def test_echo_roundtrip():
    transport = StdioTransport(command=sys.executable, args=[str(ECHO)], keep_alive=False)
    _, out = _run(_call(transport, [("add", {"a": 2, "b": 3})]))
    assert "5" in out[0]


@pytest.fixture
def index_path(tmp_path):
    chunks = []
    for s in load_sources():
        chunks += make_chunks(
            s, (config.TEXTS_DIR / f"{s.id}.txt").read_text(encoding="utf-8"), version="test"
        )
    client = open_client(tmp_path / "q")
    build_index(client, chunks, HashEmbedder())
    client.close()
    return tmp_path / "q"


def _payload(text: str) -> dict:
    return json.loads(text)


def test_three_real_tools(index_path):
    env = {"PAYROLL_QDRANT_PATH": str(index_path), "PAYROLL_EMBEDDER": "hash", "PAYROLL_FAKE_FAULTS": ""}
    transport = StdioTransport(
        command=sys.executable, args=["-m", "grounded_payroll_agent.mcp_server"], env=env, keep_alive=False
    )
    names, out = _run(
        _call(
            transport,
            [
                (
                    "search_norms",
                    {"query": "ferie annuali retribuite quattro settimane", "date": "2026-11-26"},
                ),
                ("get_parameter", {"name": "massimale_contributivo_annuo", "date": "2025-06-01"}),
                ("get_employee", {"name": "Anna Esempio"}),
            ],
        )
    )
    assert names == ["get_employee", "get_parameter", "search_norms"]
    search, param, employee = (_payload(o) for o in out)
    assert search["date"] == "2026-11-26" and search["results"]
    assert all(r["valid_to"] is None or r["valid_to"] >= "2026-11-26" for r in search["results"])
    assert [r["value_text"] for r in param["rows"]] == ["120.607,00"]
    assert employee["found"] and employee["ferie_minime_di_legge"]["valore"] == "4"
