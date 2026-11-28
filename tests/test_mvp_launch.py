import json

from typer.testing import CliRunner

from founder_pipeline import engine
from founder_pipeline.cli import app

runner = CliRunner()


def gate_scope(ws):
    return engine.step_gate(ws, "mvp.scope")


LAUNCH_OPS = ("launch.cadence", "launch.spec_template", "launch.bug_triage", "launch.metrics")


def gate_ops(ws):
    for step_id in LAUNCH_OPS:
        r = engine.step_gate(ws, step_id)
        if not r.passed:
            return r
    return engine.step_gate(ws, "launch.cadence")

ANSWERS = "- I am the founder and I have this problem.\n"
CHALLENGE_ANSWERS = "- They will not pay.\n- Existing tools already solve it.\n"


def _init(tmp_path):
    ws = tmp_path / "ws"
    res = runner.invoke(app, ["init", str(ws), "--name", "Test Startup"])
    assert res.exit_code == 0, res.output
    return ws


def _write_answers(tmp_path, name, text):
    p = tmp_path / name
    p.write_text(text)
    return p


def _run_idea_stage(tmp_path, ws):
    answers = _write_answers(tmp_path, "answers.yaml", ANSWERS)
    for cmd in (["idea", "interview"], ["run", "idea.discovery"],
                ["run", "idea.assumptions"], ["idea", "prototype"]):
        res = runner.invoke(app, [*cmd, "--workspace", str(ws), "--answers-file", str(answers)])
        assert res.exit_code == 0, res.output
    for step in ("idea.competitors", "idea.market"):
        res = runner.invoke(app, ["skip", step, "--reason", "not now", "--workspace", str(ws)])
        assert res.exit_code == 0, res.output
    for i in range(5):
        res = runner.invoke(
            app,
            ["idea", "log", "--who", f"interview {i}", "--persona", "solo founder",
             "--has-problem", "y", "--last-time", "last Tuesday", "--workaround", "copy-paste",
             "--pain", "4", "--workspace", str(ws)],
        )
        assert res.exit_code == 0, res.output
    res = runner.invoke(app, ["run", "idea.synthesis", "--workspace", str(ws), "--answers-file", str(answers)])
    assert res.exit_code == 0, res.output
    for i in range(5):
        res = runner.invoke(
            app,
            ["idea", "test", "--who", f"tester {i}", "--in-target-profile", "y",
             "--completed-core-task", "y", "--would-use", "y", "--quote", "want it",
             "--workspace", str(ws)],
        )
        assert res.exit_code == 0, res.output
    res = runner.invoke(
        app, ["idea", "verdict", "--problem-real", "yes", "--solution-fits", "yes",
              "--enough-signal", "yes", "--evidence", "testers want it", "--workspace", str(ws)]
    )
    assert res.exit_code == 0, res.output
    challenge = _write_answers(tmp_path, "challenge.yaml", CHALLENGE_ANSWERS)
    res = runner.invoke(app, ["challenge", "--workspace", str(ws), "--answers-file", str(challenge)])
    assert res.exit_code == 0, res.output
    res = runner.invoke(app, ["advance", "--workspace", str(ws)])
    assert res.exit_code == 0, res.output


def _run_mvp_stage(tmp_path, ws):
    answers = _write_answers(tmp_path, "answers.yaml", ANSWERS)
    res = runner.invoke(app, ["mvp", "scope", "--workspace", str(ws), "--answers-file", str(answers)])
    assert res.exit_code == 0, res.output
    challenge = _write_answers(tmp_path, "challenge.yaml", CHALLENGE_ANSWERS)
    res = runner.invoke(app, ["challenge", "--workspace", str(ws), "--answers-file", str(challenge)])
    assert res.exit_code == 0, res.output
    res = runner.invoke(app, ["advance", "--workspace", str(ws)])
    assert res.exit_code == 0, res.output


def test_mvp_scope_writes_artifacts_and_passes_gate(tmp_path):
    ws = _init(tmp_path)
    _run_idea_stage(tmp_path, ws)
    answers = _write_answers(tmp_path, "answers.yaml", ANSWERS)
    res = runner.invoke(app, ["mvp", "scope", "--workspace", str(ws), "--answers-file", str(answers)])
    assert res.exit_code == 0, res.output
    scope = (ws / "02-mvp" / "scope.md").read_text()
    assert "## Does" in scope
    assert "(problem:" in scope
    assert "## Deliberately leaves out" in scope
    assert gate_scope(ws).passed
    brief = (ws / "02-mvp" / "BUILD_TASK.md").read_text()
    assert "Paste a client API doc" in brief  # a Does bullet, in scope
    assert "Marketplace" in brief  # a leave-out bullet, named as forbidden


def test_mvp_gate_fails_without_trace_or_leaves_out(tmp_path):
    ws = _init(tmp_path)
    (ws / "02-mvp" / "scope.md").write_text(
        "## Does\n- Dark mode because it looks nice\n## Deliberately leaves out\n- Accounts\n"
    )
    result = gate_scope(ws)
    assert not result.passed
    assert "problem" in result.message
    (ws / "02-mvp" / "scope.md").write_text("## Does\n- Draft file (problem: slow integrations)\n")
    assert not gate_scope(ws).passed


def test_mvp_scope_blocked_without_problem(tmp_path):
    ws = _init(tmp_path)
    answers = _write_answers(tmp_path, "answers.yaml", ANSWERS)
    res = runner.invoke(app, ["mvp", "scope", "--workspace", str(ws), "--answers-file", str(answers)])
    assert res.exit_code == 1
    assert "problem.md" in res.output


def test_launch_ops_writes_four_docs_and_passes_gate(tmp_path):
    ws = _init(tmp_path)
    _run_idea_stage(tmp_path, ws)
    _run_mvp_stage(tmp_path, ws)
    answers = _write_answers(tmp_path, "answers.yaml", ANSWERS)
    res = runner.invoke(app, ["launch", "ops", "--workspace", str(ws), "--answers-file", str(answers)])
    assert res.exit_code == 0, res.output
    for name in ("shipping-cadence.md", "spec-template.md", "bug-triage.md", "weekly-metrics.md"):
        assert (ws / "03-launch" / name).exists(), name
    assert gate_ops(ws).passed


def test_launch_gate_fails_on_short_or_bad_docs(tmp_path):
    ws = _init(tmp_path)
    (ws / "03-launch" / "shipping-cadence.md").write_text("ship sometimes\n")
    (ws / "03-launch" / "spec-template.md").write_text("# t\n" + "- [ ] a: x\n" * 4)
    (ws / "03-launch" / "bug-triage.md").write_text("fix bugs" * 30)
    (ws / "03-launch" / "weekly-metrics.md").write_text("track stuff" * 20)
    result = gate_ops(ws)
    assert not result.passed
    assert "shipping-cadence" in result.message
    (ws / "03-launch" / "shipping-cadence.md").write_text("ship every tuesday and thursday\n" * 15)
    # spec-template is now the short one
    result = gate_ops(ws)
    assert not result.passed
    assert "spec-template" in result.message
    (ws / "03-launch" / "spec-template.md").write_text(
        "# t\n" + "long enough padding line\n" * 15 + "- [ ] a: x\n- [ ] b: y\n- [ ] c: z\n"
    )
    # bug-triage lacks severity levels
    result = gate_ops(ws)
    assert not result.passed
    assert "bug-triage" in result.message


def test_launch_ops_blocked_without_mvp_scope(tmp_path):
    ws = _init(tmp_path)
    answers = _write_answers(tmp_path, "answers.yaml", ANSWERS)
    res = runner.invoke(app, ["launch", "ops", "--workspace", str(ws), "--answers-file", str(answers)])
    assert res.exit_code == 1
    assert "scope.md" in res.output


def test_spec_and_check_spec(tmp_path):
    ws = _init(tmp_path)
    _run_idea_stage(tmp_path, ws)
    _run_mvp_stage(tmp_path, ws)
    answers = _write_answers(tmp_path, "answers.yaml", ANSWERS)
    runner.invoke(app, ["launch", "ops", "--workspace", str(ws), "--answers-file", str(answers)])

    spec_path = ws / "03-launch" / "specs" / "dark-mode.md"
    res = runner.invoke(app, ["launch", "spec", "Dark Mode", "--workspace", str(ws)])
    assert res.exit_code == 0, res.output
    text = spec_path.read_text()
    assert "# Spec: Dark Mode" in text
    assert text.count("- [ ]") >= 3

    # unfilled spec must fail and list the items
    res = runner.invoke(app, ["launch", "check-spec", str(spec_path)])
    assert res.exit_code == 1
    assert "Not filled" in res.output

    # fill every item (checked, with text after a colon)
    filled = "\n".join(
        line.replace("- [ ]", "- [x]") + (" filled because it matters" if ":" not in line else "")
        for line in text.splitlines()
    )
    spec_path.write_text(filled)
    res = runner.invoke(app, ["launch", "check-spec", str(spec_path)])
    assert res.exit_code == 0, res.output

    # checked without text after a colon still fails
    spec_path.write_text("# Spec: Dark Mode\n\n- [x] done\n")
    res = runner.invoke(app, ["launch", "check-spec", str(spec_path)])
    assert res.exit_code == 1

    # checked with an unfilled <placeholder> after the colon still fails
    spec_path.write_text("# Spec: Dark Mode\n\n- [x] Problem: <fill in>\n")
    res = runner.invoke(app, ["launch", "check-spec", str(spec_path)])
    assert res.exit_code == 1
    assert "Not filled" in res.output


def test_full_flow_mvp_to_launch_to_scale(tmp_path):
    ws = _init(tmp_path)
    _run_idea_stage(tmp_path, ws)
    _run_mvp_stage(tmp_path, ws)
    answers = _write_answers(tmp_path, "answers.yaml", ANSWERS)
    res = runner.invoke(app, ["launch", "ops", "--workspace", str(ws), "--answers-file", str(answers)])
    assert res.exit_code == 0, res.output
    challenge = _write_answers(tmp_path, "challenge.yaml", CHALLENGE_ANSWERS)
    res = runner.invoke(app, ["challenge", "--workspace", str(ws), "--answers-file", str(challenge)])
    assert res.exit_code == 0, res.output

    # advance is blocked while a launch gate fails
    (ws / "03-launch" / "bug-triage.md").write_text("no severities here, just vibes " * 10)
    res = runner.invoke(app, ["advance", "--workspace", str(ws)])
    assert res.exit_code == 1
    assert "severity" in res.output

    runner.invoke(app, ["launch", "ops", "--workspace", str(ws), "--answers-file", str(answers)])
    res = runner.invoke(app, ["advance", "--workspace", str(ws)])
    assert res.exit_code == 0, res.output
    state = json.loads((ws / "state.json").read_text())
    assert state["current_stage"] == "scale"
    assert state["completed"] == ["idea", "mvp", "launch"]
