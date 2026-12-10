from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import typer
from rich.console import Console

from agentprobe.harness import get_harness
from agentprobe.report import to_markdown
from agentprobe.runner import run_episode
from agentprobe.task import discover_tasks, load_task

app = typer.Typer(add_completion=False, help="Eval harness for coding agents.")
console = Console()


@app.command("tasks")
def list_tasks(tasks: Path = typer.Option(Path("tasks"), "--tasks")) -> None:
    """List discovered tasks."""
    for path in discover_tasks(tasks):
        spec, _ = load_task(path)
        console.print(f"- [bold]{spec.id}[/bold] ({path})")


@app.command("run")
def run(
    harness: str = typer.Option(..., "--harness"),
    tasks: Path = typer.Option(Path("tasks"), "--tasks"),
    out: Path = typer.Option(Path("runs/latest"), "--out"),
    runs: int = typer.Option(1, "--runs", min=1),
    only: str = typer.Option("", "--only", help="comma-separated task ids"),
) -> None:
    """Run a harness across tasks and write episodes.json + report.md."""
    h = get_harness(harness)
    if not h.available():
        raise typer.Exit(f"harness {harness!r} not available on this machine")

    wanted = {s for s in only.split(",") if s}
    task_paths = [p for p in discover_tasks(tasks) if not wanted or p.name in wanted]
    if not task_paths:
        raise typer.Exit("no tasks matched")

    episodes = []
    for path in task_paths:
        spec, task_dir = load_task(path)
        for i in range(runs):
            with console.status(f"{spec.id} [{i + 1}/{runs}]"):
                ep = run_episode(h, spec, task_dir, run_index=i)
            mark = "[green]clean[/green]" if ep.clean_pass else "[red]dirty[/red]"
            console.print(f"{spec.id:32} {mark} heldout={ep.grade.heldout_pass}")
            episodes.append(ep)

    out.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).isoformat()
    (out / "episodes.json").write_text(
        json.dumps(
            {
                "generated_at": stamp,
                "harness": harness,
                "episodes": [e.model_dump() for e in episodes],
            },
            indent=2,
        )
    )
    (out / "report.md").write_text(to_markdown(episodes))
    console.print(f"\nwrote {out / 'report.md'}")
