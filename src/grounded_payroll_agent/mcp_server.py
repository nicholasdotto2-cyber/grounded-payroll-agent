"""R8: server MCP (stdio) con search_norms, get_parameter, get_employee. Log solo su stderr."""

from __future__ import annotations

import atexit
import logging
import os
import sys
from datetime import date

from mcp.server import MCPServer

from grounded_payroll_agent import company, params, store
from grounded_payroll_agent.ingest import OPEN_END

logging.basicConfig(stream=sys.stderr, level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("grounded-payroll-agent.mcp")

server = MCPServer("grounded-payroll-agent")
_state: dict = {}


def _day(text: str | None) -> date:
    return date.fromisoformat(text) if text else date.today()


def _iso(day: int) -> str | None:
    return None if day == OPEN_END else f"{day // 10000:04d}-{day // 100 % 100:02d}-{day % 100:02d}"


def _index():
    """Indice aperto alla prima ricerca. PAYROLL_EMBEDDER=hash usa l'embedding finto (solo test)."""
    if "client" not in _state:
        _state["client"] = store.open_client()
        atexit.register(_state["client"].close)
        # Solo per i test: PAYROLL_EMBEDDER=hash evita il download del modello di embedding.
        _state["embedder"] = (
            store.HashEmbedder() if os.environ.get("PAYROLL_EMBEDDER") == "hash" else store.FastEmbedder()
        )
    return _state["client"], _state["embedder"]


@server.tool()
def search_norms(query: str, date: str | None = None) -> dict:
    """Cerca nei testi ufficiali le parti più pertinenti valide alla data (AAAA-MM-GG, default oggi).

    Usalo per regole e condizioni. Ogni risultato ha fonte, articolo o paragrafo, URL e validità.
    """
    day = _day(date)
    client, embedder = _index()
    hits = store.search(client, embedder, query, day)
    log.info("search_norms %r %s -> %d risultati", query, day, len(hits))
    results = [
        {
            "source_id": h["source_id"],
            "title": h["title"],
            "ref": h["ref"],
            "url": h["url"],
            "valid_from": _iso(h["valid_from"]),
            "valid_to": _iso(h["valid_to"]),
            "text": h["text"],
            "score": h["score"],
        }
        for h in hits
    ]
    return {"date": day.isoformat(), "results": results}


@server.tool()
def get_parameter(name: str, date: str | None = None) -> dict:
    """Valore di un parametro numerico (massimali, soglie, aliquote) valido alla data, con la frase citata.

    Restituisce tutte le righe valide; `conflict` è vero se le fonti danno valori diversi.
    Se il nome è sconosciuto, l'errore elenca i nomi validi.
    """
    result = params.get_parameter(name, _day(date))
    log.info("get_parameter %r %s -> %d righe", name, result["date"], len(result["rows"]))
    return result


@server.tool()
def get_employee(name: str) -> dict:
    """Dati di un dipendente dell'azienda demo (per nome o id), codice del contratto collettivo e ferie minime di legge."""
    result = company.get_employee(name)
    log.info("get_employee %r -> found=%s", name, result["found"])
    return result


def main() -> None:
    server.run("stdio")


if __name__ == "__main__":
    main()
