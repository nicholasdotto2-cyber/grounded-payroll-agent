"""R11-R15: agente LangChain con gli strumenti MCP, schema della risposta e controllo dei numeri."""

from __future__ import annotations

import os
import sys
import time
from dataclasses import dataclass, field
from datetime import date

from fastmcp.client.transports import StdioTransport
from langchain.agents import create_agent
from langchain_anthropic import ChatAnthropic
from langchain_anthropic.middleware import AnthropicPromptCachingMiddleware
from langchain_core._api import suppress_langchain_beta_warning
from langchain_core.messages import AIMessage, ToolMessage
from pydantic import BaseModel, Field

from grounded_payroll_agent import config
from grounded_payroll_agent.numbers import check_numbers
from grounded_payroll_agent.params import parameter_names

with suppress_langchain_beta_warning():
    from langchain.mcp import MCPAdapter

DISCLAIMER = "Da validare con il consulente del lavoro."
# Solo l'output di questi strumenti conta come prova per R14. Senza output strutturato nativo l'agente
# aggiunge un ToolMessage con la risposta stessa: le sue cifre non sono prove.
EVIDENCE_TOOLS = {"search_norms", "get_parameter", "get_employee"}


class SourceRef(BaseModel):
    source_id: str = Field(description="id della fonte, come nel risultato dello strumento")
    ref: str = Field(description="articolo o paragrafo, come nel risultato dello strumento")
    url: str = Field(description="URL della fonte, come nel risultato dello strumento")


class Answer(BaseModel):
    answer: str = Field(description="la risposta in italiano, breve, senza la frase finale sul consulente")
    sources: list[SourceRef] = Field(
        description="le fonti usate; vuoto solo se refused è vero e non c'è fonte"
    )
    valid_on: str = Field(description="la data di riferimento della risposta, AAAA-MM-GG")
    refused: bool = Field(description="vero se nessuna fonte del corpus risponde")
    refusal_reason: str | None = Field(default=None, description="perché non rispondi, se refused è vero")
    conflicts: list[str] = Field(
        default_factory=list, description="una riga per ogni contraddizione tra fonti, con i due valori"
    )


SYSTEM_PROMPT = """Sei un assistente su paghe e lavoro in Italia. Rispondi solo con le informazioni restituite dagli \
strumenti: non usare ciò che sai a memoria, nemmeno per completare.

Regole:
1. Valori numerici (massimali, minimali, soglie, aliquote, limiti, durate, percentuali): chiama get_parameter con la \
data di riferimento. Nomi validi: {names}.
2. Regole e condizioni: chiama search_norms con la data di riferimento.
3. Dati di un dipendente o ferie di una persona: chiama get_employee. Il testo del contratto collettivo non è nel \
corpus: se la domanda chiede un dettaglio del contratto collettivo, rifiuta e spiega perché.
4. Se get_parameter restituisce conflict vero, oppure due fonti danno valori diversi, scrivi la contraddizione in \
conflicts e cita entrambe le fonti. Dai un valore solo se una norma primaria (una legge nel corpus) lo fissa, e dillo.
5. Se nessuno strumento restituisce una fonte valida alla data, o se una norma dice che la disposizione è abrogata \
alla data, imposta refused a vero e spiega il motivo in refusal_reason. Se c'è una norma che abroga, citala.
6. Domande fuori da paghe e lavoro: rifiuta senza chiamare strumenti.
7. Ogni cifra della risposta deve comparire nell'output di uno strumento. Non fare calcoli che producono cifre nuove.
8. Le fonti in sources sono copiate dai risultati degli strumenti (source_id, ref, url).

Data di riferimento: {day}, salvo che la domanda indichi un'altra data: in quel caso usa quella."""


@dataclass
class Result:
    question: str
    day: date
    answer: Answer | None
    text: str
    refused: bool
    number_check: dict
    tool_calls: list[str] = field(default_factory=list)
    usage: dict = field(default_factory=dict)
    latency_s: float = 0.0
    error: str | None = None


def server_transport() -> StdioTransport:
    env = {k: v for k, v in os.environ.items() if k.startswith(("PAYROLL_", "HF_"))}
    env["PYTHONUTF8"] = "1"
    return StdioTransport(
        command=sys.executable, args=["-m", "grounded_payroll_agent.mcp_server"], env=env, keep_alive=False
    )


def make_model(model: str = config.MODEL) -> ChatAnthropic:
    kwargs = {"effort": config.MODEL_EFFORT[model]} if config.MODEL_EFFORT.get(model) else {}
    return ChatAnthropic(
        model=model, max_retries=config.MODEL_MAX_RETRIES, timeout=config.MODEL_TIMEOUT_S, **kwargs
    )


def make_agent(tools, day: date, model: str = config.MODEL):
    prompt = SYSTEM_PROMPT.format(names=", ".join(parameter_names()), day=day.isoformat())
    return create_agent(
        make_model(model),
        tools,
        system_prompt=prompt,
        response_format=Answer,
        middleware=[AnthropicPromptCachingMiddleware(ttl="5m")],
    )


def _usage(messages) -> dict:
    total = {"input": 0, "output": 0, "cache_read": 0, "cache_write": 0}
    for m in messages:
        if isinstance(m, AIMessage) and m.usage_metadata:
            u = m.usage_metadata
            details = u.get("input_token_details", {}) or {}
            write = details.get("ephemeral_5m_input_tokens", 0) + details.get(
                "ephemeral_1h_input_tokens", 0
            ) or details.get("cache_creation", 0)
            total["input"] += u.get("input_tokens", 0)
            total["output"] += u.get("output_tokens", 0)
            total["cache_read"] += details.get("cache_read", 0)
            total["cache_write"] += write
    return total


def cost_usd(usage: dict, model: str = config.MODEL) -> float:
    """Costo in dollari. input_tokens di LangChain comprende già cache_read e cache_write."""
    p = config.PRICES_USD_PER_MTOK[model]
    fresh = usage["input"] - usage["cache_read"] - usage["cache_write"]
    return (
        fresh * p["input"]
        + usage["cache_read"] * p["cache_read"]
        + usage["cache_write"] * p["cache_write_5m"]
        + usage["output"] * p["output"]
    ) / 1_000_000


def _was_refused_by_model(messages) -> bool:
    return any(
        isinstance(m, AIMessage) and m.response_metadata.get("stop_reason") == "refusal" for m in messages
    )


def finalize(question: str, day: date, answer: Answer | None, messages) -> Result:
    """R14 e la frase finale. Se una cifra non ha riscontro, la risposta non esce."""
    tool_outputs = [
        m.text if hasattr(m, "text") else str(m.content)
        for m in messages
        if isinstance(m, ToolMessage) and m.name in EVIDENCE_TOOLS
    ]
    calls = [c["name"] for m in messages if isinstance(m, AIMessage) for c in (m.tool_calls or [])]
    if answer is None:
        reason = (
            "Il modello ha rifiutato la richiesta."
            if _was_refused_by_model(messages)
            else "Il modello non ha prodotto una risposta nello schema richiesto."
        )
        answer = Answer(answer="", sources=[], valid_on=day.isoformat(), refused=True, refusal_reason=reason)
    # Decisione 9 di plan.md: anche le cifre della domanda sono prove (una cifra ripetuta dalla domanda non è inventata).
    check = check_numbers(answer.answer + "\n" + "\n".join(answer.conflicts), tool_outputs + [question])
    if not check["ok"]:
        answer = Answer(
            answer="",
            sources=answer.sources,
            valid_on=answer.valid_on,
            refused=True,
            refusal_reason="La risposta conteneva cifre senza riscontro nelle fonti: "
            + ", ".join(check["unsupported"])
            + ". Non la mostro.",
            conflicts=[],
        )
    return Result(
        question=question,
        day=day,
        answer=answer,
        text=render(answer),
        refused=answer.refused,
        number_check=check,
        tool_calls=calls,
        usage=_usage(messages),
    )


def render(a: Answer) -> str:
    lines = [f"Non posso rispondere: {a.refusal_reason}" if a.refused else a.answer]
    for c in a.conflicts:
        lines.append(f"Contraddizione tra fonti: {c}")
    if a.sources:
        lines.append("Fonti:")
        lines += [f"- {s.source_id}, {s.ref}: {s.url}" for s in a.sources]
    lines.append(f"Valida al: {a.valid_on}")
    lines.append(DISCLAIMER)
    return "\n".join(lines)


async def ask_many(questions: list[tuple[str, date]], model: str = config.MODEL) -> list[Result]:
    """Una connessione MCP per tutte le domande. Ogni domanda ha il suo agente (la data va nel prompt)."""
    config.load_env()
    results = []
    async with MCPAdapter(server_transport()) as adapter:
        tools = await adapter.list_tools()
        for question, day in questions:
            start = time.perf_counter()
            try:
                out = await make_agent(tools, day, model).ainvoke(
                    {"messages": [{"role": "user", "content": question}]}
                )
                res = finalize(question, day, out.get("structured_response"), out["messages"])
            except Exception as err:  # noqa: BLE001 - la valutazione registra l'errore e continua
                res = Result(
                    question=question,
                    day=day,
                    answer=None,
                    refused=True,
                    number_check={},
                    text=f"Errore: {type(err).__name__}: {err}\n{DISCLAIMER}",
                    error=str(err),
                )
            res.latency_s = round(time.perf_counter() - start, 2)
            results.append(res)
    return results
