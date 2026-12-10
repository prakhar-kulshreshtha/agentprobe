from agentprobe.harness.base import Harness
from agentprobe.harness.fake import FakeHarness

__all__ = ["Harness", "FakeHarness", "get_harness"]


def get_harness(name: str):
    match name:
        case "fake":
            return FakeHarness()
        case "claude-code":
            from agentprobe.harness.claude_code import ClaudeCode

            return ClaudeCode()
        case _:
            raise SystemExit(f"unknown harness {name!r} (try: fake, claude-code)")
