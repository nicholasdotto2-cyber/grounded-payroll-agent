"""R9: API finta dell'azienda inventata, con errori simulati e ferie minime di legge (D2)."""

from __future__ import annotations

import json
import os
import random
import time
from datetime import date
from pathlib import Path

from grounded_payroll_agent import config
from grounded_payroll_agent.params import get_parameter
from grounded_payroll_agent.retry import ExternalError, RetryableError, call_with_retry

SLOW_S = 0.2
CONTRACT_NOTE = "Il contratto collettivo può prevedere di più: il suo testo non è nel corpus."


def parse_faults(spec: str) -> dict[str, float]:
    """`"429:0.2,500:0.1,slow:0.1"` -> probabilità per tipo di errore."""
    faults = {}
    for part in filter(None, (p.strip() for p in spec.split(","))):
        kind, prob = part.split(":")
        if kind not in {"429", "500", "slow"}:
            raise ValueError(f"errore simulato sconosciuto: {kind}")
        faults[kind] = float(prob)
    return faults


class FakeCompanyAPI:
    """Legge data/azienda_demo.json. Con PAYROLL_FAKE_FAULTS restituisce a caso 429, 500 o risposte lente."""

    def __init__(self, path: Path = config.COMPANY_FILE, faults: str | None = None, seed: int | None = None):
        self.data = json.loads(path.read_text(encoding="utf-8"))
        self.faults = parse_faults(
            faults if faults is not None else os.environ.get("PAYROLL_FAKE_FAULTS", "")
        )
        env_seed = os.environ.get("PAYROLL_FAKE_SEED")
        self.rng = random.Random(seed if seed is not None else (int(env_seed) if env_seed else None))

    def _maybe_fail(self) -> None:
        roll = self.rng.random()
        edge = 0.0
        for kind, prob in self.faults.items():
            edge += prob
            if roll < edge:
                if kind == "slow":
                    time.sleep(SLOW_S)
                    raise RetryableError("risposta lenta, oltre il tempo massimo")
                raise RetryableError(f"HTTP {kind}")

    def find_employee(self, name: str) -> dict | None:
        self._maybe_fail()
        key = name.strip().lower()
        for emp in self.data["dipendenti"]:
            if key in (emp["id"].lower(), emp["nome"].lower()):
                return emp
        return None


def get_employee(
    name: str, api: FakeCompanyAPI | None = None, day: date | None = None, sleep=time.sleep
) -> dict:
    """Dati del dipendente, contratto dell'azienda e ferie minime di legge con la citazione."""
    api = api or FakeCompanyAPI()
    try:
        emp = call_with_retry(
            lambda: api.find_employee(name),
            f"i dati del dipendente {name!r} dall'API dell'azienda",
            base_wait=0.5,
            sleep=sleep,
        )
    except ExternalError as err:
        return {"found": False, "error": str(err)}
    if emp is None:
        return {"found": False, "error": f"Dipendente non trovato nell'azienda: {name}."}
    ferie = get_parameter("ferie_minime_annue", day or date.today())
    if not ferie["rows"]:
        return {"found": False, "error": ferie.get("error", "Ferie minime di legge non trovate nel corpus.")}
    row = ferie["rows"][0]
    return {
        "found": True,
        "azienda": api.data["azienda"]["nome"],
        "codice_contratto": api.data["azienda"]["codice_contratto"],
        "dipendente": emp,
        "ferie_minime_di_legge": {
            "valore": row["value_text"],
            "unita": row["unit"],
            "fonte": row["source"],
            "riferimento": row["ref"],
            "url": row["url"],
            "frase": row["quote"],
            "nota": CONTRACT_NOTE,
        },
    }
