"""Agent mode: next/prompt/submit drive the whole pipeline with no LLM."""

import json

from typer.testing import CliRunner

from founder_pipeline.cli import app
from founder_pipeline.mock_fixtures import FIXTURES

runner = CliRunner()

EXPECTED_SEQUENCE = [
    "pre-idea",
    "idea.interview",
    "idea.competitors",
    "idea.market",
    "idea.discovery",
    "idea.log",
    "idea.synthesis",
    "idea.assumptions",
    "idea.prototype",
    "idea.test",
    "idea.verdict",
    "challenge",
    "advance",
    "mvp.scope",
    "mvp.architecture",
    "mvp.build_brief",
    "mvp.security",
    "mvp.metrics",
    "mvp.feedback",
    "mvp.pmf",
    "mvp.pivot",
    "challenge",
    "advance",
    "launch.cadence",
    "launch.spec_template",
    "launch.bug_triage",
    "launch.metrics",
    "launch.founder_load",
    "launch.tech_debt",
    "launch.compliance",
    "launch.growth",
    "challenge",
    "advance",
    "scale.map",
    "scale.away_week",
    "scale.delegation_plan",
    "scale.enterprise",
    "scale.moat",
    "scale.lockin",
    "scale.gtm",
    "scale.knowledge",
    "challenge",
    "advance",
    "complete",
]


def _init(tmp_path):
    ws = tmp_path / "ws"
    res = runner.invoke(app, ["init", str(ws), "--name", "Test Startup"])
    assert res.exit_code == 0, res.output
    return ws


def _next(ws):
    res = runner.invoke(app, ["next", "--json", "--workspace", str(ws)])
    assert res.exit_code == 0, res.output
    return json.loads(res.output)


def _submit(ws, step, text):
    return runner.invoke(app, ["submit", step, "-", "--workspace", str(ws)], input=text)


def _challenge_text():
    return (
        "### Counterargument 1\n"
        "Nobody has shown they want this. Kill criteria: testers shrug at the prototype. "
        "Evidence that would change my mind: testers ask when they can buy it.\n\n"
        "**Response:** Five testers said they would pay; two already asked to buy.\n\n"
        "### Counterargument 2\n"
        "An existing tool covers this. Kill criteria: testers already pay for one. "
        "Evidence that would change my mind: testers describe workarounds they hate.\n\n"
        "**Response:** Existing tools only cover the doc-conversion half of the work.\n"
    )


def _log_interviews(ws, n=5):
    for i in range(n):
        res = runner.invoke(
            app, ["idea", "log", "--who", f"interview {i}", "--persona", "solo founder",
                  "--has-problem", "y", "--last-time", "last Tuesday",
                  "--workaround", "spreadsheet", "--pain", "4", "--workspace", str(ws)]
        )
        assert res.exit_code == 0, res.output


def _log_testers(ws, n=5):
    for i in range(n):
        res = runner.invoke(
            app, ["idea", "test", "--who", f"tester {i}", "--in-target-profile", "y",
                  "--completed-core-task", "y", "--would-use", "y",
                  "--quote", "when can I use this?", "--workspace", str(ws)]
        )
        assert res.exit_code == 0, res.output


def _do_step(ws, step):
    """Perform one step the way an agent would: prompt, then act."""
    if step in ("complete",):
        return
    if step == "idea.log":
        _log_interviews(ws)
        return
    if step == "idea.test":
        _log_testers(ws)
        return
    if step == "mvp.build_brief":
        res = runner.invoke(app, ["mvp", "build-brief", "--workspace", str(ws)])
        assert res.exit_code == 0, res.output
        return
    if step == "mvp.pmf":
        res = runner.invoke(app, ["mvp", "survey", "--who", "user 1", "--active", "y",
                                  "--answer", "very", "--workspace", str(ws)])
        assert res.exit_code == 0, res.output
        res = runner.invoke(app, ["mvp", "signal", "--type", "retention",
                                  "--evidence", "users came back unprompted", "--workspace", str(ws)])
        assert res.exit_code == 0, res.output
        return
    if step == "idea.verdict":
        res = runner.invoke(app, ["idea", "verdict", "--problem-real", "yes",
                                  "--solution-fits", "yes", "--enough-signal", "yes",
                                  "--evidence", "5 of 5 confirmed", "--workspace", str(ws)])
    elif step == "advance":
        res = runner.invoke(app, ["advance", "--workspace", str(ws)])
    elif step in ("challenge", "pre-idea"):
        res = _submit(ws, step, _challenge_text())
    else:
        res = runner.invoke(app, ["prompt", step, "--workspace", str(ws)])
        assert res.exit_code == 0, res.output
        fixture = FIXTURES[step]
        res = _submit(ws, step, fixture)
    assert res.exit_code == 0, res.output


def test_full_pipeline_via_next_prompt_submit_reaches_complete(tmp_path):
    """next() at every point of a full run; only agent-mode commands drive it."""
    ws = _init(tmp_path)
    first = _next(ws)
    assert first["step"] == "pre-idea"
    assert first["gate_status"] == "fail"
    assert "00-challenge.md missing" in first["why"]
    for step in EXPECTED_SEQUENCE:
        info = _next(ws)
        assert info["step"] == step, info
        _do_step(ws, step)
    final = _next(ws)
    assert final["step"] == "complete"
    status = runner.invoke(app, ["status", "--workspace", str(ws)])
    assert "complete" in status.output


def test_submit_fails_gate_but_saves(tmp_path):
    ws = _init(tmp_path)
    res = _submit(ws, "idea.interview", "## Who has it\neveryone\n")
    assert res.exit_code == 1
    assert (ws / "01-idea" / "problem.md").exists()
    assert "FAIL" in res.output
    res = _submit(ws, "idea.interview", FIXTURES["idea.interview"])
    assert res.exit_code == 0, res.output
    assert "PASS" in res.output


def test_submit_strips_sentinels_and_runs_followups(tmp_path):
    ws = _init(tmp_path)
    res = _submit(ws, "idea.interview", f"<<<ARTIFACT\n{FIXTURES['idea.interview']}\nARTIFACT>>>")
    assert res.exit_code == 0, res.output
    assert "<<<ARTIFACT" not in (ws / "01-idea" / "problem.md").read_text()
    res = _submit(ws, "idea.prototype", FIXTURES["idea.prototype"])
    assert res.exit_code == 0, res.output
    assert (ws / "01-idea" / "PROTOTYPE_TASK.md").exists()
    res = _submit(ws, "mvp.scope", FIXTURES["mvp.scope"])
    assert res.exit_code == 0, res.output
    assert (ws / "02-mvp" / "BUILD_TASK.md").exists()
    state = json.loads((ws / "state.json").read_text())
    assert state["submissions"]["mvp.scope"]["passed"] is True


def test_submit_challenge_targets_current_stage(tmp_path):
    ws = _init(tmp_path)
    res = _submit(ws, "pre-idea", _challenge_text())
    assert res.exit_code == 0, res.output
    assert (ws / "00-challenge.md").exists()
    res = _submit(ws, "challenge", _challenge_text())
    assert res.exit_code == 0, res.output
    assert (ws / "01-idea" / "challenge.md").exists()


def test_prompt_includes_injected_context_and_output_format(tmp_path):
    ws = _init(tmp_path)
    (ws / "01-idea" / "problem.md").write_text(FIXTURES["idea.interview"])
    res = runner.invoke(app, ["prompt", "mvp.scope", "--workspace", str(ws)])
    assert res.exit_code == 0, res.output
    assert "## Does" in res.output  # the prompt body
    assert "## Problem" in res.output  # injected context
    assert "founder submit mvp.scope" in res.output
    res = runner.invoke(app, ["prompt", "--list"])
    assert "idea.interview" in res.output
    assert "scale.delegation_plan" in res.output


def test_prompt_stage_challenge_injects_artifacts(tmp_path):
    ws = _init(tmp_path)
    (ws / "01-idea" / "problem.md").write_text(FIXTURES["idea.interview"])
    res = runner.invoke(app, ["prompt", "challenge", "--workspace", str(ws)])
    assert res.exit_code == 0, res.output
    assert "## problem.md" in res.output


def test_prompt_scale_away_week_injects_decisions(tmp_path):
    ws = _init(tmp_path)
    (ws / "04-scale" / "decisions.md").write_text(FIXTURES["scale.map"])
    res = runner.invoke(app, ["prompt", "scale.away_week", "--workspace", str(ws)])
    assert res.exit_code == 0, res.output
    assert "Ship or hold a release to production" in res.output


def test_next_advance_step_names_failing_gate(tmp_path):
    ws = _init(tmp_path)
    _submit(ws, "pre-idea", _challenge_text())
    _submit(ws, "idea.interview", FIXTURES["idea.interview"])
    _submit(ws, "idea.competitors", FIXTURES["idea.competitors"])
    _submit(ws, "idea.market", FIXTURES["idea.market"])
    _submit(ws, "idea.discovery", FIXTURES["idea.discovery"])
    _log_interviews(ws)
    _submit(ws, "idea.synthesis", FIXTURES["idea.synthesis"])
    _submit(ws, "idea.assumptions", FIXTURES["idea.assumptions"])
    _submit(ws, "idea.prototype", FIXTURES["idea.prototype"])
    _log_testers(ws)
    res = runner.invoke(app, ["idea", "verdict", "--problem-real", "yes", "--solution-fits", "yes",
                              "--enough-signal", "yes", "--evidence", "ok", "--workspace", str(ws)])
    assert res.exit_code == 0, res.output
    _submit(ws, "challenge", _challenge_text())
    info = _next(ws)
    assert info["step"] == "advance"
    assert info["gate_status"] == "pass"
    # A failing gate is named with its fix: break the verdict, expect the reason.
    (ws / "01-idea" / "verdict.md").write_text(
        "# Verdict\n\n**Problem real:** yes\n**Solution fits:** yes\n"
        "**Enough signal:** yes\n**Evidence:** ok\n**Verdict:** no\n"
    )
    info = _next(ws)
    assert info["step"] == "advance"
    assert info["gate_status"] == "fail"
    assert "verdict is no" in info["why"]


def test_prompt_challenge_includes_founder_response_slot(tmp_path):
    ws = _init(tmp_path)
    for step in ("pre-idea", "challenge"):
        res = runner.invoke(app, ["prompt", step, "--workspace", str(ws)])
        assert res.exit_code == 0, res.output
        assert "**Response:** <the founder's own words>" in res.output
        assert "never write the founder's response yourself" in res.output


def test_next_gate_hints_are_agent_mode(tmp_path):
    ws = _init(tmp_path)
    info = _next(ws)
    assert info["step"] == "pre-idea"
    assert "founder challenge" not in info["why"]
    assert "founder prompt pre-idea" in info["why"]
    _submit(ws, "pre-idea", _challenge_text())
    info = _next(ws)
    assert info["step"] == "idea.interview"
    assert "founder challenge" not in info["why"]
    assert "founder prompt idea.interview" in info["why"]
