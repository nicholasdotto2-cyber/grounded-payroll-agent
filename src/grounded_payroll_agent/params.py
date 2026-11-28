"""R6, R8: parametri numerici con frase citata, righe multiple e conflitto."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import date
from pathlib import Path

import yaml

from grounded_payroll_agent import config


@dataclass
class Param:
    name: str
    value: float
    unit: str
    valid_from: date
    valid_to: date | None
    source: str
    ref: str
    quote: str
    value_written: str | None = None

    def valid_on(self, day: date) -> bool:
        return self.valid_from <= day and (self.valid_to is None or day <= self.valid_to)


def load_params(path: Path = config.PARAMS_FILE) -> list[Param]:
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    return [
        Param(
            name=p["nome"],
            value=float(p["valore"]),
            unit=p["unita"],
            valid_from=p["valido_dal"],
            valid_to=p.get("valido_al"),
            source=p["fonte"],
            ref=p["riferimento"],
            quote=p["frase"],
            value_written=p.get("valore_scritto"),
        )
        for p in raw["parametri"]
    ]


def format_value(value: float) -> str:
    """122295.0 -> "122.295,00"; 58.13 -> "58,13"; 4.0 -> "4"; 13.5 -> "13,5"."""
    if value == int(value) and value < 1000:
        return str(int(value))
    decimals = 2 if value >= 1000 or round(value, 1) != value else 1
    text = f"{value:,.{decimals}f}"
    return text.replace(",", "_").replace(".", ",").replace("_", ".")


def source_urls() -> dict[tuple[str, str | None], str]:
    """URL di ogni fonte (chiave (id, None)) e di ogni suo articolo (chiave (id, etichetta))."""
    from grounded_payroll_agent.sources import load_sources

    urls: dict[tuple[str, str | None], str] = {}
    for s in load_sources():
        urls[(s.id, None)] = s.url
        urls.update({(s.id, a.label): a.url for a in s.articles})
    return urls


def article_url(urls: dict[tuple[str, str | None], str], source: str, ref: str) -> str:
    """URL dell'articolo citato ("Art. 10, comma 1" usa quello di "Art. 10"), altrimenti quello della fonte."""
    article = ref.split(",")[0].strip()
    return urls.get((source, ref)) or urls.get((source, article)) or urls[(source, None)]


def get_parameter(name: str, day: date, params: list[Param] | None = None) -> dict:
    """Tutte le righe di `name` valide alla data `day`. `conflict` è vero se i valori sono diversi."""
    params = load_params() if params is None else params
    urls = source_urls()
    known = sorted({p.name for p in params})
    if name not in known:
        return {
            "name": name,
            "date": day.isoformat(),
            "found": False,
            "rows": [],
            "conflict": False,
            "error": f"Parametro sconosciuto: {name}. Nomi validi: {', '.join(known)}",
        }
    rows = [p for p in params if p.name == name and p.valid_on(day)]
    out = []
    for p in rows:
        row = asdict(p)
        row["valid_from"] = p.valid_from.isoformat()
        row["valid_to"] = p.valid_to.isoformat() if p.valid_to else None
        row["value_text"] = format_value(p.value)
        row["url"] = article_url(urls, p.source, p.ref)
        out.append(row)
    result = {
        "name": name,
        "date": day.isoformat(),
        "found": bool(rows),
        "rows": out,
        "conflict": len({p.value for p in rows}) > 1,
    }
    if not rows:
        result["error"] = f"Nessun valore di {name} in vigore al {day.isoformat()} nel corpus."
    return result


def parameter_names(params: list[Param] | None = None) -> list[str]:
    params = load_params() if params is None else params
    return sorted({p.name for p in params})
