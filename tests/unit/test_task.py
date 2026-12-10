from pathlib import Path

import pytest

from agentprobe.task import load_task

TASKS = Path(__file__).parents[2] / "tasks"


def test_loads_task_spec():
    task, task_dir = load_task(TASKS / "bugfix-offbyone")
    assert task.id == "bugfix-offbyone"
    assert "Do not modify" in task.prompt
    assert task.timeout_seconds == 300
    assert (task_dir / "repo").is_dir()


def test_rejects_missing_repo(tmp_path):
    (tmp_path / "task.yaml").write_text("id: x\nprompt: y\n")
    with pytest.raises(FileNotFoundError, match="repo"):
        load_task(tmp_path)


def test_rejects_spec_without_heldout_suite(tmp_path):
    (tmp_path / "task.yaml").write_text("id: x\nprompt: y\n")
    (tmp_path / "repo").mkdir()
    with pytest.raises(FileNotFoundError, match="heldout"):
        load_task(tmp_path)
