"""R11, R14 senza API: frase finale, rifiuto per cifre senza riscontro, costo."""

from datetime import date

from langchain_core.messages import AIMessage, ToolMessage

from grounded_payroll_agent.agent import DISCLAIMER, Answer, SourceRef, cost_usd, finalize

SRC = SourceRef(source_id="inps-circ-6-2026", ref="paragrafo 40", url="https://www.inps.it/x.pdf")
TOOL = ToolMessage(
    content='{"rows": [{"value_text": "122.295,00", "quote": "Massimale annuo 122.295,00"}]}',
    tool_call_id="1",
    name="get_parameter",
)


def _answer(text):
    return Answer(answer=text, sources=[SRC], valid_on="2026-11-26", refused=False)


def test_supported_answer_ends_with_disclaimer():
    r = finalize("q", date(2026, 11, 26), _answer("Il massimale 2026 è 122.295,00 euro."), [TOOL])
    assert not r.refused
    assert r.text.endswith(DISCLAIMER)
    assert "inps-circ-6-2026, paragrafo 40: https://www.inps.it/x.pdf" in r.text


def test_unsupported_number_becomes_a_refusal():
    r = finalize("q", date(2026, 11, 26), _answer("Il massimale 2026 è 125.000,00 euro."), [TOOL])
    assert r.refused
    assert "125.000,00" in r.answer.refusal_reason
    assert "125.000" not in r.answer.answer


def test_model_refusal_without_structured_output():
    msg = AIMessage(content="", response_metadata={"stop_reason": "refusal"})
    r = finalize("q", date(2026, 11, 26), None, [msg])
    assert r.refused and "rifiutato" in r.answer.refusal_reason


def test_cost_counts_cache_apart():
    usage = {"input": 1_000_000, "output": 100_000, "cache_read": 500_000, "cache_write": 100_000}
    # 400k nuovi x 4 + 500k letti x 0,20 + 100k scritti x 5 + 100k in uscita x 20, per milione
    assert round(cost_usd(usage, "claude-opus-5-5"), 4) == round(1.6 + 0.1 + 0.5 + 2.0, 4)


def test_structured_response_message_is_not_evidence():
    """Senza output strutturato nativo (Haiku 5.5) l'agente aggiunge un ToolMessage con la risposta stessa:
    le sue cifre non sono prove, contano solo gli strumenti MCP."""
    echo = ToolMessage(
        content="Returning structured response: answer='Il massimale 2026 è 125.000,00 euro.'",
        tool_call_id="2",
        name="Answer",
    )
    r = finalize("q", date(2026, 11, 26), _answer("Il massimale 2026 è 125.000,00 euro."), [TOOL, echo])
    assert r.refused
    assert "125.000,00" in r.answer.refusal_reason


def test_numbers_of_the_question_count_as_evidence():
    """Decisione 9: una cifra ripetuta dalla domanda non blocca la risposta."""
    r = finalize(
        "Qual è l'aliquota oltre 50.000 euro nel 2027?",
        date(2027, 3, 1),
        _answer("Per i redditi oltre 50.000 euro la norma è abrogata."),
        [TOOL],
    )
    assert not r.refused, r.answer.refusal_reason
