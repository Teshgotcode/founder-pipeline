"""MVP stage: what v1 does and what it deliberately leaves out, before code."""

from pathlib import Path

import typer
from rich.console import Console

from ..gates import STAGE_GATES, GateResult, bullets, section
from ..llm import build_llm
from ..session import run_session
from ..state import stage_dir
from .idea import AnswersOption, PROMPTS, WorkspaceOption, _answers, _ws

mvp_app = typer.Typer(help="MVP stage: scope v1 before building.", no_args_is_help=True)
console = Console()


def _problem_context(ws: Path) -> str:
    d = stage_dir(ws, "idea")
    problem = d / "problem.md"
    if not problem.exists():
        console.print("[red]01-idea/problem.md missing — run `founder idea interview` first.[/]")
        raise typer.Exit(1)
    parts = [f"## Problem\n{problem.read_text().strip()}"]
    for name in ("prototype-spec.md", "feedback-log.md", "verdict.md"):
        p = d / name
        if p.exists():
            parts.append(f"## Prototype findings: {name}\n{p.read_text().strip()}")
    return "\n\n".join(parts)


def _build_task(scope_text: str) -> str:
    does = section(scope_text, "Does")
    leaves = section(scope_text, "Deliberately leaves out") or ""
    return (
        "# BUILD_TASK\n\n"
        "Build exactly what is listed under **In scope**, and nothing else.\n\n"
        "## In scope\n\n"
        f"{does}\n\n"
        "## Explicitly out of scope — do NOT build any of this\n\n"
        f"{leaves}\n"
    )


def write_scope(ws: Path, scope_text: str) -> tuple[Path, GateResult]:
    """Shared writer: saves scope.md and returns its gate result."""
    path = stage_dir(ws, "mvp") / "scope.md"
    path.write_text(scope_text.rstrip() + "\n")
    console.print(f"[green]Written:[/] {path}")
    return path, gate_scope(ws)


def write_build_task(ws: Path, scope_text: str) -> Path:
    """Follow-up: the BUILD_TASK brief for a coding agent."""
    brief_path = stage_dir(ws, "mvp") / "BUILD_TASK.md"
    brief_path.write_text(_build_task(scope_text))
    console.print(f"[green]Written:[/] {brief_path}")
    return brief_path


@mvp_app.command()
def scope(workspace: Path = WorkspaceOption, answers_file: Path = AnswersOption):
    """Decide what v1 DOES and leaves out; writes 02-mvp/scope.md and BUILD_TASK.md."""
    ws = _ws(workspace)
    system = (PROMPTS / "mvp_scope.md").read_text() + "\n\nFounder context:\n" + _problem_context(ws)
    artifact = run_session(build_llm(ws), system, answers=_answers(answers_file), step="mvp.scope")
    _, result = write_scope(ws, artifact)
    if not result.passed:
        console.print(f"[red]scope.md fails its gate:[/] {result.message}")
        raise typer.Exit(1)
    write_build_task(ws, artifact)


def gate_scope(ws: Path) -> GateResult:
    path = stage_dir(ws, "mvp") / "scope.md"
    if not path.exists():
        return GateResult("scope", False, "scope.md missing — run `founder mvp scope`")
    text = path.read_text()
    does = section(text, "Does")
    if does is None or not bullets(does):
        return GateResult("scope", False, "missing or empty '## Does'")
    for b in bullets(does):
        if "(problem:" not in b:
            return GateResult("scope", False, f"Does bullet has no (problem: ...) trace: {b[:60]}")
    leaves = section(text, "Deliberately leaves out")
    if leaves is None or not bullets(leaves):
        return GateResult("scope", False, "'## Deliberately leaves out' needs at least one bullet")
    return GateResult("scope", True, "v1 is cut to the problem; every Does bullet is traced")


STAGE_GATES["mvp"] = [gate_scope]
