"""Riga di comando: ingest, changes, chat, eval."""

from __future__ import annotations

import argparse
import sys
import tempfile
from datetime import date
from pathlib import Path

from grounded_payroll_agent import config


def cmd_ingest(args: argparse.Namespace) -> int:
    from grounded_payroll_agent.ingest import make_chunks, text_hashes, write_version
    from grounded_payroll_agent.sources import download_all, load_sources
    from grounded_payroll_agent.store import FastEmbedder, build_index, open_client

    sources = load_sources()
    if args.download:
        for sid, outcome in download_all(sources).items():
            print(f"{sid}: {outcome}")
    missing = [s.id for s in sources if not (config.TEXTS_DIR / f"{s.id}.txt").exists()]
    if missing:
        print(f"Testi mancanti in kb/testi: {', '.join(missing)}", file=sys.stderr)
        return 1
    today = date.today()
    version_path = write_version(text_hashes(sources), today)
    chunks = []
    for s in sources:
        text = (config.TEXTS_DIR / f"{s.id}.txt").read_text(encoding="utf-8")
        chunks += make_chunks(s, text, version=today.isoformat())
    client = open_client()
    try:
        n = build_index(client, chunks, FastEmbedder())
    finally:
        client.close()
    print(
        f"{len(sources)} fonti, {n} parti nell'indice {config.qdrant_path()}. Versione: {version_path.name}"
    )
    return 0


def cmd_changes(args: argparse.Namespace) -> int:
    from grounded_payroll_agent.ingest import compare_versions, latest_version, text_hashes
    from grounded_payroll_agent.sources import download_all, load_sources

    sources = load_sources()
    last = latest_version()
    if last is None:
        print(
            "Nessuna versione in kb/versioni: lancia prima 'grounded-payroll-agent ingest'.", file=sys.stderr
        )
        return 2
    with tempfile.TemporaryDirectory() as tmp:
        outcomes = download_all(sources, Path(tmp))
        failed = {k: v for k, v in outcomes.items() if not v.startswith("ok")}
        current = text_hashes(sources, Path(tmp))
    diff = compare_versions(last["fonti"], current)
    # Una fonte non scaricata non è sparita: non è stata letta.
    diff["sparite"] = [sid for sid in diff["sparite"] if sid not in failed]
    diff["non lette"] = sorted(failed)
    print(f"Confronto con la versione del {last['data']}:")
    for label in ("nuove", "cambiate", "sparite", "non lette"):
        print(f"  {label}: {', '.join(diff[label]) or 'nessuna'}")
    for sid, why in failed.items():
        print(f"  {sid}: {why}", file=sys.stderr)
    return 1 if any(diff.values()) else 0


def _parse_date(text: str) -> date:
    return date.fromisoformat(text)


def cmd_chat(args: argparse.Namespace) -> int:
    import asyncio

    from grounded_payroll_agent.agent import ask_many

    day = args.data or date.today()
    if args.domanda:
        result = asyncio.run(ask_many([(" ".join(args.domanda), day)]))[0]
        print(result.text)
        return 1 if result.error else 0
    print("Sessione interattiva. Riga vuota per uscire. Non è consulenza legale.")
    while True:
        try:
            question = input("> ").strip()
        except EOFError:
            break
        if not question:
            break
        print(asyncio.run(ask_many([(question, day)]))[0].text)
    return 0


def cmd_eval(args: argparse.Namespace) -> int:
    import importlib.util

    spec = importlib.util.spec_from_file_location("evals_run", config.ROOT / "evals" / "run.py")
    run = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(run)
    return run.main(["--model", args.model])


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        prog="grounded-payroll-agent", description="Chatbot su paghe e lavoro. Non è consulenza legale."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("ingest", help="prepara la knowledge base dai testi di kb/testi")
    p.add_argument("--download", action="store_true", help="scarica prima le fonti dai siti ufficiali")
    p.set_defaults(func=cmd_ingest)

    p = sub.add_parser("changes", help="confronta le fonti di oggi con l'ultima versione")
    p.set_defaults(func=cmd_changes)

    p = sub.add_parser("chat", help="fai una domanda (o apri una sessione interattiva)")
    p.add_argument("domanda", nargs="*", help="la domanda; senza domanda si apre la sessione interattiva")
    p.add_argument("--data", type=_parse_date, help="data di riferimento AAAA-MM-GG (default oggi)")
    p.set_defaults(func=cmd_chat)

    p = sub.add_parser("eval", help="valuta le domande di evals/domande.yaml con un modello")
    p.add_argument(
        "--model",
        default=config.MODEL,
        choices=sorted(config.PRICES_USD_PER_MTOK),
        help=f"modello da valutare (default {config.MODEL})",
    )
    p.set_defaults(func=cmd_eval)

    args = parser.parse_args(argv)
    sys.exit(args.func(args))
