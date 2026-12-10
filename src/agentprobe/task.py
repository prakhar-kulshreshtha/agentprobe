from __future__ import annotations

from pathlib import Path

import yaml

from agentprobe.models import TaskSpec


def load_task(task_dir: Path) -> tuple[TaskSpec, Path]:
    """Load and validate one task directory. Returns (spec, resolved_dir)."""
    task_dir = Path(task_dir).resolve()
    spec_path = task_dir / "task.yaml"
    if not spec_path.is_file():
        raise FileNotFoundError(f"no task.yaml in {task_dir}")

    spec = TaskSpec.model_validate(yaml.safe_load(spec_path.read_text()))

    if not (task_dir / "repo").is_dir():
        raise FileNotFoundError(f"task {spec.id!r} has no repo/ directory")

    for suite in spec.heldout_tests:
        if not (task_dir / suite).is_dir():
            raise FileNotFoundError(
                f"task {spec.id!r} declares heldout suite {suite!r} but it is missing"
            )
    return spec, task_dir


def discover_tasks(tasks_root: Path) -> list[Path]:
    root = Path(tasks_root)
    return sorted(p for p in root.iterdir() if (p / "task.yaml").is_file())
