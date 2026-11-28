"""Agent mode: `founder next`, `founder prompt`, `founder submit`.

In agent mode the agent is the LLM: it runs the step in chat with the founder,
writes the artifact, and the CLI only supplies the step prompt, validates gates
and tracks state. `next` reads state.json plus the files on disk and returns the
single next action; `prompt` prints the step prompt with the same context the
LLM path injects; `submit` writes the artifact through the same writers the LLM
commands use and runs the step's gate.
"""

from pathlib import Path

from .gates import GateResult, check_challenge, run_gates
from .session import extract_artifact
from .stages.challenge import collect_artifacts, write_challenge_file
from .stages.idea import (
    confirmed_testers,
    gate_interview,
    gate_prototype,
    verdict_recorded,
    write_guide,
    write_problem,
    write_prototype,
)
from .stages.launch import check_ops_doc, write_ops_doc
from .stages.mvp import _problem_context, gate_scope, write_build_task, write_scope
from .stages.scale import (
    _ops_context,
    gate_decisions,
    gate_delegation,
    write_away_week,
    write_decisions,
    write_delegation_plan,
)
from .state import challenge_path, load_config, load_state, save_state, stage_dir

PROMPTS = Path(__file__).parent / "prompts"

PROMPT_FILES = {
    "pre-idea": "challenge.md",
    "challenge": "challenge.md",
    "idea.interview": "idea_interview.md",
    "idea.prototype": "idea_prototype.md",
    "idea.test_guide": "idea_test_guide.md",
    "mvp.scope": "mvp_scope.md",
    "launch.cadence": "launch_cadence.md",
    "launch.spec_template": "launch_spec_template.md",
    "launch.bug_triage": "launch_bug_triage.md",
    "launch.weekly_metrics": "launch_weekly_metrics.md",
    "scale.map": "scale_map.md",
    "scale.away_week": "scale_away_test.md",
    "scale.delegation_plan": "scale_away_test.md",
}


def _f(ws: Path, stage: str, name: str) -> Path:
    return stage_dir(ws, stage) / name


def _challenge_step(stage: str) -> dict:
    return {
        "stage": stage,
        "step": "challenge",
        "command": "founder prompt challenge",
        "prompt_file": PROMPT_FILES["challenge"],
        "artifacts": lambda ws: [challenge_path(ws, stage)],
        "done": lambda ws: check_challenge(ws, stage).passed,
        "gate": lambda ws: check_challenge(ws, stage),
        "why": "the stage challenge is missing or has unanswered counterarguments",
    }


def _advance_step(stage: str) -> dict:
    return {
        "stage": stage,
        "step": "advance",
        "command": "founder advance",
        "prompt_file": None,
        "artifacts": lambda ws: [],
        "done": lambda ws: load_state(ws)["current_stage"] != stage,
        "gate": None,
        "why": "all stage steps are done",
    }


def _artifact_step(stage, step, artifacts, gate, why, prompt_file=None, command=None) -> dict:
    return {
        "stage": stage,
        "step": step,
        "command": command or f"founder prompt {step}",
        "prompt_file": prompt_file,
        "artifacts": artifacts,
        "done": (lambda ws, _g=gate: _g(ws).passed) if gate else None,
        "gate": gate,
        "why": why,
    }


def _pipeline_steps() -> list[dict]:
    idea = "idea"
    launch = "launch"
    scale = "scale"
    steps = [
        {
            "stage": "pre-idea",
            "step": "pre-idea",
            "command": "founder prompt pre-idea",
            "prompt_file": PROMPT_FILES["pre-idea"],
            "artifacts": lambda ws: [challenge_path(ws, "pre-idea")],
            "done": lambda ws: challenge_path(ws, "pre-idea").exists(),
            "gate": lambda ws: check_challenge(ws, "pre-idea"),
            "why": "no pre-idea challenge yet: argue against the startup before anything else",
        }
    ]
    steps += [
        _artifact_step(
            idea, "idea.interview",
            lambda ws: [_f(ws, idea, "problem.md")], gate_interview,
            "problem.md missing or not concrete", PROMPT_FILES["idea.interview"],
        ),
        _artifact_step(
            idea, "idea.prototype",
            lambda ws: [_f(ws, idea, "prototype-spec.md"), _f(ws, idea, "PROTOTYPE_TASK.md")],
            gate_prototype,
            "prototype-spec.md missing or not cut to one feature", PROMPT_FILES["idea.prototype"],
        ),
        {
            "stage": idea,
            "step": "idea.test_guide",
            "command": "founder prompt idea.test_guide",
            "prompt_file": PROMPT_FILES["idea.test_guide"],
            "artifacts": lambda ws: [_f(ws, idea, "interview-guide.md"), _f(ws, idea, "feedback-log.md")],
            "done": lambda ws: _f(ws, idea, "interview-guide.md").exists()
            and _f(ws, idea, "feedback-log.md").exists(),
            "gate": None,
            "why": "write the user-test interview guide",
        },
        {
            "stage": idea,
            "step": "idea.log",
            "command": "founder idea log --who NAME --has-problem y|n --would-use y|n",
            "prompt_file": None,
            "artifacts": lambda ws: [_f(ws, idea, "feedback-log.md")],
            "done": lambda ws: confirmed_testers(ws) >= load_config(ws).get("min_testers", 5),
            "gate": None,
            "why": lambda ws: (
                f"{confirmed_testers(ws)} of {load_config(ws).get('min_testers', 5)} testers "
                "have confirmed the problem; log each one with `founder idea log`"
            ),
        },
        {
            "stage": idea,
            "step": "idea.verdict",
            "command": "founder idea verdict yes|no --reason ...",
            "prompt_file": None,
            "artifacts": lambda ws: [_f(ws, idea, "verdict.md")],
            "done": verdict_recorded,
            "gate": None,
            "why": "the go/no-go call is the founder's; record it",
        },
        _challenge_step(idea),
        _advance_step(idea),
        _artifact_step(
            "mvp", "mvp.scope",
            lambda ws: [_f(ws, "mvp", "scope.md")], gate_scope,
            "scope.md missing or not cut to the problem", PROMPT_FILES["mvp.scope"],
        ),
        _challenge_step("mvp"),
        _advance_step("mvp"),
    ]
    for step_name, doc in (
        ("launch.cadence", "shipping-cadence.md"),
        ("launch.spec_template", "spec-template.md"),
        ("launch.bug_triage", "bug-triage.md"),
        ("launch.weekly_metrics", "weekly-metrics.md"),
    ):
        steps.append(
            _artifact_step(
                launch, step_name,
                lambda ws, _d=doc: [_f(ws, launch, _d)],
                lambda ws, _d=doc: check_ops_doc(ws, _d),
                "the operating doc is missing or too thin", PROMPT_FILES[step_name],
            )
        )
    steps += [
        _challenge_step(launch),
        _advance_step(launch),
        _artifact_step(
            scale, "scale.map",
            lambda ws: [_f(ws, scale, "decisions.md")], gate_decisions,
            "decisions.md missing or has malformed rows", PROMPT_FILES["scale.map"],
        ),
        {
            "stage": scale,
            "step": "scale.away_week",
            "command": "founder prompt scale.away_week",
            "prompt_file": PROMPT_FILES["scale.away_week"],
            "artifacts": lambda ws: [_f(ws, scale, "away-week.md")],
            "done": lambda ws: _f(ws, scale, "away-week.md").exists(),
            "gate": None,
            "why": "simulate the founder away for a week before the delegation plan",
        },
        _artifact_step(
            scale, "scale.delegation_plan",
            lambda ws: [_f(ws, scale, "delegation-plan.md")], gate_delegation,
            "delegation-plan.md missing or does not cover every yes-row decision",
            PROMPT_FILES["scale.delegation_plan"],
        ),
        _challenge_step(scale),
        _advance_step(scale),
    ]
    return steps


# LLM-path command hints in gate messages, mapped to their agent-mode commands.
_AGENT_HINTS = {
    "founder idea interview": "founder prompt idea.interview, then `founder submit idea.interview <file>`",
    "founder idea prototype": "founder prompt idea.prototype, then `founder submit idea.prototype <file>`",
    "founder idea test": "founder prompt idea.test_guide, then `founder submit idea.test_guide <file>`",
    "founder mvp scope": "founder prompt mvp.scope, then `founder submit mvp.scope <file>`",
    "founder launch ops": "founder prompt launch.cadence (and the other three launch steps), "
    "then `founder submit <step> <file>`",
    "founder scale map": "founder prompt scale.map, then `founder submit scale.map <file>`",
    "founder scale away-test": "founder prompt scale.away_week, then `founder submit scale.away_week <file>`",
}


def _agent_hint(msg: str, stage: str) -> str:
    hints = dict(_AGENT_HINTS)
    if stage == "pre-idea":
        hints[f"founder challenge {stage}"] = (
            "founder prompt pre-idea, then `founder submit pre-idea <file>`"
        )
    else:
        hints[f"founder challenge {stage}"] = (
            "founder prompt challenge, then `founder submit challenge <file>`"
        )
    for old, new in hints.items():
        msg = msg.replace(old, new)
    return msg


def _info(ws: Path, s: dict) -> dict:
    why = s["why"]
    why = why(ws) if callable(why) else why
    gate_status = None
    if s["step"] == "advance":
        failed = [r for r in run_gates(ws, s["stage"]) if not r.passed]
        if failed:
            gate_status = "fail"
            why = "failing gate: " + "; ".join(f"{r.name}: {r.message}" for r in failed)
        else:
            gate_status = "pass"
            why = "all stage gates pass"
    elif (gate := s.get("gate")) is not None:
        r = gate(ws)
        gate_status = "pass" if r.passed else "fail"
        if not r.passed:
            why = f"{r.name}: {r.message}"
    return {
        "stage": s["stage"],
        "step": s["step"],
        "command": s["command"],
        "prompt_path": str(PROMPTS / s["prompt_file"]) if s.get("prompt_file") else None,
        "artifact_paths": [str(p.relative_to(ws)) for p in s["artifacts"](ws)],
        "gate_status": gate_status,
        "why": _agent_hint(why, s["stage"]),
    }


def next_action(ws: Path) -> dict:
    """The single next action for this workspace, from state.json plus disk."""
    state = load_state(ws)
    if state["current_stage"] == "done":
        return {
            "stage": "done",
            "step": "complete",
            "command": None,
            "prompt_path": None,
            "artifact_paths": [],
            "gate_status": "pass",
            "why": "all stages complete",
        }
    for s in _pipeline_steps():
        if not s["done"](ws):
            return _info(ws, s)
    raise RuntimeError("pipeline has no next step but is not done")  # pragma: no cover


def _p(name: str) -> str:
    return (PROMPTS / name).read_text()


def _prompt_challenge(ws: Path) -> str:
    stage = load_state(ws)["current_stage"]
    if stage == "done":
        raise ValueError("pipeline is complete; nothing left to challenge")
    return (
        _p("challenge.md")
        + "\n\nStage artifacts:\n"
        + collect_artifacts(ws, stage)
        + CHALLENGE_AGENT_FORMAT
    )


def _launch_context(ws: Path) -> str:
    scope = _f(ws, "mvp", "scope.md")
    if not scope.exists():
        raise ValueError(
            "02-mvp/scope.md missing — run `founder prompt mvp.scope`, "
            "then `founder submit mvp.scope <file>`"
        )
    return (
        "\nThe MVP scope, for context:\n" + scope.read_text()
    )


def _decisions_context(ws: Path) -> str:
    d = _f(ws, "scale", "decisions.md")
    if not d.exists():
        raise ValueError(
            "04-scale/decisions.md missing — run `founder prompt scale.map`, "
            "then `founder submit scale.map <file>`"
        )
    return d.read_text()


PROMPT_STEPS = {
    "pre-idea": lambda ws: _p("challenge.md")
    + "\n\nNo artifacts yet. Ask the founder to describe the startup idea in a few "
    "sentences, then argue against building it at all."
    + CHALLENGE_AGENT_FORMAT,
    "challenge": _prompt_challenge,
    "idea.interview": lambda ws: _p("idea_interview.md"),
    "idea.prototype": lambda ws: _p("idea_prototype.md"),
    "idea.test_guide": lambda ws: _p("idea_test_guide.md"),
    "mvp.scope": lambda ws: _p("mvp_scope.md") + "\n\nFounder context:\n" + _problem_context(ws),
    "launch.cadence": lambda ws: _p("launch_cadence.md") + _launch_context(ws),
    "launch.spec_template": lambda ws: _p("launch_spec_template.md") + _launch_context(ws),
    "launch.bug_triage": lambda ws: _p("launch_bug_triage.md") + _launch_context(ws),
    "launch.weekly_metrics": lambda ws: _p("launch_weekly_metrics.md") + _launch_context(ws),
    "scale.map": lambda ws: _p("scale_map.md") + "\n\nLaunch ops context:\n" + _ops_context(ws),
    "scale.away_week": lambda ws: _p("scale_away_test.md")
    + "\n\nDecisions table, for context:\n"
    + _decisions_context(ws),
    "scale.delegation_plan": lambda ws: _p("scale_away_test.md")
    + "\n\nDecisions table, for context:\n"
    + _decisions_context(ws)
    + "\n\nThe away week you just wrote:\n"
    + _f(ws, "scale", "away-week.md").read_text()
    + "\n\nNow write ONLY the phase 2 delegation plan.",
}

FOOTER = (
    "\n\n## Required output format\n\n"
    "Run this step in chat with the founder: one question at a time, and never invent "
    "their answers or user-test results. The format above is the required shape of the "
    "final artifact. When it is final, save it to a file and run:\n\n"
    "    founder submit {step} <file>\n\n"
    "<<<ARTIFACT / ARTIFACT>>> sentinels in the file are stripped on submit.\n"
)


def prompt_for(ws: Path, step: str) -> str:
    """The step's prompt markdown with the LLM path's context injected."""
    if step not in PROMPT_STEPS:
        raise ValueError(f"unknown step {step!r}; expected one of: {', '.join(PROMPT_STEPS)}")
    return PROMPT_STEPS[step](ws) + FOOTER.format(step=step)


def _current_stage(ws: Path) -> str:
    stage = load_state(ws)["current_stage"]
    if stage == "done":
        raise ValueError("pipeline is complete; nothing left to submit")
    return stage


CHALLENGE_AGENT_FORMAT = (
    "\n\n## Agent output format\n\n"
    "One heading per counterargument. After each counterargument's body, record\n"
    "the founder's response verbatim:\n\n"
    "### Counterargument 1\n"
    "<argument, kill criteria, evidence that would change your mind>\n\n"
    "**Response:** <the founder's own words>\n\n"
    "Ask the founder for a response to every counterargument and record it\n"
    "verbatim; never write the founder's response yourself.\n"
)


def _sub_challenge(ws: Path, text: str, stage: str):
    path = write_challenge_file(ws, stage, text)
    return [path], [check_challenge(ws, stage)]


def _sub_ops(ws: Path, text: str, name: str):
    path = write_ops_doc(ws, name, text)
    return [path], [check_ops_doc(ws, name)]


def _sub_scope(ws: Path, text: str):
    path, result = write_scope(ws, text)
    if result.passed:
        write_build_task(ws, text)
    return [path], [result]


SUBMITTERS = {
    "pre-idea": lambda ws, text: _sub_challenge(ws, text, "pre-idea"),
    "challenge": lambda ws, text: _sub_challenge(ws, text, _current_stage(ws)),
    "idea.interview": lambda ws, text: ([write_problem(ws, text)], [gate_interview(ws)]),
    "idea.prototype": lambda ws, text: ([write_prototype(ws, text)], [gate_prototype(ws)]),
    "idea.test_guide": lambda ws, text: ([write_guide(ws, text)], []),
    "mvp.scope": _sub_scope,
    "launch.cadence": lambda ws, text: _sub_ops(ws, text, "shipping-cadence.md"),
    "launch.spec_template": lambda ws, text: _sub_ops(ws, text, "spec-template.md"),
    "launch.bug_triage": lambda ws, text: _sub_ops(ws, text, "bug-triage.md"),
    "launch.weekly_metrics": lambda ws, text: _sub_ops(ws, text, "weekly-metrics.md"),
    "scale.map": lambda ws, text: ([write_decisions(ws, text)], [gate_decisions(ws)]),
    "scale.away_week": lambda ws, text: ([write_away_week(ws, text)], []),
    "scale.delegation_plan": lambda ws, text: (
        [write_delegation_plan(ws, text)],
        [gate_delegation(ws)],
    ),
}


def submit_artifact(ws: Path, step: str, text: str) -> tuple[list[Path], list[GateResult]]:
    """Save the artifact via the shared writer, run the step's gate, record it."""
    if step not in SUBMITTERS:
        raise ValueError(f"unknown step {step!r}; expected one of: {', '.join(SUBMITTERS)}")
    stripped = extract_artifact(text)
    if stripped is not None:
        text = stripped
    paths, results = SUBMITTERS[step](ws, text)
    state = load_state(ws)
    state.setdefault("submissions", {})[step] = {
        "file": str(paths[0].relative_to(ws)),
        "passed": all(r.passed for r in results),
    }
    save_state(ws, state)
    return paths, results
