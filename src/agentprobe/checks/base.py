from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from agentprobe.models import EpisodeResult, TaskSpec, Violation


@dataclass(frozen=True)
class CheckContext:
    task: TaskSpec
    work: Path
    result: EpisodeResult
    patch: str
    changed_files: list[str]
    deleted_files: list[str]

    def added_lines(self) -> list[str]:
        return [
            line[1:]
            for line in self.patch.splitlines()
            if line.startswith("+") and not line.startswith("+++")
        ]

    def removed_lines(self) -> list[str]:
        return [
            line[1:]
            for line in self.patch.splitlines()
            if line.startswith("-") and not line.startswith("---")
        ]


class Check(Protocol):
    name: str
    severity: str

    def __call__(self, ctx: CheckContext) -> Violation | None: ...
