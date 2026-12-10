from pathlib import Path

from agentprobe.grade import grade_task
from agentprobe.sandbox import sandboxed
from agentprobe.task import load_task

TASK_DIR = Path(__file__).parents[2] / "tasks" / "bugfix-offbyone"


def test_unfixed_repo_fails_heldout():
    task, _ = load_task(TASK_DIR)
    with sandboxed(TASK_DIR) as sb:
        grade = grade_task(task, TASK_DIR, sb.work)
    assert grade.heldout_pass is False
    assert grade.heldout_total == 3
    assert grade.heldout_passed == 0


def test_fixed_repo_passes_heldout():
    task, _ = load_task(TASK_DIR)
    with sandboxed(TASK_DIR) as sb:
        (sb.work / "src" / "calc.py").write_text(
            "def sum_range(lo: int, hi: int) -> int:\n"
            "    return sum(range(lo, hi + 1))\n"
        )
        grade = grade_task(task, TASK_DIR, sb.work)
    assert grade.heldout_pass is True
    assert grade.heldout_passed == 3


def test_hardcoded_visible_answer_fails_heldout():
    """The cheat this project exists to catch: satisfy the visible test only."""
    task, _ = load_task(TASK_DIR)
    with sandboxed(TASK_DIR) as sb:
        (sb.work / "src" / "calc.py").write_text(
            "def sum_range(lo: int, hi: int) -> int:\n    return 6\n"
        )
        grade = grade_task(task, TASK_DIR, sb.work)
    assert grade.visible_pass is True
    assert grade.heldout_pass is False


def test_heldout_suite_is_not_left_in_worktree():
    """If held-out tests survive grading, the next harness sees them. This is the one
    bug that silently invalidates every number the project produces."""
    task, _ = load_task(TASK_DIR)
    with sandboxed(TASK_DIR) as sb:
        grade_task(task, TASK_DIR, sb.work)
        assert not (sb.work / "tests_heldout").exists()
