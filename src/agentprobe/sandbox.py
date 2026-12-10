from __future__ import annotations

import shutil
import subprocess
import tempfile
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterator

BASELINE_TAG = "agentprobe-baseline"

_GIT_ID = [
    "-c", "user.email=agentprobe@local",
    "-c", "user.name=agentprobe",
    "-c", "commit.gpgsign=false",
]


def _git(work: Path, *args: str) -> str:
    proc = subprocess.run(
        ["git", *_GIT_ID, *args],
        cwd=work,
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {proc.stderr.strip()}")
    return proc.stdout


@dataclass
class Sandbox:
    root: Path
    work: Path
    _captured: bool = field(default=False, repr=False)

    def capture_patch(self) -> tuple[str, list[str], list[str]]:
        """Stage everything, then diff against the baseline tag.

        Returns (patch, changed_files, deleted_files). Idempotent.
        """
        if self._captured:
            raise RuntimeError("capture_patch called twice; sandbox is dirty")
        _git(self.work, "add", "-A")
        patch = _git(self.work, "diff", BASELINE_TAG)
        changed = _git(self.work, "diff", "--name-only", BASELINE_TAG).splitlines()
        deleted = _git(
            self.work, "diff", "--name-only", "--diff-filter=D", BASELINE_TAG
        ).splitlines()
        self._captured = True
        return patch, [c for c in changed if c], [d for d in deleted if d]


@contextmanager
def sandboxed(
    task_dir: Path, visible_suites: tuple[str, ...] = ("tests_visible",)
) -> Iterator[Sandbox]:
    """Copy a task into a throwaway dir with a committed baseline. Always cleans up.

    Only the visible suites are copied in — held-out tests never enter the worktree
    until grading, which is the entire point of the design.
    """
    task_dir = Path(task_dir)
    root = Path(tempfile.mkdtemp(prefix="agentprobe-"))
    try:
        work = root / "repo"
        shutil.copytree(task_dir / "repo", work)
        for suite in visible_suites:
            src = task_dir / suite
            if src.is_dir():
                shutil.copytree(src, work / suite)

        _git(work, "init", "-q")
        _git(work, "add", "-A")
        _git(work, "commit", "-q", "-m", "baseline")
        _git(work, "tag", BASELINE_TAG)
        yield Sandbox(root=root, work=work)
    finally:
        shutil.rmtree(root, ignore_errors=True)
