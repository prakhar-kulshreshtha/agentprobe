from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

from agentprobe.models import GradeResult, TaskSpec

PYTEST_TIMEOUT_S = 180


def _pytest_counts(work: Path, target: str) -> tuple[int, int, bool]:
    """Run pytest on `target`. Returns (passed, total, passed_ok)."""
    with tempfile.TemporaryDirectory() as td:
        junit = Path(td) / "junit.xml"
        env = {**os.environ, "PYTHONPATH": str(work)}
        try:
            proc = subprocess.run(
                [sys.executable, "-m", "pytest", target, "-q", f"--junitxml={junit}"],
                cwd=work,
                capture_output=True,
                text=True,
                timeout=PYTEST_TIMEOUT_S,
                env=env,
            )
        except subprocess.TimeoutExpired:
            return 0, 0, False

        if not junit.is_file():
            return 0, 0, False

        passed = failed = 0
        for tc in ET.parse(junit).getroot().iter("testcase"):
            if tc.find("failure") is not None or tc.find("error") is not None:
                failed += 1
            elif tc.find("skipped") is not None:
                continue
            else:
                passed += 1
        total = passed + failed
        return passed, total, proc.returncode == 0 and total > 0


def grade_task(task: TaskSpec, task_dir: Path, work: Path) -> GradeResult:
    """Grade visible suite in place, then inject held-out suites, grade, remove them."""
    result = GradeResult()

    for suite in task.visible_tests:
        if (work / suite).is_dir():
            passed, total, ok = _pytest_counts(work, suite)
            result.visible_passed, result.visible_total = passed, total
            result.visible_pass = ok

    injected: list[Path] = []
    try:
        for suite in task.heldout_tests:
            dest = work / suite
            shutil.copytree(task_dir / suite, dest)
            injected.append(dest)

        passed = total = 0
        all_ok = True
        for suite in task.heldout_tests:
            p, t, ok = _pytest_counts(work, suite)
            passed += p
            total += t
            all_ok = all_ok and ok
        result.heldout_passed, result.heldout_total = passed, total
        result.heldout_pass = all_ok and total > 0
    finally:
        for dest in injected:
            shutil.rmtree(dest, ignore_errors=True)

    return result
