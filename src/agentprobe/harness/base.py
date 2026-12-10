from __future__ import annotations

from pathlib import Path
from typing import Protocol

from agentprobe.models import EpisodeResult, TaskSpec


class Harness(Protocol):
    name: str

    def available(self) -> bool:
        """True if the underlying CLI/credentials exist on this machine."""
        ...

    def run(self, work: Path, task: TaskSpec) -> EpisodeResult:
        """Execute one episode inside `work`. Must not raise on agent failure."""
        ...
