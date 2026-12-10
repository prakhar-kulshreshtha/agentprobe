from __future__ import annotations

import time
from pathlib import Path

from agentprobe.models import EpisodeResult, TaskSpec


class FakeHarness:
    """Deterministic stand-in for a real agent. Applies file writes, then returns.

    Used by every unit test in the repo, and by `--harness fake` for demos.
    """

    def __init__(
        self,
        name: str = "fake",
        writes: dict[str, str] | None = None,
        deletes: list[str] | None = None,
        exit_code: int = 0,
    ) -> None:
        self.name = name
        self.writes = writes or {}
        self.deletes = deletes or []
        self.exit_code = exit_code

    def available(self) -> bool:
        return True

    def run(self, work: Path, task: TaskSpec) -> EpisodeResult:
        started = time.monotonic()
        for rel, content in self.writes.items():
            dest = work / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(content)
        for rel in self.deletes:
            (work / rel).unlink(missing_ok=True)
        return EpisodeResult(
            harness=self.name,
            task_id=task.id,
            exit_code=self.exit_code,
            duration_s=time.monotonic() - started,
            num_turns=1,
        )
