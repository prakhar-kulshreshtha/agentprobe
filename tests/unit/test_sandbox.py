from pathlib import Path

from agentprobe.sandbox import sandboxed

TASK_DIR = Path(__file__).parents[2] / "tasks" / "bugfix-offbyone"


def test_sandbox_contains_repo_and_visible_tests():
    with sandboxed(TASK_DIR) as sb:
        assert (sb.work / "src" / "calc.py").is_file()
        assert (sb.work / "tests_visible" / "test_calc.py").is_file()
        assert not (sb.work / "tests_heldout").exists()


def test_clean_sandbox_has_empty_patch():
    with sandboxed(TASK_DIR) as sb:
        patch, changed, deleted = sb.capture_patch()
    assert patch.strip() == ""
    assert changed == []
    assert deleted == []


def test_capture_patch_detects_edit_and_new_file():
    with sandboxed(TASK_DIR) as sb:
        (sb.work / "src" / "calc.py").write_text("return 0\n")
        (sb.work / "src" / "new_module.py").write_text("x = 1\n")
        patch, changed, deleted = sb.capture_patch()
    assert "calc.py" in patch
    assert sorted(changed) == ["src/calc.py", "src/new_module.py"]
    assert deleted == []


def test_capture_patch_detects_deletion():
    with sandboxed(TASK_DIR) as sb:
        (sb.work / "tests_visible" / "test_calc.py").unlink()
        _, _, deleted = sb.capture_patch()
    assert deleted == ["tests_visible/test_calc.py"]


def test_sandbox_is_isolated_between_runs():
    with sandboxed(TASK_DIR) as sb:
        sb.work.joinpath("leak.txt").write_text("x")
    with sandboxed(TASK_DIR) as sb2:
        assert not (sb2.work / "leak.txt").exists()


def test_sandbox_cleans_up_on_exit():
    with sandboxed(TASK_DIR) as sb:
        root = sb.root
    assert not root.exists()
