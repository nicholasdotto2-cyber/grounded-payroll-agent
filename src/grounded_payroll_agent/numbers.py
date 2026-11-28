"""R14, D3: ogni cifra della risposta (valori, percentuali, durate) deve esistere nelle prove. Date, anni e riferimenti di legge non si controllano."""

from __future__ import annotations

import json
import re
from collections.abc import Iterable

MONTHS = "gennaio|febbraio|marzo|aprile|maggio|giugno|luglio|agosto|settembre|ottobre|novembre|dicembre"

# Una cifra seguita da un'unità è un valore, non un riferimento né un anno: si controlla sempre.
_UNIT = r"\s*(?:%|°|€|euro\b|giorn|settiman|mes[ei]\b|or[ae]\b)"
_REF_TAIL = rf"(?:\s*(?:,|e)\s*\d+(?:-?(?:bis|ter|quater))?(?!\d|{_UNIT}))*"

# D3: date, anni da soli e riferimenti di legge non si controllano.
_DAY = r"(?:0?[1-9]|[12]\d|3[01])"
_MONTH = r"(?:0?[1-9]|1[0-2])"
_SKIP = [
    rf"\b{_DAY}([-.]){_MONTH}\1\d{{4}}\b",
    rf"\b{_DAY}/{_MONTH}\b(?!/)",
    rf"\b\d{{1,2}}°?\s+(?:{MONTHS})(?:\s+\d{{4}})?\b",
    r"\b\d{1,2}/\d{1,2}/\d{2,4}\b",
    r"\b\d{4}-\d{2}-\d{2}\b",
    # Al singolare un solo numero ("art. 10, 4 settimane": il 4 si controlla); al plurale una lista.
    r"\b(?:art\.|articolo)\s*\d+(?:-?(?:bis|ter|quater))?",
    rf"\b(?:artt\.|articoli)\s*\d+(?:-?(?:bis|ter|quater))?{_REF_TAIL}",
    r"\b(?:comma|c\.)\s*\d+(?:-?(?:bis|ter))?",
    rf"\bcommi\s*\d+(?:-?(?:bis|ter))?{_REF_TAIL}",
    r"\b(?:n\.|numero)\s*\d+(?:/\d{4})?",
    r"\b(?:paragrafo|par\.)\s*\d+",
    r"\b\d+/\d{4}\b",
    rf"(?<![\d.,])(?:19|20)\d{{2}}(?![\d%°]|,\d|\.\d{{3}}|{_UNIT})",
]
_SKIP_RE = re.compile("|".join(f"(?:{p})" for p in _SKIP), re.IGNORECASE)
_NUM_RE = re.compile(r"(?<![\w.,])(\d{1,3}(?:\.\d{3})+(?:,\d+)?|\d+(?:,\d+)?)(\s?%|°)?")

_UNITS = [
    "",
    "uno",
    "due",
    "tre",
    "quattro",
    "cinque",
    "sei",
    "sette",
    "otto",
    "nove",
    "dieci",
    "undici",
    "dodici",
    "tredici",
    "quattordici",
    "quindici",
    "sedici",
    "diciassette",
    "diciotto",
    "diciannove",
]
_TENS = ["", "", "venti", "trenta", "quaranta", "cinquanta", "sessanta", "settanta", "ottanta", "novanta"]
_ORD = ["", "primo", "secondo", "terzo", "quarto", "quinto", "sesto", "settimo", "ottavo", "nono", "decimo"]


def cardinal_word(n: int) -> str:
    """Numero in parole, da 1 a 999 (forma usata nei testi di legge: 'ventiquattro', 'quattrocento')."""
    if n < 20:
        return _UNITS[n]
    if n < 100:
        tens, unit = divmod(n, 10)
        word = _TENS[tens]
        if unit in (1, 8):
            word = word[:-1]
        return word + _UNITS[unit]
    hundreds, rest = divmod(n, 100)
    head = "cento" if hundreds == 1 else _UNITS[hundreds] + "cento"
    if rest // 10 == 8:
        head = head[:-1]
    return head + (cardinal_word(rest) if rest else "")


def ordinal_word(n: int) -> str:
    if n <= 10:
        return _ORD[n]
    word = cardinal_word(n)
    if word.endswith("tre"):
        return word + "esimo"
    return word[:-1] + "esimo"


def to_number(raw: str) -> float:
    return float(raw.replace(".", "").replace(",", "."))


def extract_numbers(text: str) -> list[tuple[str, float]]:
    """Le cifre da controllare, senza date, anni e riferimenti di legge."""
    cleaned = _SKIP_RE.sub(" ", text)
    return [(m.group(0).strip(), to_number(m.group(1))) for m in _NUM_RE.finditer(cleaned)]


def _words(text: str) -> set[str]:
    return set(re.findall(r"[a-zàèéìòù]+", text.lower()))


# Metadati dell'output degli strumenti: le loro cifre (date, URL, punteggi, titoli) non sono prove.
_METADATA_KEYS = {"url", "valid_from", "valid_to", "date", "score", "ref", "title"}


def _strings(value) -> list[str]:
    if isinstance(value, dict):
        return [s for k, v in value.items() if k not in _METADATA_KEYS for s in _strings(v)]
    if isinstance(value, list):
        return [s for v in value for s in _strings(v)]
    return [str(value)]


def _plain(text: str) -> str:
    """L'output degli strumenti è JSON: si leggono le stringhe decodificate, non il testo con \\n e \\u."""
    try:
        return "\n".join(_strings(json.loads(text)))
    except ValueError:
        return text


def check_numbers(answer: str, evidence: Iterable[str]) -> dict:
    """`ok` è vero se ogni cifra della risposta è nelle prove, come cifra o come parola."""
    evidence_text = "\n".join(_plain(e) for e in evidence)
    known = {value for _, value in extract_numbers_all(evidence_text)}
    words = _words(evidence_text)
    checked, unsupported = [], []
    for raw, value in extract_numbers(answer):
        checked.append(raw)
        if value in known:
            continue
        if value == int(value) and 0 < value < 1000:
            n = int(value)
            if cardinal_word(n) in words or ordinal_word(n) in words:
                continue
        unsupported.append(raw)
    return {"ok": not unsupported, "checked": checked, "unsupported": unsupported}


def extract_numbers_all(text: str) -> list[tuple[str, float]]:
    """Tutte le cifre delle prove, comprese quelle dentro date e riferimenti."""
    return [(m.group(0), to_number(m.group(1))) for m in _NUM_RE.finditer(text)]
