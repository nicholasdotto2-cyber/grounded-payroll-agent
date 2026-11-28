"""R5 e chat: codici di uscita di 'grounded-payroll-agent changes' e 'grounded-payroll-agent chat'."""

import argparse
import shutil
from datetime import date

from grounded_payroll_agent import cli, config, sources


def _fake_download(fail=(), change=()):
    def download_all(srcs, out_dir):
        outcomes = {}
        for s in srcs:
            if s.id in fail:
                outcomes[s.id] = "errore: HTTP 503"
                continue
            shutil.copy(config.TEXTS_DIR / f"{s.id}.txt", out_dir / f"{s.id}.txt")
            if s.id in change:
                with open(out_dir / f"{s.id}.txt", "a", encoding="utf-8") as f:
                    f.write("\ntesto nuovo")
            outcomes[s.id] = "ok"
        return outcomes

    return download_all


def _run(monkeypatch, capsys, **kw):
    monkeypatch.setattr(sources, "download_all", _fake_download(**kw))
    code = cli.cmd_changes(argparse.Namespace())
    return code, capsys.readouterr().out


def test_changes_exit_0_when_sources_are_the_same(monkeypatch, capsys):
    code, out = _run(monkeypatch, capsys)
    assert code == 0
    assert "cambiate: nessuna" in out


def test_changes_exit_1_when_a_source_changed(monkeypatch, capsys):
    code, out = _run(monkeypatch, capsys, change={"dlgs-66-2003"})
    assert code == 1
    assert "cambiate: dlgs-66-2003" in out


def test_source_not_downloaded_is_not_read_not_gone(monkeypatch, capsys):
    code, out = _run(monkeypatch, capsys, fail={"dlgs-66-2003"})
    assert code == 1
    assert "sparite: nessuna" in out
    assert "non lette: dlgs-66-2003" in out


def test_chat_exit_1_when_the_call_fails(monkeypatch, capsys):
    from grounded_payroll_agent import agent

    async def failing(items):
        return [
            agent.Result(
                question=q,
                day=d,
                answer=None,
                text="Errore: API non raggiungibile.",
                refused=True,
                number_check={},
                error="API non raggiungibile",
            )
            for q, d in items
        ]

    monkeypatch.setattr(agent, "ask_many", failing)
    code = cli.cmd_chat(argparse.Namespace(domanda=["Quanto vale?"], data=date(2026, 11, 26)))
    assert code == 1
    assert "Errore" in capsys.readouterr().out
