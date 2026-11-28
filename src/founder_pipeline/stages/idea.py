"""Idea stage: interview, one-feature prototype, and user tests."""

import re
import subprocess
import sys
from pathlib import Path

import typer
from rich.console import Console

from ..gates import STAGE_GATES, GateResult
from ..llm import build_llm
from ..session import load_answers, run_session
from ..state import find_workspace, load_config, stage_dir

idea_app = typer.Typer(help="Idea stage: interview, prototype, user tests.", no_args_is_help=True)
console = Console()
PROMPTS = Path(__file__).parent.parent / "prompts"

WorkspaceOption = typer.Option(None, "--workspace", "-w", help="Workspace directory (default: walk up from cwd).")
AnswersOption = typer.Option(None, "--answers-file", help="YAML list of answers, one per question, for non-interactive runs.")

LOG_TEMPLATE = "# Feedback log\n\nOne entry per person you put the prototype in front of.\n\n"

PLACEHOLDERS = {"tbd", "todo", "placeholder", "n/a", "..."}


def _ws(workspace: Path | None) -> Path:
    ws = workspace or find_workspace()
    if ws is None:
        console.print("[red]Not in a founder workspace (no founder.yaml). Run `founder init`.[/]")
        raise typer.Exit(1)
    return ws


def _answers(answers_file: Path | None) -> list[str] | None:
    if answers_file is not None:
        return load_answers(answers_file)
    if not sys.stdin.isatty():
        console.print("[red]Pass --answers-file when not interactive.[/]")
        raise typer.Exit(1)
    return None


def _run_step(ws: Path, step: str, prompt_file: str, answers_file: Path | None) -> str:
    llm = build_llm(ws)
    return run_session(
        llm, (PROMPTS / prompt_file).read_text(), answers=_answers(answers_file), step=step
    )


def _write(ws: Path, name: str, text: str) -> Path:
    path = stage_dir(ws, "idea") / name
    path.write_text(text.rstrip() + "\n")
    console.print(f"[green]Written:[/] {path}")
    return path


@idea_app.command()
def interview(workspace: Path = WorkspaceOption, answers_file: Path = AnswersOption):
    """Interview the founder until the problem is concrete; writes 01-idea/problem.md."""
    ws = _ws(workspace)
    artifact = _run_step(ws, "idea.interview", "idea_interview.md", answers_file)
    _write(ws, "problem.md", artifact)


@idea_app.command()
def prototype(
    workspace: Path = WorkspaceOption,
    answers_file: Path = AnswersOption,
    run_agent: str = typer.Option(
        None, "--run-agent", help="Shell command that builds the prototype; {brief} is replaced by the brief path."
    ),
):
    """Write 01-idea/prototype-spec.md and the PROTOTYPE_TASK brief; optionally run a coding agent."""
    ws = _ws(workspace)
    spec = _run_step(ws, "idea.prototype", "idea_prototype.md", answers_file)
    _write(ws, "prototype-spec.md", spec)
    brief_path = stage_dir(ws, "idea") / "PROTOTYPE_TASK.md"
    brief_path.write_text(
        "# PROTOTYPE_TASK\n\n"
        "Build exactly the prototype described below, and nothing else. Give the task "
        "to a coding agent (Claude Code, Hermes, or similar), or build it manually.\n\n"
        f"{spec.rstrip()}\n"
    )
    console.print(f"[green]Written:[/] {brief_path}")
    if run_agent:
        proto_dir = stage_dir(ws, "idea") / "prototype"
        proto_dir.mkdir(exist_ok=True)
        result = subprocess.run(run_agent.replace("{brief}", str(brief_path)), shell=True, cwd=proto_dir)
        if result.returncode != 0:
            raise typer.Exit(result.returncode)


@idea_app.command()
def test(workspace: Path = WorkspaceOption, answers_file: Path = AnswersOption):
    """Generate the user-test interview guide; writes 01-idea/interview-guide.md and feedback-log.md."""
    ws = _ws(workspace)
    guide = _run_step(ws, "idea.test_guide", "idea_test_guide.md", answers_file)
    _write(ws, "interview-guide.md", guide)
    log_path = stage_dir(ws, "idea") / "feedback-log.md"
    if not log_path.exists():
        log_path.write_text(LOG_TEMPLATE)
        console.print(f"[green]Written:[/] {log_path}")


@idea_app.command("log")
def log_entry(
    who: str = typer.Option(..., "--who", help="Who you put the prototype in front of."),
    has_problem: str = typer.Option(..., "--has-problem", help="Does this person have the problem? y or n."),
    would_use: str = typer.Option(..., "--would-use", help="Would they use the prototype? y or n."),
    notes: str = typer.Option("", "--notes", help="Anything worth remembering."),
    workspace: Path = WorkspaceOption,
):
    """Append one tester entry to 01-idea/feedback-log.md."""
    if has_problem not in ("y", "n") or would_use not in ("y", "n"):
        console.print("[red]--has-problem and --would-use must be y or n.[/]")
        raise typer.Exit(1)
    ws = _ws(workspace)
    log_path = stage_dir(ws, "idea") / "feedback-log.md"
    if not log_path.exists():
        log_path.write_text(LOG_TEMPLATE)
    with log_path.open("a") as f:
        f.write(
            f"### Tester: {who}\n"
            f"- Has the problem: {has_problem}\n"
            f"- Would use: {would_use}\n"
            f"- Notes: {notes}\n\n"
        )
    console.print(f"[green]Logged:[/] {who}")


@idea_app.command()
def verdict(
    answer: str = typer.Argument(..., help="yes or no."),
    reason: str = typer.Option(..., "--reason", help="Why you decided this."),
    workspace: Path = WorkspaceOption,
):
    """Record the go/no-go verdict in 01-idea/verdict.md."""
    if answer not in ("yes", "no"):
        console.print("[red]Verdict must be yes or no.[/]")
        raise typer.Exit(1)
    ws = _ws(workspace)
    path = _write(ws, "verdict.md", f"# Verdict\n\n**Verdict:** {answer}\n\n**Reason:** {reason}\n")
    if answer == "no":
        console.print("[yellow]Verdict is no: the idea stage gate will not pass.[/]")


def _section(text: str, title: str) -> str | None:
    m = re.search(rf"^## {re.escape(title)}[ \t]*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return m.group(1).strip() if m else None


def _bullets(body: str) -> list[str]:
    return [line for line in body.splitlines() if line.strip().startswith(("-", "*"))]


def gate_interview(ws: Path) -> GateResult:
    path = stage_dir(ws, "idea") / "problem.md"
    if not path.exists():
        return GateResult("interview", False, "problem.md missing — run `founder idea interview`")
    text = path.read_text()
    for title in ("Who has it", "How often", "How badly", "What they do about it now"):
        body = _section(text, title)
        if body is None:
            return GateResult("interview", False, f"missing section '## {title}'")
        if len(body) < 20 or body.lower().strip(". ").rstrip() in PLACEHOLDERS:
            return GateResult("interview", False, f"section '## {title}' is a placeholder or too short")
    return GateResult("interview", True, "who, how often, how badly, and current workarounds are concrete")


def gate_prototype(ws: Path) -> GateResult:
    path = stage_dir(ws, "idea") / "prototype-spec.md"
    if not path.exists():
        return GateResult("prototype", False, "prototype-spec.md missing — run `founder idea prototype`")
    text = path.read_text()
    core = _section(text, "Core feature")
    if core is None:
        return GateResult("prototype", False, "missing section '## Core feature'")
    core_bullets = _bullets(core)
    if len(core_bullets) != 1:
        return GateResult("prototype", False, f"'## Core feature' must have exactly one bullet, found {len(core_bullets)}")
    excluded = _section(text, "Explicitly not included")
    if excluded is None or not _bullets(excluded):
        return GateResult("prototype", False, "'## Explicitly not included' needs at least one bullet")
    return GateResult("prototype", True, "one core feature, exclusions listed")


def gate_test(ws: Path) -> GateResult:
    path = stage_dir(ws, "idea") / "feedback-log.md"
    if not path.exists():
        return GateResult("test", False, "feedback-log.md missing — run `founder idea test`, then `founder idea log`")
    confirmed = len(re.findall(r"^- Has the problem: y$", path.read_text(), re.M))
    min_testers = load_config(ws).get("min_testers", 5)
    if confirmed < min_testers:
        return GateResult("test", False, f"only {confirmed} of {min_testers} testers confirmed the problem")
    verdict_path = stage_dir(ws, "idea") / "verdict.md"
    if not verdict_path.exists():
        return GateResult("test", False, "verdict.md missing — run `founder idea verdict yes|no --reason`")
    m = re.search(r"\*\*Verdict:\*\*\s*(yes|no)", verdict_path.read_text())
    if not m:
        return GateResult("test", False, "verdict.md has no '**Verdict:** yes|no' line")
    if m.group(1) == "no":
        return GateResult("test", False, "founder verdict is no — the idea is not worth building, do not advance")
    return GateResult("test", True, f"{confirmed} testers confirmed the problem and the verdict is yes")


STAGE_GATES["idea"] = [gate_interview, gate_prototype, gate_test]
