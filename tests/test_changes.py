"""R5: confronto tra le fonti scaricate ora e l'ultima versione."""

import json
from datetime import date

from grounded_payroll_agent.ingest import compare_versions, latest_version, write_version


def test_new_changed_removed():
    old = {"a": "1", "b": "2", "c": "3"}
    new = {"a": "1", "b": "9", "d": "4"}
    assert compare_versions(old, new) == {"nuove": ["d"], "cambiate": ["b"], "sparite": ["c"]}


def test_no_difference():
    assert compare_versions({"a": "1"}, {"a": "1"}) == {"nuove": [], "cambiate": [], "sparite": []}


def test_latest_version_is_the_most_recent_file(tmp_path):
    write_version({"a": "1"}, date(2026, 1, 1), tmp_path)
    write_version({"a": "2"}, date(2026, 11, 26), tmp_path)
    assert latest_version(tmp_path)["fonti"] == {"a": "2"}
    assert json.loads((tmp_path / "2026-01-01.json").read_text(encoding="utf-8"))["fonti"] == {"a": "1"}
