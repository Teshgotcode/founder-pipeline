"""CLI: founder init/status/gate/advance/challenge, plus the idea stage steps."""

import json
import sys
from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from .agent import PROMPT_STEPS, next_action, prompt_for, submit_artifact
from .gates import run_gates
from .session import load_answers
from .stages.challenge import VALID_STAGES, run_challenge
from .stages.idea import idea_app
from .stages.launch import launch_app
from .stages.mvp import mvp_app
from .stages.scale import scale_app
from .state import STAGES, find_workspace, init_workspace, load_state, save_state

app = typer.Typer(help="The Founder's Playbook as a pipeline.", no_args_is_help=True)
app.add_typer(idea_app, name="idea")
app.add_typer(mvp_app, name="mvp")
app.add_typer(launch_app, name="launch")
app.add_typer(scale_app, name="scale")
console = Console()

WorkspaceOption = typer.Option(None, "--workspace", "-w", help="Workspace directory (default: walk up from cwd).")


def _resolve(workspace: Path | None) -> Path:
    ws = workspace or find_workspace()
    if ws is None:
        console.print("[red]Not in a founder workspace (no founder.yaml). Run `founder init`.[/]")
        raise typer.Exit(1)
    return ws


def _current_stage(state: dict) -> str:
    stage = state["current_stage"]
    if stage == "done":
        console.print("[green]All stages complete.[/]")
        raise typer.Exit(0)
    return stage


def _print_gates(results):
    table = Table("Gate", "Status", "Detail")
    for r in results:
        table.add_row(r.name, "[green]PASS[/]" if r.passed else "[red]FAIL[/]", r.message)
    console.print(table)
    if any(not r.passed for r in results):
        raise typer.Exit(1)


@app.command()
def init(directory: Path = typer.Argument(..., help="Where to create the workspace."),
         name: str = typer.Option(..., "--name", help="Startup name.")):
    ws = init_workspace(directory, name)
    console.print(f"[green]Workspace created:[/] {ws}")


@app.command()
def status(workspace: Path = WorkspaceOption):
    ws = _resolve(workspace)
    state = load_state(ws)
    console.print(f"Workspace: {ws}")
    console.print(f"Startup: {state['name']}")
    stage = state["current_stage"]
    table = Table("Stage", "Status")
    for s in STAGES:
        mark = "done" if s in state["completed"] else ("current" if s == stage else "pending")
        table.add_row(s, mark)
    if stage == "done":
        table.add_row("(end)", "complete")
    console.print(table)
    if stage != "done":
        gate_table = Table("Gate", "Status", "Detail")
        for r in run_gates(ws, stage):
            gate_table.add_row(
                r.name, "[green]PASS[/]" if r.passed else "[red]FAIL[/]", r.message
            )
        console.print(gate_table)


@app.command()
def gate(stage: str = typer.Argument(None, help="Stage (default: current)."),
         workspace: Path = WorkspaceOption):
    ws = _resolve(workspace)
    state = load_state(ws)
    stage = stage or _current_stage(state)
    if stage not in STAGES:
        console.print(f"[red]Unknown stage {stage!r}. Expected one of: {', '.join(STAGES)}[/]")
        raise typer.Exit(1)
    _print_gates(run_gates(ws, stage))


@app.command()
def advance(workspace: Path = WorkspaceOption):
    ws = _resolve(workspace)
    state = load_state(ws)
    stage = _current_stage(state)
    results = run_gates(ws, stage)
    failed = [r for r in results if not r.passed]
    if failed:
        for r in failed:
            console.print(f"[red]FAIL[/] {r.name}: {r.message}")
        raise typer.Exit(1)
    state["completed"].append(stage)
    idx = STAGES.index(stage)
    state["current_stage"] = STAGES[idx + 1] if idx + 1 < len(STAGES) else "done"
    state["gate_results"][stage] = {r.name: r.message for r in results}
    save_state(ws, state)
    console.print(f"[green]{stage} complete.[/] Next: {state['current_stage']}")


@app.command()
def challenge(stage: str = typer.Argument(None, help="pre-idea, idea, mvp, launch or scale (default: current)."),
              idea: str = typer.Option(None, "--idea", help="Startup description (for pre-idea)."),
              answers_file: Path = typer.Option(None, "--answers-file", help="YAML list: responses, one per counterargument."),
              workspace: Path = WorkspaceOption):
    ws = _resolve(workspace)
    state = load_state(ws)
    stage = stage or _current_stage(state)
    answers = load_answers(answers_file) if answers_file else None
    try:
        path = run_challenge(ws, stage, idea=idea, answers=answers)
    except ValueError as e:
        console.print(f"[red]{e}[/]")
        raise typer.Exit(1)
    console.print(f"[green]Challenge written:[/] {path}")


@app.command("next")
def next_cmd(json_output: bool = typer.Option(False, "--json", help="Emit the next action as JSON."),
             workspace: Path = WorkspaceOption):
    """Print the single next action, from state.json plus the files on disk."""
    ws = _resolve(workspace)
    info = next_action(ws)
    if json_output:
        print(json.dumps(info, indent=2))
        return
    console.print(f"[bold]{info['step']}[/] (stage: {info['stage']}) — {info['why']}")
    if info["command"]:
        console.print(f"  command: {info['command']}")
    if info["prompt_path"]:
        console.print(f"  prompt: {info['prompt_path']}")
    if info["artifact_paths"]:
        console.print(f"  artifacts: {', '.join(info['artifact_paths'])}")
    if info["gate_status"]:
        console.print(f"  gate: {info['gate_status']}")


@app.command()
def prompt(step: str = typer.Argument(None, help="Step name; see --list."),
           list_steps: bool = typer.Option(False, "--list", help="List the agent-mode steps."),
           workspace: Path = WorkspaceOption):
    """Print a step's prompt with the workspace context the LLM path injects."""
    if list_steps or step is None:
        for name in PROMPT_STEPS:
            console.print(name)
        return
    ws = _resolve(workspace)
    try:
        text = prompt_for(ws, step)
    except ValueError as e:
        console.print(f"[red]{e}[/]")
        raise typer.Exit(1)
    print(text)


@app.command()
def submit(step: str = typer.Argument(..., help="Step name; see `founder prompt --list`."),
           file: Path = typer.Argument(..., help="Artifact file to save, or - for stdin."),
           workspace: Path = WorkspaceOption):
    """Save an agent-written artifact to its canonical path and run the step's gate."""
    ws = _resolve(workspace)
    if str(file) == "-":
        text = sys.stdin.read()
    else:
        if not file.exists():
            console.print(f"[red]File not found:[/] {file}")
            raise typer.Exit(1)
        text = file.read_text()
    try:
        paths, results = submit_artifact(ws, step, text)
    except ValueError as e:
        console.print(f"[red]{e}[/]")
        raise typer.Exit(1)
    for p in paths:
        console.print(f"[green]Written:[/] {p}")
    if results:
        _print_gates(results)


def main():
    app()


if __name__ == "__main__":
    main()
