import json

from typer.testing import CliRunner

from founder_pipeline import engine
from founder_pipeline.cli import app
from founder_pipeline.mock_fixtures import FIXTURES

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
    for cmd in (["mvp", "scope"], ["run", "mvp.architecture"],
                ["run", "mvp.security"], ["run", "mvp.metrics"]):
        res = runner.invoke(app, [*cmd, "--workspace", str(ws), "--answers-file", str(answers)])
        assert res.exit_code == 0, res.output
    res = runner.invoke(app, ["mvp", "build-brief", "--workspace", str(ws)])
    assert res.exit_code == 0, res.output
    res = runner.invoke(
        app, ["mvp", "session-log", "--built", "the doc-to-draft screen",
              "--decisions", "stateless requests", "--assumptions", "docs are plain text",
              "--workspace", str(ws)]
    )
    assert res.exit_code == 0, res.output
    for step in ("mvp.feedback", "mvp.pivot"):
        res = runner.invoke(app, ["skip", step, "--reason", "not now", "--workspace", str(ws)])
        assert res.exit_code == 0, res.output
    res = runner.invoke(app, ["mvp", "survey", "--who", "user 1", "--active", "y",
                              "--answer", "very", "--workspace", str(ws)])
    assert res.exit_code == 0, res.output
    res = runner.invoke(app, ["mvp", "signal", "--type", "retention",
                              "--evidence", "users came back unprompted", "--workspace", str(ws)])
    assert res.exit_code == 0, res.output
    challenge = _write_answers(tmp_path, "challenge.yaml", CHALLENGE_ANSWERS)
    res = runner.invoke(app, ["challenge", "--workspace", str(ws), "--answers-file", str(challenge)])
    assert res.exit_code == 0, res.output
    res = runner.invoke(app, ["advance", "--workspace", str(ws)])
    assert res.exit_code == 0, res.output


def test_full_mvp_stage_via_cli_with_mock(tmp_path):
    ws = _init(tmp_path)
    _run_idea_stage(tmp_path, ws)
    _run_mvp_stage(tmp_path, ws)
    state = json.loads((ws / "state.json").read_text())
    assert state["completed"] == ["idea", "mvp"]
    assert state["current_stage"] == "launch"
    for name in ("scope.md", "CLAUDE.md", "BUILD_TASK.md", "SESSION_TEMPLATE.md",
                 "security-review.md", "measurement.md", "pmf-survey.md", "session-log.md"):
        assert (ws / "02-mvp" / name).exists(), name
    assert "## Session:" in (ws / "02-mvp" / "session-log.md").read_text()


def test_mvp_scope_gate_requires_amendment_criteria(tmp_path):
    ws = _init(tmp_path)
    (ws / "02-mvp" / "scope.md").write_text(
        "## Does\n- Draft file (problem: slow integrations)\n## Deliberately leaves out\n- Accounts\n"
    )
    r = engine.step_gate(ws, "mvp.scope")
    assert not r.passed
    assert "Feature amendment criteria" in r.message


def test_mvp_architecture_gate(tmp_path):
    ws = _init(tmp_path)
    (ws / "02-mvp" / "CLAUDE.md").write_text(FIXTURES["mvp.architecture"])
    assert engine.step_gate(ws, "mvp.architecture").passed
    (ws / "02-mvp" / "CLAUDE.md").write_text(
        FIXTURES["mvp.architecture"].replace(
            "- No accounts: drafts are not stored server-side; persistence is the user's job.\n", ""
        )
    )
    r = engine.step_gate(ws, "mvp.architecture")
    assert not r.passed
    assert "Accepted tradeoffs" in r.message


def test_open_security_finding_blocks_advance(tmp_path):
    ws = _init(tmp_path)
    _run_idea_stage(tmp_path, ws)
    answers = _write_answers(tmp_path, "answers.yaml", ANSWERS)
    for cmd in (["mvp", "scope"], ["run", "mvp.architecture"], ["run", "mvp.metrics"]):
        res = runner.invoke(app, [*cmd, "--workspace", str(ws), "--answers-file", str(answers)])
        assert res.exit_code == 0, res.output
    runner.invoke(app, ["mvp", "build-brief", "--workspace", str(ws)])
    for step in ("mvp.feedback", "mvp.pivot"):
        runner.invoke(app, ["skip", step, "--reason", "not now", "--workspace", str(ws)])
    runner.invoke(app, ["mvp", "survey", "--who", "u", "--active", "y", "--answer", "very", "--workspace", str(ws)])
    runner.invoke(app, ["mvp", "signal", "--type", "retention", "--evidence", "users return", "--workspace", str(ws)])
    challenge = _write_answers(tmp_path, "challenge.yaml", CHALLENGE_ANSWERS)
    runner.invoke(app, ["challenge", "--workspace", str(ws), "--answers-file", str(challenge)])

    review = ws / "02-mvp" / "security-review.md"
    runner.invoke(app, ["submit", "mvp.security", "-", "--workspace", str(ws)], input=FIXTURES["mvp.security"])
    assert engine.step_gate(ws, "mvp.security").passed
    review.write_text(FIXTURES["mvp.security"].replace("| fixed |", "| open |"))
    r = engine.step_gate(ws, "mvp.security")
    assert not r.passed
    assert "open" in r.message
    res = runner.invoke(app, ["advance", "--workspace", str(ws)])
    assert res.exit_code == 1
    assert "open" in res.output
    review.write_text(FIXTURES["mvp.security"])
    res = runner.invoke(app, ["advance", "--workspace", str(ws)])
    assert res.exit_code == 0, res.output


def test_mvp_metrics_gate_requires_day_targets(tmp_path):
    ws = _init(tmp_path)
    bad = FIXTURES["mvp.metrics"].replace(
        "30% of activated users return by day 7.",
        "most users come back within the first week and stay.",
    )
    (ws / "02-mvp" / "measurement.md").write_text(bad)
    r = engine.step_gate(ws, "mvp.metrics")
    assert not r.passed
    assert "Day 7" in r.message


def test_pmf_gate_requires_a_signal(tmp_path):
    ws = _init(tmp_path)
    (ws / "02-mvp" / "pmf-survey.md").write_text("- Who: u\n- Active: y\n- Answer: very\n\n")
    r = engine.step_gate(ws, "mvp.pmf")
    assert not r.passed
    assert "signal" in r.message
    (ws / "02-mvp" / "pmf-survey.md").write_text(
        "- Signal: revenue - two users paid\n\n- Who: u\n- Active: y\n- Answer: very\n\n"
    )
    assert engine.step_gate(ws, "mvp.pmf").passed


def test_pmf_gate_40pct_boundary(tmp_path):
    ws = _init(tmp_path)
    path = ws / "02-mvp" / "pmf-survey.md"

    def survey_text(very):
        return "- Signal: retention - users came back\n\n" + "".join(
            f"- Who: u{i}\n- Active: y\n- Answer: {'very' if i < very else 'somewhat'}\n\n"
            for i in range(100)
        )

    path.write_text(survey_text(39))
    r = engine.step_gate(ws, "mvp.pmf")
    assert not r.passed
    assert "39%" in r.message
    assert "mvp pivot" in r.message
    path.write_text(survey_text(40))
    assert engine.step_gate(ws, "mvp.pmf").passed


def test_back_to_idea_resets_stage_and_keeps_history(tmp_path):
    ws = _init(tmp_path)
    _run_idea_stage(tmp_path, ws)
    res = runner.invoke(app, ["mvp", "pivot", "--decision", "back-to-idea", "--workspace", str(ws)])
    assert res.exit_code == 0, res.output
    state = json.loads((ws / "state.json").read_text())
    assert state["current_stage"] == "idea"
    assert state["history"][0]["decision"] == "back-to-idea"
    assert state["history"][0]["from_stage"] == "mvp"


def test_mvp_challenge_prompt_names_mvp_pitfalls(tmp_path):
    ws = _init(tmp_path)
    state = json.loads((ws / "state.json").read_text())
    state["current_stage"] = "mvp"
    (ws / "state.json").write_text(json.dumps(state))
    res = runner.invoke(app, ["prompt", "challenge", "--workspace", str(ws)])
    assert res.exit_code == 0, res.output
    assert "False PMF" in res.output
    assert "Insecure by inexperience" in res.output
    assert "12 months later" in res.output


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
