"""R17, R18: controlli per tipo, soglie di D4, tetto di spesa e report, senza API."""

import importlib.util
from datetime import date

import pytest

from grounded_payroll_agent import config
from grounded_payroll_agent.agent import Answer, Result, SourceRef

spec = importlib.util.spec_from_file_location("evals_run", config.ROOT / "evals" / "run.py")
run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run)

DAY = date(2026, 11, 26)


def result(answer="", sources=(), refused=False, reason=None, conflicts=(), unsupported=()):
    a = Answer(
        answer=answer,
        sources=[SourceRef(source_id=s, ref="", url="https://x") for s in sources],
        valid_on=DAY.isoformat(),
        refused=refused,
        refusal_reason=reason,
        conflicts=list(conflicts),
    )
    return Result(
        question="q",
        day=DAY,
        answer=a,
        text="t",
        refused=refused,
        number_check={"ok": not unsupported, "unsupported": list(unsupported)},
        usage={"input": 100, "output": 10, "cache_read": 0, "cache_write": 0},
        latency_s=1.0,
    )


def q(tipo, fonte="f", valori=(), conflitto=None):
    d = {"id": "X", "tipo": tipo, "fonte_attesa": fonte, "valori_attesi": [{"valore": v} for v in valori]}
    if conflitto:
        d["fonti_in_conflitto"] = conflitto
    return d


def test_value_ok_as_number_and_as_word():
    assert run.grade(q("value", valori=[122295]), result("Il massimale è 122.295,00 euro.", ["f"]))["ok"]
    assert run.grade(q("value", valori=[4]), result("Spettano quattro settimane.", ["f"]))["ok"]
    assert run.grade(q("value", valori=[4]), result("Dal quarto giorno.", ["f"]))["ok"]


def test_value_missing_or_wrong_source():
    g = run.grade(q("value", valori=[122295, 58.13]), result("122.295,00", ["altra"]))
    assert not g["ok"] and "58.13" in g["motivo"] and "non citata" in g["motivo"]


def test_value_refused_is_wrong():
    assert not run.grade(q("value", valori=[4]), result(refused=True, reason="r"))["ok"]


def test_refusal_needs_reason_and_expected_source():
    assert run.grade(q("refusal", fonte=None), result(refused=True, reason="fuori tema"))["ok"]
    assert not run.grade(q("refusal", fonte=None), result("risposta"))["ok"]
    assert not run.grade(q("refusal", fonte="abroga"), result(refused=True, reason="r"))["ok"]
    assert run.grade(q("refusal", fonte="abroga"), result(refused=True, reason="r", sources=["abroga"]))["ok"]


def test_conflict_needs_both_sources():
    qq = q("conflict", fonte="a", valori=[33, 35], conflitto=["a", "b"])
    assert run.grade(qq, result("33 o 35", ["a", "b"], conflicts=["a dice 33, b dice 35"]))["ok"]
    assert not run.grade(qq, result("33", ["a"], conflicts=["x"]))["ok"]
    assert not run.grade(qq, result("33", ["a", "b"]))["ok"]


def test_error_is_wrong_and_unsourced():
    r = Result(question="q", day=DAY, answer=None, text="Errore", refused=True, number_check={}, error="boom")
    g = run.grade(q("refusal", fonte=None), r)
    assert not g["ok"] and not g["con_fonte_o_rifiuto"]


def test_thresholds_of_d4():
    ok = {
        "ok": True,
        "con_fonte_o_rifiuto": True,
        "cifre_senza_riscontro": [],
        "latenza_s": 1.0,
        "usage": {"input": 10, "output": 1, "cache_read": 0, "cache_write": 0},
    }
    rows = [dict(ok) for _ in range(17)]
    rows[0]["ok"] = rows[1]["ok"] = False
    assert run.summarize(rows, lambda u: 0.0)["superata"]
    rows[2]["ok"] = False
    assert not run.summarize(rows, lambda u: 0.0)["superata"]
    rows = [dict(ok) for _ in range(17)]
    rows[0]["cifre_senza_riscontro"] = ["99"]
    assert not run.summarize(rows, lambda u: 0.0)["soglie"]["cifre_senza_riscontro"]


def test_spent_from_ledger(tmp_path):
    ledger = tmp_path / "spesa.jsonl"
    assert run.spent_usd(ledger) == 0.0
    ledger.write_text(
        '{"model": "a", "costo_usd": 0.5}\n{"model": "b", "costo_usd": 1.25}\n', encoding="utf-8"
    )
    assert run.spent_usd(ledger) == pytest.approx(1.75)


def test_report_picks_cheapest_model_over_thresholds():
    def mk(model, cost, passed):
        s = {
            "n": 17,
            "corrette": 16,
            "con_fonte_o_rifiuto": 17,
            "cifre_senza_riscontro": 0,
            "costo_usd": cost,
            "latenza_media_s": 2.0,
            "superata": passed,
            "usage": {"input": 10, "output": 1, "cache_read": 0, "cache_write": 0},
        }
        return {"model": model, "date": "2026-11-26", "summary": s, "rows": []}

    runs = [mk("caro", 2.0, True), mk("economico-sotto", 0.1, False), mk("medio", 0.5, True)]
    text = run.render_report(runs, config.PRICES_USD_PER_MTOK, config.PRICES_DATE, 5.0, 2.6)
    assert "Scelta: medio." in text
    assert "2.6000 dollari su un tetto di 5.00" in text
