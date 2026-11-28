"""R1, R2: legge fonti.yaml, scarica ogni fonte e la pulisce in testo."""

from __future__ import annotations

import io
import re
import time
import warnings
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

import httpx
import yaml
from bs4 import BeautifulSoup, XMLParsedAsHTMLWarning
from pypdf import PdfReader

from grounded_payroll_agent import config
from grounded_payroll_agent.retry import ExternalError, call_with_retry

# caricaArticolo di Normattiva risponde in XHTML: html.parser lo legge bene.
warnings.filterwarnings("ignore", category=XMLParsedAsHTMLWarning)

USER_AGENT = "grounded-payroll-agent/0.1 (progetto open source; download delle fonti ufficiali)"
PAUSE_S = 1.5
FORMATS = {"pdf", "html", "normattiva"}
KINDS = {"legge", "circolare", "scheda"}


@dataclass
class Article:
    label: str
    url: str
    commi: list[int] = field(default_factory=list)


@dataclass
class Source:
    id: str
    title: str
    kind: str
    format: str
    url: str
    valid_from: date
    valid_to: date | None = None
    selector: str | None = None
    warmup_url: str | None = None
    articles: list[Article] = field(default_factory=list)


def load_sources(path: Path = config.SOURCES_FILE) -> list[Source]:
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    sources = []
    for item in raw["fonti"]:
        src = Source(
            id=item["id"],
            title=item["titolo"],
            kind=item["tipo"],
            format=item["formato"],
            url=item["url"],
            valid_from=item["valido_dal"],
            valid_to=item.get("valido_al"),
            selector=item.get("selettore"),
            warmup_url=item.get("warmup_url"),
            articles=[
                Article(a["etichetta"], a["url"], a.get("commi", [])) for a in item.get("articoli", [])
            ],
        )
        if src.format not in FORMATS or src.kind not in KINDS:
            raise ValueError(f"{src.id}: formato o tipo non valido")
        if src.format == "normattiva" and not src.articles:
            raise ValueError(f"{src.id}: una fonte Normattiva elenca gli articoli")
        sources.append(src)
    if len({s.id for s in sources}) != len(sources):
        raise ValueError("id duplicati in fonti.yaml")
    return sources


def _clean(text: str) -> str:
    text = text.replace("\xa0", " ").replace("((", "").replace("))", "")
    return re.sub(r"[ \t]+", " ", text).strip()


def pdf_to_text(data: bytes) -> str:
    """Testo del PDF in paragrafi separati da una riga vuota."""
    raw = "\n".join(page.extract_text() or "" for page in PdfReader(io.BytesIO(data)).pages)
    paragraphs = [_clean(p.replace("\n", " ")) for p in re.split(r"\n\s*\n", raw)]
    return "\n\n".join(p for p in paragraphs if p)


_BLOCKS = ["p", "li", "h1", "h2", "h3", "h4", "tr"]


def html_to_text(data: bytes, selector: str | None) -> str:
    """Testo dei blocchi (paragrafi, voci di elenco, titoli, righe di tabella) in ogni elemento di `selector`."""
    soup = BeautifulSoup(data, "html.parser")
    roots = soup.select(selector) if selector else [soup.body]
    if not roots:
        raise ValueError(f"selettore {selector!r} non trovato nella pagina")
    for root in roots:
        for tag in root(["script", "style", "nav", "button"]):
            tag.decompose()
    out = []
    for el in (el for root in roots for el in root.find_all(_BLOCKS)):
        if el.find_parent(_BLOCKS) is not None:
            continue
        if el.name == "tr":
            text = " | ".join(_clean(c.get_text(" ", strip=True)) for c in el.find_all(["td", "th"]))
        else:
            text = _clean(el.get_text(" ", strip=True))
        if text and (not out or out[-1] != text):
            out.append(text)
    return "\n\n".join(out)


def normattiva_article_text(data: bytes) -> str:
    """Testo di un articolo da una pagina Normattiva (pagina dell'URN o caricaArticolo)."""
    soup = BeautifulSoup(data, "html.parser")
    root = soup.select_one("div.bodyTesto") or soup
    for tag in root(["script", "style"]):
        tag.decompose()
    return _clean(root.get_text(" ", strip=True))


def select_commi(text: str, commi: list[int]) -> str:
    """Solo i commi richiesti di un articolo lungo (per esempio il comma 9 di una legge di bilancio)."""
    parts = []
    for n in commi:
        start = re.search(rf"(?:^|\s){n}\. ", text)
        if start is None:
            raise ValueError(f"comma {n} non trovato")
        end = re.search(rf"\s{n + 1}\. ", text[start.end() :])
        stop = start.end() + end.start() if end else len(text)
        parts.append(text[start.start() : stop].strip())
    return "\n\n".join(parts)


Fetcher = Callable[[str], bytes]


def build_text(src: Source, fetch: Fetcher, pause: Callable[[], None] = lambda: None) -> str:
    """Contenuto di kb/testi/<id>.txt. Le sezioni "## " sono gli articoli."""
    lines = [f"# {src.title}", f"# {src.url}", ""]
    if src.format == "pdf":
        lines.append(pdf_to_text(fetch(src.url)))
    elif src.format == "html":
        lines.append(html_to_text(fetch(src.url), src.selector))
    else:
        if src.warmup_url:
            fetch(src.warmup_url)
            pause()
        for art in src.articles:
            text = normattiva_article_text(fetch(art.url))
            if art.commi:
                text = select_commi(text, art.commi)
            lines += [f"## {art.label}", text, ""]
            pause()
    return "\n".join(lines).strip() + "\n"


def http_fetcher(client: httpx.Client) -> Fetcher:
    def fetch(url: str) -> bytes:
        def once() -> bytes:
            resp = client.get(url)
            resp.raise_for_status()
            return resp.content

        return call_with_retry(once, url, base_wait=2.0)

    return fetch


def download_all(sources: list[Source], out_dir: Path = config.TEXTS_DIR) -> dict[str, str]:
    """Scarica e salva ogni fonte. Restituisce id -> esito. Una fonte che non si scarica non ferma le altre."""
    out_dir.mkdir(parents=True, exist_ok=True)
    results = {}
    with httpx.Client(headers={"User-Agent": USER_AGENT}, timeout=60, follow_redirects=True) as client:
        fetch = http_fetcher(client)
        for src in sources:
            try:
                text = build_text(src, fetch, pause=lambda: time.sleep(PAUSE_S))
            except (ExternalError, ValueError) as err:
                results[src.id] = f"non scaricata: {err}"
                continue
            (out_dir / f"{src.id}.txt").write_text(text, encoding="utf-8", newline="\n")
            results[src.id] = f"ok ({len(text)} caratteri)"
            time.sleep(PAUSE_S)
    return results
