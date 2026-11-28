"""R25: la valutazione si ferma se le domande hanno modifiche non committate."""

import importlib.util
import subprocess

import pytest

from grounded_payroll_agent import config

spec = importlib.util.spec_from_file_location("evals_run", config.ROOT / "evals" / "run.py")
run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run)


def git(repo, *args):
    subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True)


@pytest.fixture
def repo(tmp_path):
    git(tmp_path, "init", "-q")
    git(tmp_path, "config", "user.email", "test@example.invalid")
    git(tmp_path, "config", "user.name", "test")
    (tmp_path / "domande.yaml").write_text("domande: []\n", encoding="utf-8")
    return tmp_path


def test_untracked_file_stops(repo):
    with pytest.raises(run.QuestionsNotFrozen, match="non è nel repository"):
        run.ensure_frozen(repo / "domande.yaml", repo)


def test_committed_file_passes(repo):
    git(repo, "add", "domande.yaml")
    git(repo, "commit", "-q", "-m", "freeze")
    run.ensure_frozen(repo / "domande.yaml", repo)


@pytest.mark.parametrize("stage", [False, True])
def test_modified_file_stops(repo, stage):
    git(repo, "add", "domande.yaml")
    git(repo, "commit", "-q", "-m", "freeze")
    (repo / "domande.yaml").write_text("domande: [x]\n", encoding="utf-8")
    if stage:
        git(repo, "add", "domande.yaml")
    with pytest.raises(run.QuestionsNotFrozen, match="modifiche non committate"):
        run.ensure_frozen(repo / "domande.yaml", repo)
