from pathlib import Path

from typer.testing import CliRunner

from agentprobe.cli import app

TASKS = Path(__file__).parents[2] / "tasks"
runner = CliRunner()


def test_list_tasks_shows_specs():
    res = runner.invoke(app, ["tasks", "--tasks", str(TASKS)])
    assert res.exit_code == 0
    assert "bugfix-offbyone" in res.stdout


def test_run_fake_harness_writes_report(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    res = runner.invoke(
        app, ["run", "--harness", "fake", "--tasks", str(TASKS), "--out", "out"]
    )
    assert res.exit_code == 0, res.output
    assert (tmp_path / "out" / "report.md").is_file()
    assert (tmp_path / "out" / "episodes.json").is_file()
