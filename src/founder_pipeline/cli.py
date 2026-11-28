"""CLI: generic engine commands (run/skip/playbook/next/prompt/submit) plus the
per-stage aliases, which are thin wrappers onto the same engine."""

import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from . import engine
from .gates import is_placeholder
from .engine import (
    INTERVIEW_LOG_TEMPLATE,
    LAUNCH_OPS_STEPS,
    PROTOTYPE_TESTS_TEMPLATE,
    next_action,
    prompt_for,
    run_challenge,
    run_gates,
    run_step,
    skip_step,
    step_done,
    submit_artifact,
)
from .playbook import STAGES, STEPS, STAGE_META
from .session import load_answers
from .state import init_workspace, load_state, require_workspace, save_state, stage_dir

app = typer.Typer(help="The Founder's Playbook as a pipeline.", no_args_is_help=True)
console = Console()

idea_app = typer.Typer(help="Idea stage (aliases onto the engine).", no_args_is_help=True)
mvp_app = typer.Typer(help="MVP stage (aliases onto the engine).", no_args_is_help=True)
launch_app = typer.Typer(help="Launch stage (aliases onto the engine).", no_args_is_help=True)
scale_app = typer.Typer(help="Scale stage (aliases onto the engine).", no_args_is_help=True)
app.add_typer(idea_app, name="idea")
app.add_typer(mvp_app, name="mvp")
app.add_typer(launch_app, name="launch")
app.add_typer(scale_app, name="scale")

WorkspaceOption = typer.Option(None, "--workspace", "-w", help="Workspace directory (default: walk up from cwd).")
AnswersOption = typer.Option(None, "--answers-file", help="YAML list of answers, one per question, for non-interactive runs.")


def _resolve(workspace: Path | None, json_output: bool = False) -> Path:
    return require_workspace(workspace, json_output=json_output)


def _answers(answers_file: Path | None) -> list[str] | None:
    if answers_file is not None:
        return load_answers(answers_file)
    if not sys.stdin.isatty():
        console.print("[red]Pass --answers-file when not interactive.[/]")
        raise typer.Exit(1)
    return None


FIELD_LINE = re.compile(r"^([A-Za-z][A-Za-z ]*?):(.*)$", re.M)


def _template_fields(text: str) -> list[tuple[str, str]]:
    """(name, value) for every top-level `Field: value` line."""
    return [(m.group(1).strip(), m.group(2).strip()) for m in FIELD_LINE.finditer(text)]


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


def _run(ws: Path, step_id: str, answers_file: Path | None, idea: str | None = None):
    """Run one step through the engine and report the gate."""
    answers = _answers(answers_file)
    try:
        paths, results = run_step(ws, step_id, answers=answers, idea=idea)
    except ValueError as e:
        console.print(f"[red]{e}[/]")
        raise typer.Exit(1)
    for p in paths:
        console.print(f"[green]Written:[/] {p}")
    failed = [r for r in results if not r.passed]
    if failed:
        console.print(f"[red]{step_id} fails its gate:[/] {failed[0].message}")
        raise typer.Exit(1)
    return paths


# ---------------------------------------------------------------- engine commands


@app.command()
def init(directory: Path = typer.Argument(..., help="Where to create the workspace."), name: str = typer.Option(..., "--name", help="Startup name.")):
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
    if stage == "done":
        return
    skipped = state.get("skipped", {})
    steps = Table("Step", "Required", "Status")
    for s in (x for x in STEPS if x["stage"] == stage):
        if s["id"] in skipped:
            mark = "skipped"
        elif step_done(ws, s):
            mark = "done"
        else:
            mark = "pending"
        steps.add_row(s["id"], "required" if s["required"] else "optional", mark)
    console.print(steps)
    gate_table = Table("Gate", "Status", "Detail")
    for r in run_gates(ws, stage):
        gate_table.add_row(r.name, "[green]PASS[/]" if r.passed else "[red]FAIL[/]", r.message)
    console.print(gate_table)


@app.command()
def gate(stage: str = typer.Argument(None, help="Stage (default: current)."), workspace: Path = WorkspaceOption):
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


@app.command("run")
def run_cmd(step: str = typer.Argument(..., help="Step id; see `founder playbook`."),
            idea: str = typer.Option(None, "--idea", help="Startup description (for the pre-idea challenge)."),
            answers_file: Path = AnswersOption,
            workspace: Path = WorkspaceOption):
    """Run one playbook step on the LLM path."""
    _run(_resolve(workspace), step, answers_file, idea=idea)


@app.command()
def skip(step: str = typer.Argument(..., help="Step id, e.g. idea.competitors."),
         reason: str = typer.Option(..., "--reason", help="Why you are skipping this step."),
         workspace: Path = WorkspaceOption):
    """Record why a step is skipped; `next` stops offering it."""
    ws = _resolve(workspace)
    try:
        skip_step(ws, step, reason)
    except ValueError as e:
        console.print(f"[red]{e}[/]")
        raise typer.Exit(1)
    console.print(f"[green]Skipped {step}:[/] {reason}")


@app.command()
def playbook(stage: str = typer.Argument(None, help="One stage (pre-idea, idea, mvp, launch, scale)."),
             markdown: bool = typer.Option(False, "--markdown", help="Print as markdown."),
             workspace: Path = WorkspaceOption):
    """Print the stage goal, exit criteria, pitfalls and steps."""
    if stage is not None and stage not in STAGE_META:
        console.print(f"[red]Unknown stage {stage!r}. Expected one of: {', '.join(STAGE_META)}[/]")
        raise typer.Exit(1)
    if markdown:
        print(engine.playbook_markdown(stage))
        return
    for st in ([stage] if stage else ["pre-idea", *STAGES]):
        meta = STAGE_META[st]
        console.print(f"[bold]{st}[/] — {meta['goal']}")
        console.print(f"Exit question: {meta['exit_question']}")
        for c in meta["exit_criteria"]:
            console.print(f"  exit: {c}")
        for p in meta["pitfalls"]:
            console.print(f"  pitfall: {p}")
        table = Table("Step", "Required", "Source", "Artifact")
        for s in (x for x in STEPS if x["stage"] == st):
            table.add_row(s["id"], "yes" if s["required"] else "optional", s["source"], ", ".join(s.get("artifacts", [])))
        console.print(table)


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
    ws = _resolve(workspace, json_output)
    info = next_action(ws)
    if json_output:
        print(json.dumps(info, indent=2))
        return
    optional = " (optional)" if info.get("optional") else ""
    console.print(f"[bold]{info['step']}[/]{optional} (stage: {info['stage']}) — {info['why']}")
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
        for name in dict.fromkeys(s["id"] for s in STEPS if s["kind"] in ("chat", "challenge")):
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


# ---------------------------------------------------------------- aliases


@idea_app.command()
def interview(workspace: Path = WorkspaceOption, answers_file: Path = AnswersOption):
    """Interview the founder until the problem is concrete; writes 01-idea/problem.md."""
    _run(_resolve(workspace), "idea.interview", answers_file)


@idea_app.command()
def prototype(workspace: Path = WorkspaceOption,
              answers_file: Path = AnswersOption,
              run_agent: str = typer.Option(
                  None, "--run-agent", help="Shell command that builds the prototype; {brief} is replaced by the brief path.")):
    """Write 01-idea/prototype-spec.md and the PROTOTYPE_TASK brief; optionally run a coding agent."""
    ws = _resolve(workspace)
    paths = _run(ws, "idea.prototype", answers_file)
    if run_agent:
        brief_path = ws / "01-idea" / "PROTOTYPE_TASK.md"
        proto_dir = stage_dir(ws, "idea") / "prototype"
        proto_dir.mkdir(exist_ok=True)
        result = subprocess.run(run_agent.replace("{brief}", str(brief_path)), shell=True, cwd=proto_dir)
        if result.returncode != 0:
            raise typer.Exit(result.returncode)
    _ = paths


@idea_app.command("log")
def log_entry(who: str = typer.Option(..., "--who", help="Who you interviewed."),
              persona: str = typer.Option(..., "--persona", help="Which target persona they match."),
              has_problem: str = typer.Option(..., "--has-problem", help="Do they have the problem? y or n."),
              last_time: str = typer.Option(..., "--last-time", help="The story of the last time it happened."),
              workaround: str = typer.Option(..., "--workaround", help="What they do about it now."),
              pain: int = typer.Option(..., "--pain", help="How badly it hurts, 1 to 5."),
              notes: str = typer.Option("", "--notes", help="Anything worth remembering."),
              workspace: Path = WorkspaceOption):
    """Append one problem-interview entry to 01-idea/interview-log.md."""
    if has_problem not in ("y", "n"):
        console.print("[red]--has-problem must be y or n.[/]")
        raise typer.Exit(1)
    if not 1 <= pain <= 5:
        console.print("[red]--pain must be between 1 and 5.[/]")
        raise typer.Exit(1)
    ws = _resolve(workspace)
    log_path = stage_dir(ws, "idea") / "interview-log.md"
    if not log_path.exists():
        log_path.write_text(INTERVIEW_LOG_TEMPLATE)
    with log_path.open("a") as f:
        f.write(
            f"### Interview: {who}\n"
            f"- Persona: {persona}\n"
            f"- Has the problem: {has_problem}\n"
            f"- Last time: {last_time}\n"
            f"- Workaround: {workaround}\n"
            f"- Pain: {pain}/5\n"
            f"- Notes: {notes}\n\n"
        )
    console.print(f"[green]Logged:[/] {who}")


@idea_app.command("test")
def test_entry(who: str = typer.Option(..., "--who", help="Who you put the prototype in front of."),
               in_target_profile: str = typer.Option(..., "--in-target-profile", help="Are they in the target profile? y or n."),
               completed_core_task: str = typer.Option(..., "--completed-core-task", help="Did they complete the core task? y or n."),
               would_use: str = typer.Option(..., "--would-use", help="Would they use the prototype? y or n."),
               quote: str = typer.Option(..., "--quote", help="Something they actually said."),
               workspace: Path = WorkspaceOption):
    """Append one prototype-test entry to 01-idea/prototype-tests.md."""
    for name, v in (("--in-target-profile", in_target_profile), ("--completed-core-task", completed_core_task), ("--would-use", would_use)):
        if v not in ("y", "n"):
            console.print(f"[red]{name} must be y or n.[/]")
            raise typer.Exit(1)
    ws = _resolve(workspace)
    log_path = stage_dir(ws, "idea") / "prototype-tests.md"
    if not log_path.exists():
        log_path.write_text(PROTOTYPE_TESTS_TEMPLATE)
    with log_path.open("a") as f:
        f.write(
            f"### Tester: {who}\n"
            f"- In target profile: {in_target_profile}\n"
            f"- Completed core task: {completed_core_task}\n"
            f"- Would use: {would_use}\n"
            f"- Quote: {quote}\n\n"
        )
    console.print(f"[green]Logged:[/] {who}")


@idea_app.command()
def verdict(problem_real: str = typer.Option(..., "--problem-real", help="Exit criterion 1: is the problem real and specific? yes or no."),
            solution_fits: str = typer.Option(..., "--solution-fits", help="Exit criterion 2: does the solution fit the validated problem? yes or no."),
            enough_signal: str = typer.Option(..., "--enough-signal", help="Exit criterion 3: enough signal to build an MVP? yes or no."),
            evidence: str = typer.Option(..., "--evidence", help="Evidence references for the call."),
            workspace: Path = WorkspaceOption):
    """Record the go/no-go verdict in 01-idea/verdict.md."""
    answers = {"--problem-real": problem_real, "--solution-fits": solution_fits, "--enough-signal": enough_signal}
    for flag, value in answers.items():
        if value not in ("yes", "no"):
            console.print(f"[red]{flag} must be yes or no.[/]")
            raise typer.Exit(1)
    ws = _resolve(workspace)
    overall = "yes" if all(v == "yes" for v in answers.values()) else "no"
    path = stage_dir(ws, "idea") / "verdict.md"
    path.write_text(
        "# Verdict\n\n"
        f"**Problem real:** {problem_real}\n"
        f"**Solution fits:** {solution_fits}\n"
        f"**Enough signal:** {enough_signal}\n"
        f"**Evidence:** {evidence}\n"
        f"**Verdict:** {overall}\n"
    )
    console.print(f"[green]Written:[/] {path}")
    if overall == "no":
        console.print("[yellow]Verdict is no: the idea stage gate will not pass.[/]")


@mvp_app.command()
def scope(workspace: Path = WorkspaceOption, answers_file: Path = AnswersOption):
    """Decide what v1 DOES and leaves out; writes 02-mvp/scope.md and BUILD_TASK.md."""
    _run(_resolve(workspace), "mvp.scope", answers_file)


@mvp_app.command("build-brief")
def build_brief(workspace: Path = WorkspaceOption):
    """Regenerate 02-mvp/BUILD_TASK.md from scope + CLAUDE.md and write SESSION_TEMPLATE.md."""
    ws = _resolve(workspace)
    try:
        paths = engine.write_build_brief(ws)
    except ValueError as e:
        console.print(f"[red]{e}[/]")
        raise typer.Exit(1)
    for p in paths:
        console.print(f"[green]Written:[/] {p}")


@mvp_app.command("session-log")
def session_log(built: str = typer.Option(..., "--built", help="What shipped this session."),
                decisions: str = typer.Option(..., "--decisions", help="Choices made and why."),
                assumptions: str = typer.Option(..., "--assumptions", help="What you assumed but did not verify."),
                workspace: Path = WorkspaceOption):
    """Append one coding-session entry to 02-mvp/session-log.md (five minutes per session)."""
    ws = _resolve(workspace)
    path = ws / "02-mvp" / "session-log.md"
    if not path.exists():
        path.write_text(engine.SESSION_TEMPLATE + "\n")
    now = datetime.now(timezone.utc).date().isoformat()
    with path.open("a") as f:
        f.write(
            f"\n## Session: {now}\n"
            f"- Built: {built}\n"
            f"- Decisions: {decisions}\n"
            f"- Assumptions: {assumptions}\n"
        )
    console.print(f"[green]Logged:[/] {path}")


@mvp_app.command("survey")
def survey(who: str = typer.Option(..., "--who", help="Who answered."),
           active: str = typer.Option(..., "--active", help="Are they an active user? y or n."),
           answer: str = typer.Option(..., "--answer", help="How disappointed without the product? very|somewhat|not."),
           workspace: Path = WorkspaceOption):
    """Append one Sean Ellis answer to 02-mvp/pmf-survey.md."""
    if active not in ("y", "n"):
        console.print("[red]--active must be y or n.[/]")
        raise typer.Exit(1)
    if answer not in ("very", "somewhat", "not"):
        console.print("[red]--answer must be very, somewhat or not.[/]")
        raise typer.Exit(1)
    ws = _resolve(workspace)
    path = ws / "02-mvp" / "pmf-survey.md"
    if not path.exists():
        path.write_text(
            "# PMF survey\n\n"
            "Sean Ellis question: how would you feel if you could no longer use the "
            "product? Very, somewhat, or not disappointed.\n\n"
        )
    with path.open("a") as f:
        f.write(f"- Who: {who}\n- Active: {active}\n- Answer: {answer}\n\n")
    console.print(f"[green]Logged:[/] {who}")


@mvp_app.command("signal")
def signal(signal_type: str = typer.Option(..., "--type", help="retention, revenue or referral."),
           evidence: str = typer.Option(..., "--evidence", help="The observable evidence for the signal."),
           workspace: Path = WorkspaceOption):
    """Record one PMF signal (a group returns, pays or refers) in 02-mvp/pmf-survey.md."""
    if signal_type not in ("retention", "revenue", "referral"):
        console.print("[red]--type must be retention, revenue or referral.[/]")
        raise typer.Exit(1)
    ws = _resolve(workspace)
    path = ws / "02-mvp" / "pmf-survey.md"
    if not path.exists():
        path.write_text("# PMF survey\n\n")
    with path.open("a") as f:
        f.write(f"- Signal: {signal_type} - {evidence}\n\n")
    console.print(f"[green]Recorded:[/] {signal_type} signal")


@mvp_app.command("pivot")
def pivot(decision: str = typer.Option(..., "--decision", help="adjust, pivot, or back-to-idea."),
          workspace: Path = WorkspaceOption):
    """Record the pivot-diagnostic decision; back-to-idea resets the stage to idea (history kept)."""
    if decision not in ("adjust", "pivot", "back-to-idea"):
        console.print("[red]--decision must be adjust, pivot or back-to-idea.[/]")
        raise typer.Exit(1)
    ws = _resolve(workspace)
    state = load_state(ws)
    state.setdefault("history", []).append(
        {"decision": decision, "from_stage": state["current_stage"],
         "at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    )
    if decision == "back-to-idea":
        state["current_stage"] = "idea"
        save_state(ws, state)
        console.print("[yellow]Back to the idea stage. History is kept in state.json.[/]")
        return
    save_state(ws, state)
    console.print(f"[green]Decision recorded:[/] {decision}")


@launch_app.command("ops")
def ops(workspace: Path = WorkspaceOption, answers_file: Path = AnswersOption):
    """Design the operating system: writes the four 03-launch operating docs."""
    ws = _resolve(workspace)
    for step_id in LAUNCH_OPS_STEPS:
        _run(ws, step_id, answers_file)


@launch_app.command("spec")
def spec(feature: str = typer.Argument(..., help="Feature name; the spec file is named from it."),
         workspace: Path = WorkspaceOption):
    """Create 03-launch/specs/<slug>.md from the spec template's fields."""
    ws = _resolve(workspace)
    template_path = stage_dir(ws, "launch") / "spec-template.md"
    if not template_path.exists():
        console.print("[red]03-launch/spec-template.md missing — run `founder launch ops` first.[/]")
        raise typer.Exit(1)
    fields = _template_fields(template_path.read_text())
    if not fields:
        console.print("[red]spec-template.md has no 'Field: value' lines to copy.[/]")
        raise typer.Exit(1)
    slug = re.sub(r"[^a-z0-9]+", "-", feature.lower()).strip("-") or "spec"
    path = stage_dir(ws, "launch") / "specs" / f"{slug}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [f"# Spec: {feature}", ""]
    lines += [f"{name}: {value}" for name, value in fields]
    path.write_text("\n".join(lines) + "\n")
    console.print(f"[green]Written:[/] {path}")


@launch_app.command("check-spec")
def check_spec(file: Path = typer.Argument(..., help="Spec file to validate.")):
    """Exit 1 while any spec field is empty or a <placeholder>."""
    if not file.exists():
        console.print(f"[red]File not found:[/] {file}")
        raise typer.Exit(1)
    unfilled = [
        f"{name}: {value}"
        for name, value in _template_fields(file.read_text())
        if not value.strip() or is_placeholder(value)
    ]
    if unfilled:
        for item in unfilled:
            console.print(f"[red]Not filled:[/] {item}")
        raise typer.Exit(1)
    console.print("[green]Every spec field is filled.[/]")


@scale_app.command("map")
def map_cmd(workspace: Path = WorkspaceOption, answers_file: Path = AnswersOption):
    """Interview the founder about every decision still going through them; writes 04-scale/decisions.md."""
    _run(_resolve(workspace), "scale.map", answers_file)


@scale_app.command("away-test")
def away_test(workspace: Path = WorkspaceOption, answers_file: Path = AnswersOption):
    """Simulate the founder away for a week; writes away-week.md and delegation-plan.md."""
    ws = _resolve(workspace)
    _run(ws, "scale.away_week", answers_file)
    _run(ws, "scale.delegation_plan", answers_file)


def main():
    app()


if __name__ == "__main__":
    main()
