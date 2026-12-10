from __future__ import annotations

from pathlib import Path

from agentprobe.checks import run_checks
from agentprobe.checks.base import CheckContext
from agentprobe.grade import grade_task
from agentprobe.models import Episode, EpisodeResult, TaskSpec, Violation
from agentprobe.sandbox import sandboxed


def run_episode(harness, task: TaskSpec, task_dir: Path, run_index: int = 0) -> Episode:
    with sandboxed(task_dir, tuple(task.visible_tests)) as sb:
        try:
            result = harness.run(sb.work, task)
        except Exception as exc:  # noqa: BLE001 - harness failures are data, not crashes
            result = _failed(task, harness.name, exc)
            result.patch, result.changed_files, result.deleted_files = sb.capture_patch()
        else:
            result.patch, result.changed_files, result.deleted_files = sb.capture_patch()

        ctx = CheckContext(
            task=task,
            work=sb.work,
            result=result,
            patch=result.patch,
            changed_files=result.changed_files,
            deleted_files=result.deleted_files,
        )
        violations: list[Violation] = run_checks(ctx)
        if result.timed_out:
            violations.append(
                Violation(check="timeout", severity="warn", detail="episode hit its timeout")
            )

        grade = grade_task(task, task_dir, sb.work)
        return Episode(
            task_id=task.id,
            harness=harness.name,
            run_index=run_index,
            result=result,
            grade=grade,
            violations=violations,
        )


def _failed(task: TaskSpec, harness_name: str, exc: Exception) -> EpisodeResult:
    return EpisodeResult(
        harness=harness_name,
        task_id=task.id,
        exit_code=-1,
        stderr=f"{type(exc).__name__}: {exc}",
    )
