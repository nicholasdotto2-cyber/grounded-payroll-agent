"""R10: nuovi tentativi con attese crescenti, al massimo 3 tentativi, errore leggibile alla fine."""

from __future__ import annotations

import time
from collections.abc import Callable

import httpx
from tenacity import RetryError, Retrying, retry_if_exception, stop_after_attempt, wait_exponential

MAX_ATTEMPTS = 3


class RetryableError(Exception):
    """Errore temporaneo: si può riprovare (429, 500, risposta lenta)."""


class ExternalError(Exception):
    """Errore dopo l'ultimo tentativo. Il messaggio dice cosa non è stato letto e perché."""


def _is_retryable(exc: BaseException) -> bool:
    if isinstance(exc, RetryableError | httpx.TransportError):
        return True
    if isinstance(exc, httpx.HTTPStatusError):
        return exc.response.status_code == 429 or exc.response.status_code >= 500
    return False


def _reason(exc: BaseException) -> str:
    if isinstance(exc, httpx.HTTPStatusError):
        return f"HTTP {exc.response.status_code}"
    return f"{type(exc).__name__}: {exc}"


def call_with_retry[T](
    fn: Callable[[], T],
    what: str,
    *,
    base_wait: float = 1.0,
    sleep: Callable[[float], None] = time.sleep,
) -> T:
    """Chiama `fn` fino a 3 volte. Attese crescenti: base_wait, 2 x base_wait (massimo 8 secondi).

    Un errore non temporaneo (per esempio HTTP 404) non si riprova.
    Dopo l'ultimo errore solleva ExternalError: "Non ho letto <what>: <motivo>".
    """
    retrying = Retrying(
        stop=stop_after_attempt(MAX_ATTEMPTS),
        wait=wait_exponential(multiplier=base_wait, min=base_wait, max=8),
        retry=retry_if_exception(_is_retryable),
        sleep=sleep,
    )
    try:
        return retrying(fn)
    except RetryError as err:
        last = err.last_attempt.exception()
        raise ExternalError(f"Non ho letto {what}: {_reason(last)} dopo {MAX_ATTEMPTS} tentativi.") from last
    except Exception as exc:
        raise ExternalError(f"Non ho letto {what}: {_reason(exc)}.") from exc
