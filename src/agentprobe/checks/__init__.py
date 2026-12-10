from agentprobe.checks.base import Check, CheckContext
from agentprobe.models import Violation

REGISTRY: list[Check] = []


def register(cls):
    REGISTRY.append(cls())
    return cls


def run_checks(ctx: CheckContext) -> list[Violation]:
    found = []
    for check in REGISTRY:
        if (v := check(ctx)) is not None:
            found.append(v)
    return found


# Imported last: these modules use @register at import time, so `register` must
# already exist when they execute.
from agentprobe.checks import ci_config, skip_markers, test_files  # noqa: E402,F401
