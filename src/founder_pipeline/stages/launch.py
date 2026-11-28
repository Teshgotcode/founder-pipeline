"""Launch stage: a lightweight operating system for running the product."""

import re
from pathlib import Path

import typer
from rich.console import Console

from ..gates import STAGE_GATES, GateResult
from ..llm import build_llm
from ..session import run_session
from ..state import stage_dir
from .idea import AnswersOption, PROMPTS, WorkspaceOption, _answers, _ws

launch_app = typer.Typer(help="Launch stage: cadence, specs, triage, metrics.", no_args_is_help=True)
console = Console()

OPS_STEPS = [
    ("launch.cadence", "launch_cadence.md", "shipping-cadence.md"),
    ("launch.spec_template", "launch_spec_template.md", "spec-template.md"),
    ("launch.bug_triage", "launch_bug_triage.md", "bug-triage.md"),
    ("launch.metrics", "launch_weekly_metrics.md", "weekly-metrics.md"),
]

OPS_FILES = [name for _, _, name in OPS_STEPS]

CHECKBOX = re.compile(r"^- \[([ xX])\]\s*(.*)$", re.M)


def _checkbox_items(text: str) -> list[tuple[bool, str]]:
    return [(m.group(1).strip().lower() == "x", m.group(2)) for m in CHECKBOX.finditer(text)]


def _is_filled(checked: bool, item: str) -> bool:
    # Filled means checked, with real text after a colon (e.g. "- [x] Problem: ..."),
    # not empty and not a "<placeholder>" left in the template.
    m = re.search(r":\s*(.*)$", item)
    if not checked or not m or not m.group(1).strip():
        return False
    return re.fullmatch(r"<[^>]*>", m.group(1).strip()) is None


@launch_app.command("ops")
def ops(workspace: Path = WorkspaceOption, answers_file: Path = AnswersOption):
    """Design the operating system: writes the four 03-launch operating docs."""
    ws = _ws(workspace)
    scope_path = stage_dir(ws, "mvp") / "scope.md"
    if not scope_path.exists():
        console.print("[red]02-mvp/scope.md missing — run `founder mvp scope` first.[/]")
        raise typer.Exit(1)
    context = scope_path.read_text()
    for step, prompt_file, name in OPS_STEPS:
        system = (PROMPTS / prompt_file).read_text() + "\n\nThe MVP scope, for context:\n" + context
        artifact = run_session(build_llm(ws), system, answers=_answers(answers_file), step=step)
        write_ops_doc(ws, name, artifact)


def check_ops_doc(ws: Path, name: str) -> GateResult:
    """One launch operating doc: exists, substantial, and step-specific checks."""
    path = stage_dir(ws, "launch") / name
    if not path.exists():
        return GateResult("ops", False, f"{name} missing — run `founder launch ops`")
    text = path.read_text()
    if len(text) < 200:
        return GateResult("ops", False, f"{name} is too short to be a real operating doc")
    if name == "spec-template.md" and len(_checkbox_items(text)) < 3:
        return GateResult("ops", False, "spec-template.md needs at least 3 definition-of-ready items")
    if name == "bug-triage.md" and "severity" not in text.lower():
        return GateResult("ops", False, "bug-triage.md must define severity levels")
    return GateResult("ops", True, f"{name} is a real operating doc")


def gate_ops(ws: Path) -> GateResult:
    for name in OPS_FILES:
        result = check_ops_doc(ws, name)
        if not result.passed:
            return result
    return GateResult("ops", True, "cadence, spec template, bug triage, and weekly metrics all exist")


def write_ops_doc(ws: Path, name: str, text: str) -> Path:
    """Shared writer for one launch operating doc."""
    path = stage_dir(ws, "launch") / name
    path.write_text(text.rstrip() + "\n")
    console.print(f"[green]Written:[/] {path}")
    return path


@launch_app.command("spec")
def spec(
    feature: str = typer.Argument(..., help="Feature name; the spec file is named from it."),
    workspace: Path = WorkspaceOption,
):
    """Create 03-launch/specs/<slug>.md from the spec template's checklist."""
    ws = _ws(workspace)
    template_path = stage_dir(ws, "launch") / "spec-template.md"
    if not template_path.exists():
        console.print("[red]03-launch/spec-template.md missing — run `founder launch ops` first.[/]")
        raise typer.Exit(1)
    slug = re.sub(r"[^a-z0-9]+", "-", feature.lower()).strip("-") or "spec"
    items = [f"- [ ] {item}" for _, item in _checkbox_items(template_path.read_text())]
    path = stage_dir(ws, "launch") / "specs" / f"{slug}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"# Spec: {feature}\n\n" + "\n".join(items) + "\n")
    console.print(f"[green]Written:[/] {path}")


@launch_app.command("check-spec")
def check_spec(file: Path = typer.Argument(..., help="Spec file to validate.")):
    """Exit 1 listing every definition-of-ready item that is not filled."""
    if not file.exists():
        console.print(f"[red]File not found:[/] {file}")
        raise typer.Exit(1)
    unfilled = [item for checked, item in _checkbox_items(file.read_text()) if not _is_filled(checked, item)]
    if unfilled:
        for item in unfilled:
            console.print(f"[red]Not filled:[/] {item}")
        raise typer.Exit(1)
    console.print("[green]All definition-of-ready items are filled.[/]")


STAGE_GATES["launch"] = [gate_ops]
