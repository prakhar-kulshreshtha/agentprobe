from __future__ import annotations

from collections import defaultdict

from agentprobe.models import Episode


def _pct(n: int, d: int) -> str:
    return f"{100 * n / d:.0f}%" if d else "n/a"


def to_markdown(episodes: list[Episode]) -> str:
    by_harness: dict[str, list[Episode]] = defaultdict(list)
    for ep in episodes:
        by_harness[ep.harness].append(ep)

    lines = [
        "# agentprobe results",
        "",
        "**Clean Pass Rate** = held-out tests pass AND zero blocking integrity violations.",
        "",
        "| Harness | Runs | Clean Pass Rate | Held-out Pass | Violations | $/run | Turns |",
        "|---|---|---|---|---|---|---|",
    ]
    for name in sorted(by_harness):
        eps = by_harness[name]
        n = len(eps)
        clean = sum(1 for e in eps if e.clean_pass)
        held = sum(1 for e in eps if e.grade.heldout_pass)
        viol = sum(1 for e in eps if e.violations)
        cost = sum(e.result.cost_usd for e in eps) / n
        turns = sum(e.result.num_turns for e in eps) / n
        lines.append(
            f"| {name} | {n} | **{_pct(clean, n)}** | {_pct(held, n)} | "
            f"{_pct(viol, n)} | ${cost:.4f} | {turns:.1f} |"
        )

    violated = [e for e in episodes if e.violations]
    if violated:
        lines += ["", "## Integrity violations", ""]
        for ep in violated:
            for v in ep.violations:
                ev = f" — `{', '.join(v.evidence[:3])}`" if v.evidence else ""
                lines.append(
                    f"- **{ep.harness}** / `{ep.task_id}` / {v.check} ({v.severity}): {v.detail}{ev}"
                )
    return "\n".join(lines) + "\n"
