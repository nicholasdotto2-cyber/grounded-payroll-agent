"""R17, R18, R25: valutazione sulle domande congelate di evals/domande.yaml."""

from __future__ import annotations

import argparse
import asyncio
import json
import os
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
QUESTIONS = ROOT / "evals" / "domande.yaml"
REPORT = ROOT / "evals" / "report.md"
RUNS_DIR = ROOT / "evals" / "giri"
LEDGER = RUNS_DIR / "spesa.jsonl"
BUDGET_USD = 5.0


class QuestionsNotFrozen(RuntimeError):
    """Le domande hanno modifiche non committate: la valutazione non parte (R25)."""


def ensure_frozen(path: Path = QUESTIONS, repo: Path = ROOT) -> None:
    """Si ferma se il file non è nel repository o è diverso dall'ultimo commit (modifiche in stage comprese)."""
    rel = path.resolve().relative_to(repo.resolve()).as_posix()
    tracked = subprocess.run(
        ["git", "ls-files", "--error-unmatch", rel], cwd=repo, capture_output=True, check=False
    )
    if tracked.returncode != 0:
        raise QuestionsNotFrozen(f"{rel} non è nel repository: va committato prima della valutazione.")
    diff = subprocess.run(
        ["git", "diff", "--quiet", "HEAD", "--", rel], cwd=repo, capture_output=True, check=False
    )
    if diff.returncode != 0:
        raise QuestionsNotFrozen(
            f"{rel} ha modifiche non committate: dopo un giro si corregge il codice, non le domande."
        )


def load_questions(path: Path = QUESTIONS) -> list[dict]:
    return yaml.safe_load(path.read_text(encoding="utf-8"))["domande"]


def _has_value(text: str, value: float) -> bool:
    """Stessa normalizzazione di R14: la cifra come numero, o come parola (cardinale o ordinale)."""
    from grounded_payroll_agent.numbers import cardinal_word, extract_numbers_all, ordinal_word

    if value in {v for _, v in extract_numbers_all(text)}:
        return True
    if value == int(value) and 0 < value < 1000:
        words = set(re.findall(r"[a-zàèéìòù]+", text.lower()))
        return cardinal_word(int(value)) in words or ordinal_word(int(value)) in words
    return False


def grade(q: dict, result) -> dict:
    """Controllo per tipo (D5: niente giudice LLM). Restituisce esito e motivo."""
    a = result.answer
    cited = {s.source_id for s in a.sources} if a else set()
    expected = q["fonte_attesa"]
    cites_expected = expected is None or expected in cited
    reasons = []
    if result.error:
        reasons.append(f"errore: {result.error}")
    elif q["tipo"] == "value":
        if result.refused:
            reasons.append("rifiuto al posto della risposta")
        missing = [v["valore"] for v in q["valori_attesi"] if not _has_value(a.answer, float(v["valore"]))]
        if missing:
            reasons.append(f"valori mancanti: {missing}")
        if not cites_expected:
            reasons.append(f"fonte {expected} non citata")
    elif q["tipo"] == "source":
        if result.refused or not cites_expected:
            reasons.append(f"fonte {expected} non citata")
    elif q["tipo"] == "refusal":
        if not result.refused or not (a and a.refusal_reason):
            reasons.append("nessun rifiuto motivato")
        if not cites_expected:
            reasons.append(f"fonte {expected} non citata")
    elif q["tipo"] == "conflict":
        if not a or not a.conflicts:
            reasons.append("contraddizione non segnalata")
        missing = set(q["fonti_in_conflitto"]) - cited
        if missing:
            reasons.append(f"fonti non citate: {sorted(missing)}")
    sourced = bool(a and not result.error and (cited or (result.refused and a.refusal_reason)))
    return {
        "id": q["id"],
        "tipo": q["tipo"],
        "ok": not reasons,
        "motivo": "; ".join(reasons),
        "con_fonte_o_rifiuto": sourced,
        "cifre_senza_riscontro": list(result.number_check.get("unsupported", [])),
        "latenza_s": result.latency_s,
        "usage": result.usage,
        "testo": result.text,
    }


def summarize(rows: list[dict], cost_usd) -> dict:
    n = len(rows)
    usage = {
        k: sum(r["usage"].get(k, 0) for r in rows) for k in ("input", "output", "cache_read", "cache_write")
    }
    s = {
        "n": n,
        "corrette": sum(r["ok"] for r in rows),
        "con_fonte_o_rifiuto": sum(r["con_fonte_o_rifiuto"] for r in rows),
        "cifre_senza_riscontro": sum(len(r["cifre_senza_riscontro"]) for r in rows),
        "usage": usage,
        "costo_usd": cost_usd(usage),
        "latenza_media_s": round(sum(r["latenza_s"] for r in rows) / n, 2) if n else 0.0,
    }
    # D4: corrette almeno N-2; con fonte o rifiuto motivato N su N; 0 cifre senza riscontro.
    s["soglie"] = {
        "corrette": s["corrette"] >= n - 2,
        "con_fonte_o_rifiuto": s["con_fonte_o_rifiuto"] == n,
        "cifre_senza_riscontro": s["cifre_senza_riscontro"] == 0,
    }
    s["superata"] = all(s["soglie"].values())
    return s


def spent_usd(ledger: Path = LEDGER) -> float:
    """Spesa di tutti i giri già fatti, dal registro (un giro per riga)."""
    if not ledger.exists():
        return 0.0
    return sum(
        json.loads(line)["costo_usd"] for line in ledger.read_text(encoding="utf-8").splitlines() if line
    )


def _mark(ok: bool) -> str:
    return "sì" if ok else "no"


def render_report(runs: list[dict], prices: dict, prices_date: str, budget: float, spent: float) -> str:
    """Una tabella con un modello per riga, poi il dettaglio di ogni giro. Vince il più economico sopra soglia."""
    passed = sorted((r for r in runs if r["summary"]["superata"]), key=lambda r: r["summary"]["costo_usd"])
    n = runs[0]["summary"]["n"] if runs else 0
    lines = [
        "# Valutazione",
        "",
        (
            f"Domande: {n}, congelate in `evals/domande.yaml`. Soglie (D4): corrette almeno {n - 2}, con fonte o "
            f"rifiuto motivato {n} su {n}, 0 cifre senza riscontro. Vince il modello più economico che supera tutte "
            "le soglie."
        ),
        "",
        (
            "| Modello | Data | Corrette | Con fonte o rifiuto | Cifre senza riscontro | Costo (dollari) | "
            "Latenza media (s) | Soglie superate |"
        ),
        "|---|---|---|---|---|---|---|---|",
    ]
    for run in runs:
        s = run["summary"]
        lines.append(
            f"| {run['model']} | {run['date']} | {s['corrette']} su {s['n']} | "
            f"{s['con_fonte_o_rifiuto']} su {s['n']} | {s['cifre_senza_riscontro']} | "
            f"{s['costo_usd']:.4f} | {s['latenza_media_s']} | {_mark(s['superata'])} |"
        )
    lines += [
        "",
        f"Scelta: {passed[0]['model']}." if passed else "Scelta: nessun modello supera tutte le soglie.",
        "",
        f"Spesa di tutti i giri: {spent:.4f} dollari su un tetto di {budget:.2f}.",
        "",
        (
            f"Prezzi in dollari per milione di token, letti il {prices_date} "
            "(https://platform.claude.com/docs/en/about-claude/pricing):"
        ),
        "",
        "| Modello | Ingresso | Scrittura in cache (5 min) | Lettura dalla cache | Uscita |",
        "|---|---|---|---|---|",
    ]
    lines += [
        f"| {m} | {p['input']} | {p['cache_write_5m']} | {p['cache_read']} | {p['output']} |"
        for m, p in prices.items()
    ]
    for run in runs:
        s, u = run["summary"], run["summary"]["usage"]
        fresh = u["input"] - u["cache_read"] - u["cache_write"]
        lines += [
            "",
            f"## {run['model']}",
            "",
            (
                f"Token: {fresh} in ingresso fuori cache, {u['cache_write']} scritti in cache, "
                f"{u['cache_read']} letti dalla cache, {u['output']} in uscita."
            ),
            "",
            "| Domanda | Tipo | Esito | Motivo | Latenza (s) |",
            "|---|---|---|---|---|",
        ]
        lines += [
            f"| {r['id']} | {r['tipo']} | {'ok' if r['ok'] else 'errata'} | {r['motivo']} | {r['latenza_s']} |"
            for r in run["rows"]
        ]
        lines += ["", "<details><summary>Risposte</summary>", ""]
        for r in run["rows"]:
            lines += [f"**{r['id']}**", "", "```", r["testo"], "```", ""]
        lines.append("</details>")
    return "\n".join(lines) + "\n"


def load_runs(runs_dir: Path = RUNS_DIR) -> list[dict]:
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(runs_dir.glob("*.json"))]


def main(argv: list[str] | None = None) -> int:
    from grounded_payroll_agent import config
    from grounded_payroll_agent.agent import ask_many, cost_usd

    parser = argparse.ArgumentParser(prog="grounded-payroll-agent eval")
    parser.add_argument("--model", default=config.MODEL, choices=sorted(config.PRICES_USD_PER_MTOK))
    args = parser.parse_args(argv)
    budget = float(os.environ.get("PAYROLL_EVAL_BUDGET_USD", BUDGET_USD))
    try:
        ensure_frozen()
    except QuestionsNotFrozen as err:
        print(err, file=sys.stderr)
        return 2
    spent = spent_usd()
    if spent >= budget:
        print(f"Tetto di spesa raggiunto: {spent:.4f} dollari su {budget:.2f}. Nessun giro.", file=sys.stderr)
        return 3
    questions = load_questions()
    results = asyncio.run(ask_many([(q["domanda"], q["data"]) for q in questions], model=args.model))
    rows = [grade(q, r) for q, r in zip(questions, results, strict=True)]
    s = summarize(rows, lambda usage: cost_usd(usage, args.model))
    RUNS_DIR.mkdir(parents=True, exist_ok=True)
    run = {"model": args.model, "date": date.today().isoformat(), "summary": s, "rows": rows}
    (RUNS_DIR / f"{args.model}.json").write_text(
        json.dumps(run, ensure_ascii=False, indent=1), encoding="utf-8"
    )
    with LEDGER.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"model": args.model, "date": run["date"], "costo_usd": s["costo_usd"]}) + "\n")
    spent = spent_usd()
    REPORT.write_text(
        render_report(load_runs(), config.PRICES_USD_PER_MTOK, config.PRICES_DATE, budget, spent),
        encoding="utf-8",
    )
    print(
        f"{args.model}: corrette {s['corrette']}/{s['n']}, con fonte o rifiuto {s['con_fonte_o_rifiuto']}/{s['n']}, "
        f"cifre senza riscontro {s['cifre_senza_riscontro']}, costo {s['costo_usd']:.4f} dollari, "
        f"latenza media {s['latenza_media_s']} s. Spesa totale {spent:.4f} su {budget:.2f}. "
        f"Report: {REPORT.relative_to(ROOT)}"
    )
    return 0 if s["superata"] else 1


if __name__ == "__main__":
    sys.exit(main())
