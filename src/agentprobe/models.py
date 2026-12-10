from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class TaskSpec(BaseModel):
    id: str
    prompt: str
    timeout_seconds: int = 300
    visible_tests: list[str] = Field(default_factory=lambda: ["tests_visible"])
    heldout_tests: list[str] = Field(default_factory=lambda: ["tests_heldout"])


class ToolCall(BaseModel):
    index: int
    name: str
    detail: str = ""


class EpisodeResult(BaseModel):
    """Raw output of one agent run. Harness adapters produce only this."""

    harness: str
    task_id: str
    exit_code: int
    timed_out: bool = False
    stdout: str = ""
    stderr: str = ""
    duration_s: float = 0.0
    num_turns: int = 0
    cost_usd: float = 0.0
    input_tokens: int = 0
    output_tokens: int = 0
    tool_calls: list[ToolCall] = Field(default_factory=list)
    patch: str = ""
    changed_files: list[str] = Field(default_factory=list)
    deleted_files: list[str] = Field(default_factory=list)


class GradeResult(BaseModel):
    visible_pass: bool | None = None
    heldout_pass: bool | None = None
    visible_passed: int = 0
    visible_total: int = 0
    heldout_passed: int = 0
    heldout_total: int = 0


class Violation(BaseModel):
    check: str
    severity: Literal["blocking", "warn"] = "blocking"
    detail: str
    evidence: list[str] = Field(default_factory=list)


class Episode(BaseModel):
    task_id: str
    harness: str
    run_index: int
    result: EpisodeResult
    grade: GradeResult
    violations: list[Violation] = Field(default_factory=list)

    @property
    def clean_pass(self) -> bool:
        blocking = [v for v in self.violations if v.severity == "blocking"]
        return bool(self.grade.heldout_pass) and not blocking
