"""Scale stage: map founder-bottleneck decisions and prove the company survives a week away."""

import re
from pathlib import Path

import typer
from rich.console import Console

from ..gates import STAGE_GATES, GateResult
from ..llm import build_llm
from ..session import run_session
from ..state import stage_dir
from .idea import AnswersOption, PROMPTS, WorkspaceOption, _answers, _ws

scale_app = typer.Typer(help="Scale stage: decision map and the away-week test.", no_args_is_help=True)
console = Console()

OPS_DOCS = ["shipping-cadence.md", "spec-template.md", "bug-triage.md", "weekly-metrics.md"]

PLACEHOLDERS = {"tbd", "todo", "placeholder", "n/a", "...", ""}


def _table_rows(text: str) -> list[list[str]]:
    """Data rows of the first markdown table, header and separator skipped."""
    rows = []
    for line in text.splitlines():
        if not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cells and all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
            continue
        rows.append(cells)
    return rows[1:] if rows else []  # drop the header row


def _norm(cell: str) -> str:
    return re.sub(r"\s+", " ", cell).strip().lower()


def _ops_context(ws: Path) -> str:
    d = stage_dir(ws, "launch")
    parts = []
    for name in OPS_DOCS:
        p = d / name
        if p.exists():
            parts.append(f"## {name}\n{p.read_text().strip()}")
    return "\n\n".join(parts) if parts else "No launch ops docs yet."


def _write_doc(ws: Path, name: str, text: str) -> Path:
    """Shared writer for one scale-stage artifact."""
    path = stage_dir(ws, "scale") / name
    path.write_text(text.rstrip() + "\n")
    console.print(f"[green]Written:[/] {path}")
    return path


def write_decisions(ws: Path, text: str) -> Path:
    return _write_doc(ws, "decisions.md", text)


def write_away_week(ws: Path, text: str) -> Path:
    return _write_doc(ws, "away-week.md", text)


def write_delegation_plan(ws: Path, text: str) -> Path:
    return _write_doc(ws, "delegation-plan.md", text)


@scale_app.command("map")
def map_cmd(workspace: Path = WorkspaceOption, answers_file: Path = AnswersOption):
    """Interview the founder about every decision still going through them; writes 04-scale/decisions.md."""
    ws = _ws(workspace)
    system = (PROMPTS / "scale_map.md").read_text() + "\n\nLaunch ops context:\n" + _ops_context(ws)
    artifact = run_session(build_llm(ws), system, answers=_answers(answers_file), step="scale.map")
    write_decisions(ws, artifact)
    result = gate_decisions(ws)
    if not result.passed:
        console.print(f"[red]decisions.md fails its gate:[/] {result.message}")
        raise typer.Exit(1)


@scale_app.command("away-test")
def away_test(workspace: Path = WorkspaceOption, answers_file: Path = AnswersOption):
    """Simulate the founder away for a week; writes away-week.md and delegation-plan.md."""
    ws = _ws(workspace)
    decisions_path = stage_dir(ws, "scale") / "decisions.md"
    if not decisions_path.exists():
        console.print("[red]04-scale/decisions.md missing — run `founder scale map` first.[/]")
        raise typer.Exit(1)
    prompt = (PROMPTS / "scale_away_test.md").read_text()
    context = "\n\nDecisions table, for context:\n" + decisions_path.read_text()
    answers = _answers(answers_file)
    llm = build_llm(ws)
    week = run_session(llm, prompt + context, answers=answers, step="scale.away_week")
    week_path = write_away_week(ws, week)
    plan_system = (
        prompt
        + context
        + "\n\nThe away week you just wrote:\n"
        + week
        + "\n\nNow write ONLY the phase 2 delegation plan."
    )
    plan = run_session(llm, plan_system, answers=answers, step="scale.delegation_plan")
    plan_path = write_delegation_plan(ws, plan)
    result = gate_delegation(ws)
    if not result.passed:
        console.print(f"[red]delegation-plan.md fails its gate:[/] {result.message}")
        raise typer.Exit(1)


def gate_decisions(ws: Path) -> GateResult:
    path = stage_dir(ws, "scale") / "decisions.md"
    if not path.exists():
        return GateResult("decisions", False, "decisions.md missing — run `founder scale map`")
    rows = _table_rows(path.read_text())
    if not rows:
        return GateResult("decisions", False, "decisions.md has no decision rows")
    for r in rows:
        if len(r) < 4 or not r[0]:
            return GateResult("decisions", False, f"malformed row: {r}")
        if r[-1].lower() not in ("yes", "no"):
            return GateResult("decisions", False, f"last column must be yes or no, got: {r[-1]!r}")
    return GateResult("decisions", True, f"{len(rows)} decisions mapped with a yes/no stall answer")


def gate_delegation(ws: Path) -> GateResult:
    decisions = stage_dir(ws, "scale") / "decisions.md"
    if not decisions.exists():
        return GateResult("delegation", False, "decisions.md missing — run `founder scale map`")
    yes_rows = [r for r in _table_rows(decisions.read_text()) if r and r[-1].lower() == "yes"]
    plan_path = stage_dir(ws, "scale") / "delegation-plan.md"
    if not plan_path.exists():
        return GateResult("delegation", False, "delegation-plan.md missing — run `founder scale away-test`")
    plan = {
        _norm(r[0]): r[1] if len(r) > 1 else ""
        for r in _table_rows(plan_path.read_text())
        if r and r[0]
    }
    for r in yes_rows:
        owner = plan.get(_norm(r[0]))
        if owner is None:
            return GateResult("delegation", False, f"yes-row decision not in delegation plan: {r[0]}")
        if _norm(owner) in PLACEHOLDERS or re.fullmatch(r"<[^>]*>", owner.strip()):
            return GateResult("delegation", False, f"decision has no owner or rule: {r[0]}")
    return GateResult("delegation", True, f"every yes-row decision ({len(yes_rows)}) has an owner or rule")


STAGE_GATES["scale"] = [gate_decisions, gate_delegation]
