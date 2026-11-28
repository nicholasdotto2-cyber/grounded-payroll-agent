"""R10: 3 tentativi, attese crescenti, errore leggibile."""

import httpx
import pytest

from grounded_payroll_agent.retry import ExternalError, RetryableError, call_with_retry


def _status_error(code: int) -> httpx.HTTPStatusError:
    req = httpx.Request("GET", "https://example.org")
    return httpx.HTTPStatusError("err", request=req, response=httpx.Response(code, request=req))


def test_succeeds_on_third_attempt_with_growing_waits():
    calls, waits = [], []

    def fn():
        calls.append(1)
        if len(calls) < 3:
            raise _status_error(429)
        return "ok"

    assert call_with_retry(fn, "la fonte X", base_wait=1.0, sleep=waits.append) == "ok"
    assert len(calls) == 3
    assert waits == sorted(waits) and waits[0] < waits[1]


def test_gives_readable_error_after_three_attempts():
    calls = []

    def fn():
        calls.append(1)
        raise RetryableError("risposta lenta")

    with pytest.raises(
        ExternalError, match=r"Non ho letto la fonte X: RetryableError: risposta lenta dopo 3"
    ):
        call_with_retry(fn, "la fonte X", sleep=lambda s: None)
    assert len(calls) == 3


def test_does_not_retry_404():
    calls = []

    def fn():
        calls.append(1)
        raise _status_error(404)

    with pytest.raises(ExternalError, match="HTTP 404"):
        call_with_retry(fn, "la fonte X", sleep=lambda s: None)
    assert len(calls) == 1
