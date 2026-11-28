"""R3, R4, R5: divisione dei testi in parti con metadati, versioni con hash, confronto delle versioni."""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from grounded_payroll_agent import config
from grounded_payroll_agent.sources import Source

MAX_CHARS = 1200
OPEN_END = 99991231


def day_int(d: date | None) -> int:
    """Data come intero AAAAMMGG; una data assente vale 99991231 (nessuna scadenza)."""
    return OPEN_END if d is None else d.year * 10000 + d.month * 100 + d.day


@dataclass
class Chunk:
    source_id: str
    title: str
    ref: str
    url: str
    valid_from: int
    valid_to: int
    version: str
    text: str

    def embed_text(self) -> str:
        return f"{self.title} - {self.ref}: {self.text}"


def parse_text_file(text: str) -> tuple[list[tuple[str, str]], list[str]]:
    """Restituisce (articoli, paragrafi). Gli articoli sono le sezioni "## "; senza sezioni, i paragrafi."""
    body = "\n".join(line for line in text.splitlines() if not line.startswith("# "))
    if "\n## " in "\n" + body:
        parts = re.split(r"^## (.+)$", body, flags=re.MULTILINE)
        return [(parts[i].strip(), parts[i + 1].strip()) for i in range(1, len(parts), 2)], []
    return [], [p.strip() for p in re.split(r"\n\s*\n", body) if p.strip()]


def split_long(text: str, max_chars: int = MAX_CHARS) -> list[str]:
    """Divide un testo lungo per frasi, in pezzi di al massimo max_chars (una frase più lunga resta intera)."""
    if len(text) <= max_chars:
        return [text]
    sentences = re.split(r"(?<=[.;:])\s+", text)
    out, cur = [], ""
    for s in sentences:
        if cur and len(cur) + 1 + len(s) > max_chars:
            out.append(cur)
            cur = s
        else:
            cur = f"{cur} {s}".strip()
    if cur:
        out.append(cur)
    return out


def make_chunks(src: Source, text: str, version: str, max_chars: int = MAX_CHARS) -> list[Chunk]:
    articles, paragraphs = parse_text_file(text)
    urls = {a.label: a.url for a in src.articles}
    base = {
        "source_id": src.id,
        "title": src.title,
        "valid_from": day_int(src.valid_from),
        "valid_to": day_int(src.valid_to),
        "version": version,
    }
    chunks = []
    for label, body in articles:
        url = urls.get(label, src.url)
        chunks += [Chunk(ref=label, url=url, text=piece, **base) for piece in split_long(body, max_chars)]
    group, start = [], 1
    for i, para in enumerate(paragraphs, start=1):
        if group and sum(len(g) + 1 for g in group) + len(para) > max_chars:
            chunks.append(Chunk(ref=f"paragrafo {start}", url=src.url, text="\n".join(group), **base))
            group, start = [], i
        group.append(para)
    if group:
        chunks.append(Chunk(ref=f"paragrafo {start}", url=src.url, text="\n".join(group), **base))
    return [c for big in chunks for c in _resplit(big, max_chars)]


def _resplit(c: Chunk, max_chars: int) -> list[Chunk]:
    if len(c.text) <= max_chars:
        return [c]
    return [Chunk(**{**c.__dict__, "text": piece}) for piece in split_long(c.text, max_chars)]


def file_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def text_hashes(sources: list[Source], texts_dir: Path = config.TEXTS_DIR) -> dict[str, str]:
    return {
        s.id: file_hash(texts_dir / f"{s.id}.txt") for s in sources if (texts_dir / f"{s.id}.txt").exists()
    }


def write_version(hashes: dict[str, str], day: date, versions_dir: Path = config.VERSIONS_DIR) -> Path:
    versions_dir.mkdir(parents=True, exist_ok=True)
    path = versions_dir / f"{day.isoformat()}.json"
    payload = {"data": day.isoformat(), "algoritmo": "sha256", "fonti": dict(sorted(hashes.items()))}
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    return path


def latest_version(versions_dir: Path = config.VERSIONS_DIR) -> dict | None:
    files = sorted(versions_dir.glob("*.json"))
    return json.loads(files[-1].read_text(encoding="utf-8")) if files else None


def compare_versions(old: dict[str, str], new: dict[str, str]) -> dict[str, list[str]]:
    """R5: fonti nuove, cambiate e sparite."""
    return {
        "nuove": sorted(set(new) - set(old)),
        "cambiate": sorted(k for k in set(old) & set(new) if old[k] != new[k]),
        "sparite": sorted(set(old) - set(new)),
    }
