"""R11-R15 con l'API vera: 3 domande fisse (un parametro, una regola, un dipendente). Serve ANTHROPIC_API_KEY."""

import asyncio
from datetime import date

import pytest

from grounded_payroll_agent.agent import DISCLAIMER, ask_many

pytestmark = pytest.mark.live

QUESTIONS = [
    ("Qual è il massimale annuo della base contributiva INPS per il 2026?", "inps-circ-6-2026", "122.295"),
    ("Quante settimane di ferie retribuite spettano come minimo a un lavoratore?", "dlgs-66-2003", "4"),
    ("Quante ferie spettano ad Anna Esempio?", "dlgs-66-2003", "4"),
]


@pytest.fixture(scope="module")
def results():
    return asyncio.run(ask_many([(q, date(2026, 11, 26)) for q, _, _ in QUESTIONS]))


@pytest.mark.parametrize("i", range(len(QUESTIONS)))
def test_full_schema_and_number_check(results, i):
    _, source, value = QUESTIONS[i]
    r = results[i]
    assert r.error is None, r.error
    assert not r.refused, r.text
    assert r.number_check["ok"], r.number_check
    assert value in r.answer.answer
    assert source in {s.source_id for s in r.answer.sources}
    assert all(s.url.startswith("https://") for s in r.answer.sources)
    assert r.answer.valid_on == "2026-11-26"
    assert r.text.endswith(DISCLAIMER)
