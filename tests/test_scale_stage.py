import json
from pathlib import Path

from typer.testing import CliRunner

from founder_pipeline import engine
from founder_pipeline.cli import app

runner = CliRunner()


def gate_decisions(ws):
    return engine.step_gate(ws, "scale.map")


def gate_delegation(ws):
    return engine.step_gate(ws, "scale.delegation_plan")

FIXTURES = Path(__file__).parent / "fixtures"
ANSWERS = FIXTURES / "answers.yaml"
CHALLENGE = FIXTURES / "challenge.yaml"


def _init(tmp_path):
    ws = tmp_path / "ws"
    res = runner.invoke(app, ["init", str(ws), "--name", "Test Startup"])
    assert res.exit_code == 0, res.output
    return ws


def _run(cmd):
    res = runner.invoke(app, cmd)
    assert res.exit_code == 0, res.output


def test_scale_map_writes_decisions_and_passes_gate(tmp_path):
    ws = _init(tmp_path)
    _run(["scale", "map", "--workspace", str(ws), "--answers-file", str(ANSWERS)])
    text = (ws / "04-scale" / "decisions.md").read_text()
    assert "| Decision | Frequency | Approver now | Stalls if away a week |" in text
    assert gate_decisions(ws).passed


def test_scale_gate_fails_on_missing_rows_or_bad_yes_no(tmp_path):
    ws = _init(tmp_path)
    d = ws / "04-scale"
    result = gate_decisions(ws)
    assert not result.passed
    (d / "decisions.md").write_text(
        "# Decisions\n\n| Decision | Frequency | Approver now | Stalls if away a week |\n"
        "| --- | --- | --- | --- |\n"
        "| Ship releases | Weekly | Founder | maybe |\n"
    )
    result = gate_decisions(ws)
    assert not result.passed
    assert "yes or no" in result.message
    (d / "decisions.md").write_text(
        "# Decisions\n\n| Decision | Frequency | Approver now | Stalls if away a week |\n"
        "| --- | --- | --- | --- |\n"
    )
    result = gate_decisions(ws)
    assert not result.passed


def test_scale_away_test_writes_plan_and_passes_gate(tmp_path):
    ws = _init(tmp_path)
    _run(["scale", "map", "--workspace", str(ws), "--answers-file", str(ANSWERS)])
    _run(["scale", "away-test", "--workspace", str(ws), "--answers-file", str(ANSWERS)])
    week = (ws / "04-scale" / "away-week.md").read_text()
    assert "## Monday" in week
    plan = (ws / "04-scale" / "delegation-plan.md").read_text()
    assert "| Decision | New owner or rule |" in plan
    assert gate_delegation(ws).passed


def test_scale_delegation_gate_fails_when_yes_row_missing(tmp_path):
    ws = _init(tmp_path)
    _run(["scale", "map", "--workspace", str(ws), "--answers-file", str(ANSWERS)])
    plan = ws / "04-scale" / "delegation-plan.md"
    # both yes-rows covered -> pass
    plan.write_text(
        "# Delegation plan\n\n| Decision | New owner or rule |\n| --- | --- |\n"
        "| Ship or hold a release to production | On-call engineer |\n"
        "| Refunds above 50 dollars | Support lead, up to 200 dollars |\n"
    )
    assert gate_delegation(ws).passed
    # one yes-row missing -> fail
    plan.write_text(
        "# Delegation plan\n\n| Decision | New owner or rule |\n| --- | --- |\n"
        "| Ship or hold a release to production | On-call engineer |\n"
    )
    result = gate_delegation(ws)
    assert not result.passed
    assert "Refunds" in result.message
    # empty owner -> fail
    plan.write_text(
        "# Delegation plan\n\n| Decision | New owner or rule |\n| --- | --- |\n"
        "| Ship or hold a release to production | On-call engineer |\n"
        "| Refunds above 50 dollars | <owner> |\n"
    )
    result = gate_delegation(ws)
    assert not result.passed
    assert "no owner" in result.message


def test_away_test_blocked_without_decisions(tmp_path):
    ws = _init(tmp_path)
    res = runner.invoke(app, ["scale", "away-test", "--workspace", str(ws), "--answers-file", str(ANSWERS)])
    assert res.exit_code == 1
    assert "decisions.md" in res.output


def test_full_pipeline_end_to_end(tmp_path):
    ws = _init(tmp_path)
    _run([
        "challenge", "pre-idea",
        "--idea", "A tool that turns client API docs into draft integrations",
        "--answers-file", str(CHALLENGE),
        "--workspace", str(ws),
    ])
    assert (ws / "00-challenge.md").exists()
    for cmd in (["run", "idea.interview"], ["run", "idea.discovery"],
                ["run", "idea.assumptions"], ["idea", "prototype"]):
        _run([*cmd, "--workspace", str(ws), "--answers-file", str(ANSWERS)])
    for step in ("idea.competitors", "idea.market"):
        _run(["skip", step, "--reason", "not now", "--workspace", str(ws)])
    for i in range(5):
        _run(["idea", "log", "--who", f"interview {i}", "--persona", "solo founder",
              "--has-problem", "y", "--last-time", "last Tuesday", "--workaround", "copy-paste",
              "--pain", "4", "--workspace", str(ws)])
    _run(["run", "idea.synthesis", "--workspace", str(ws), "--answers-file", str(ANSWERS)])
    for i in range(5):
        _run(["idea", "test", "--who", f"tester {i}", "--in-target-profile", "y",
              "--completed-core-task", "y", "--would-use", "y", "--quote", "want it",
              "--workspace", str(ws)])
    _run(["idea", "verdict", "--problem-real", "yes", "--solution-fits", "yes",
          "--enough-signal", "yes", "--evidence", "testers want it", "--workspace", str(ws)])
    _run(["challenge", "--workspace", str(ws), "--answers-file", str(CHALLENGE)])
    _run(["advance", "--workspace", str(ws)])
    _run(["mvp", "scope", "--workspace", str(ws), "--answers-file", str(ANSWERS)])
    _run(["run", "mvp.architecture", "--workspace", str(ws), "--answers-file", str(ANSWERS)])
    _run(["mvp", "build-brief", "--workspace", str(ws)])
    _run(["run", "mvp.security", "--workspace", str(ws), "--answers-file", str(ANSWERS)])
    _run(["run", "mvp.metrics", "--workspace", str(ws), "--answers-file", str(ANSWERS)])
    _run(["mvp", "survey", "--who", "user 1", "--active", "y", "--answer", "very", "--workspace", str(ws)])
    _run(["mvp", "signal", "--type", "retention", "--evidence", "users came back unprompted", "--workspace", str(ws)])
    for step in ("mvp.feedback", "mvp.pivot"):
        _run(["skip", step, "--reason", "not now", "--workspace", str(ws)])
    _run(["challenge", "--workspace", str(ws), "--answers-file", str(CHALLENGE)])
    _run(["advance", "--workspace", str(ws)])
    _run(["launch", "ops", "--workspace", str(ws), "--answers-file", str(ANSWERS)])
    _run(["challenge", "--workspace", str(ws), "--answers-file", str(CHALLENGE)])
    _run(["advance", "--workspace", str(ws)])
    _run(["scale", "map", "--workspace", str(ws), "--answers-file", str(ANSWERS)])
    _run(["scale", "away-test", "--workspace", str(ws), "--answers-file", str(ANSWERS)])
    _run(["challenge", "--workspace", str(ws), "--answers-file", str(CHALLENGE)])
    _run(["advance", "--workspace", str(ws)])
    state = json.loads((ws / "state.json").read_text())
    assert state["current_stage"] == "done"
    assert state["completed"] == ["idea", "mvp", "launch", "scale"]
    res = runner.invoke(app, ["status", "--workspace", str(ws)])
    assert res.exit_code == 0, res.output
    assert "complete" in res.output
