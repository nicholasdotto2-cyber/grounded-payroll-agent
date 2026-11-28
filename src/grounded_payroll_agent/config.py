"""Percorsi, variabili d'ambiente, modello e prezzi."""

from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

SOURCES_FILE = ROOT / "fonti.yaml"
KB_DIR = ROOT / "kb"
TEXTS_DIR = KB_DIR / "testi"
VERSIONS_DIR = KB_DIR / "versioni"
PARAMS_FILE = KB_DIR / "parametri.yaml"
COMPANY_FILE = ROOT / "data" / "azienda_demo.json"
QUESTIONS_FILE = ROOT / "evals" / "domande.yaml"
REPORT_FILE = ROOT / "evals" / "report.md"

EMBED_MODEL = "sentence-transformers/paraphrase-multilingual-mpnet-base-v2"
EMBED_DIM = 768
COLLECTION = "norme"

# Scelto con la valutazione di evals/report.md (27/11/2026): il più economico che supera le soglie di D4.
MODEL = "claude-haiku-5-5"
# R10: 2 nuovi tentativi, quindi 3 chiamate in tutto.
MODEL_MAX_RETRIES = 2
MODEL_TIMEOUT_S = 60
# Stesso effort per i tre modelli della valutazione, così il confronto è alla pari.
MODEL_EFFORT = {"claude-opus-5-5": "medium", "claude-sonnet-5-5": "medium", "claude-haiku-5-5": "medium"}

# D8. Dollari per milione di token.
# Fonte: https://platform.claude.com/docs/en/about-claude/pricing (letta il 26/11/2026).
# Haiku 5.5: prezzi dei prompt fino a 100.000 token (oltre, la pagina dà una fascia più cara).
PRICES_USD_PER_MTOK = {
    "claude-haiku-5-5": {
        "input": 0.10,
        "output": 0.50,
        "cache_write_5m": 0.125,
        "cache_write_1h": 0.20,
        "cache_read": 0.01,
    },
    "claude-sonnet-5-5": {
        "input": 2.0,
        "output": 10.0,
        "cache_write_5m": 2.50,
        "cache_write_1h": 4.0,
        "cache_read": 0.10,
    },
    "claude-opus-5-5": {
        "input": 4.0,
        "output": 20.0,
        "cache_write_5m": 5.0,
        "cache_write_1h": 8.0,
        "cache_read": 0.20,
    },
}
PRICES_DATE = "2026-11-26"


def load_env(path: Path = ROOT / ".env") -> None:
    """Carica le variabili di `.env` (righe CHIAVE=valore) senza sovrascrivere quelle già impostate."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def qdrant_path() -> Path:
    """Cartella dell'indice Qdrant locale (`PAYROLL_QDRANT_PATH`, default `.qdrant`)."""
    return Path(os.environ.get("PAYROLL_QDRANT_PATH", ROOT / ".qdrant"))


def embed_cache() -> Path:
    """Cartella del modello di embedding (`PAYROLL_EMBED_CACHE`, default `.cache/fastembed`)."""
    return Path(os.environ.get("PAYROLL_EMBED_CACHE", ROOT / ".cache" / "fastembed"))
