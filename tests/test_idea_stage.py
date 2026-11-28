"""Idea stage round 2: all 10 steps, gates pass and fail, synthesis cadence,
optional steps skippable, and the full stage through CLI with mock and agent mode."""

import json

from typer.testing import CliRunner

from founder_pipeline import engine
from founder_pipeline.cli import app
from founder_pipeline.mock_fixtures import FIXTURES

runner = CliRunner()

CHAT_STEPS = [
    "idea.interview",
    "idea.competitors",
    "idea.market",
    "idea.discovery",
    "idea.synthesis",
    "idea.assumptions",
    "idea.prototype",
]


def _init(tmp_path):
    ws = tmp_path / "ws"
    res = runner.invoke(app, ["init", str(ws), "--name", "Test Startup"])
    assert res.exit_code == 0, res.output
    return ws


def _answers_file(tmp_path, text="I am the founder and I have this problem."):
    p = tmp_path / "answers.yaml"
    p.write_text(f"- {text}\n")
    return p


def _submit(ws, step, text):
    return runner.invoke(app, ["submit", step, "-", "--workspace", str(ws)], input=text)


def _log_interview(ws, i=0, has_problem="y"):
    res = runner.invoke(
        app, ["idea", "log", "--who", f"interview {i}", "--persona", "solo founder",
              "--has-problem", has_problem, "--last-time", "last Tuesday",
              "--workaround", "spreadsheet", "--pain", "4", "--workspace", str(ws)]
    )
    assert res.exit_code == 0, res.output


def _log_tester(ws, i=0, in_profile="y"):
    res = runner.invoke(
        app, ["idea", "test", "--who", f"tester {i}", "--in-target-profile", in_profile,
              "--completed-core-task", "y", "--would-use", "y",
              "--quote", "when can I use this?", "--workspace", str(ws)]
    )
    assert res.exit_code == 0, res.output


def _verdict(ws, problem="yes", solution="yes", signal="yes"):
    return runner.invoke(
        app, ["idea", "verdict", "--problem-real", problem, "--solution-fits", solution,
              "--enough-signal", signal, "--evidence", "5 of 5 confirmed", "--workspace", str(ws)]
    )


def _next(ws):
    res = runner.invoke(app, ["next", "--json", "--workspace", str(ws)])
    assert res.exit_code == 0, res.output
    return json.loads(res.output)


def test_every_chat_fixture_passes_its_gate(tmp_path):
    ws = _init(tmp_path)
    for i in range(5):
        _log_interview(ws, i)  # synthesis needs interviews first
    for step in CHAT_STEPS:
        res = _submit(ws, step, FIXTURES[step])
        assert res.exit_code == 0, f"{step}: {res.output}"
        assert "PASS" in res.output


def test_hypothesis_without_a_number_fails(tmp_path):
    ws = _init(tmp_path)
    bad = FIXTURES["idea.interview"].replace(
        "lose 8+ unpaid hours", "lose too many unpaid hours"
    )
    res = _submit(ws, "idea.interview", bad)
    assert res.exit_code == 1
    assert "no number" in res.output


def test_discovery_draft_may_quote_banned_questions(tmp_path):
    """The founder's draft keeps future-facing questions verbatim; only the
    final '## Interview questions' list is gated."""
    ws = _init(tmp_path)
    assert "Would you use" in FIXTURES["idea.discovery"]  # the draft quotes it verbatim
    res = _submit(ws, "idea.discovery", FIXTURES["idea.discovery"])
    assert res.exit_code == 0, res.output


def test_discovery_final_questions_must_be_past_behaviour(tmp_path):
    ws = _init(tmp_path)
    bad = FIXTURES["idea.discovery"].replace(
        "- Tell me about the last time a client handed you a new API doc; what did you do next?",
        "- would you use a tool that drafts integrations?",
    )
    res = _submit(ws, "idea.discovery", bad)
    assert res.exit_code == 1
    assert "would you use" in res.output


def test_four_target_profile_testers_fail(tmp_path):
    ws = _init(tmp_path)
    for i in range(4):
        _log_tester(ws, i)
    result = engine.step_gate(ws, "idea.test")
    assert not result.passed
    assert "4 of 5" in result.message
    assert "target profile" in result.message
    _log_tester(ws, 4)
    assert engine.step_gate(ws, "idea.test").passed


def test_a_tester_outside_the_profile_does_not_count(tmp_path):
    ws = _init(tmp_path)
    for i in range(5):
        _log_tester(ws, i)
    (ws / "01-idea" / "prototype-tests.md").write_text(
        (ws / "01-idea" / "prototype-tests.md").read_text().replace(
            "### Tester: tester 1\n- In target profile: y", "### Tester: tester 1\n- In target profile: n"
        )
    )
    result = engine.step_gate(ws, "idea.test")
    assert not result.passed
    assert "4 of 5" in result.message


def test_verdict_fails_when_any_exit_criterion_is_no(tmp_path):
    for flag, kwargs in [
        ("problem", {"problem": "no"}),
        ("solution", {"solution": "no"}),
        ("signal", {"signal": "no"}),
    ]:
        ws = _init(tmp_path / flag)
        for i in range(5):
            _log_interview(ws, i)
            _log_tester(ws, i)
        res = _verdict(ws, **kwargs)
        assert res.exit_code == 0, res.output
        result = engine.step_gate(ws, "idea.verdict")
        assert not result.passed
        assert flag.replace("problem", "problem real") in result.message


def test_synthesis_surfaced_at_five_and_ten(tmp_path):
    ws = _init(tmp_path)
    _submit(ws, "pre-idea", "### Counterargument 1\nbody\n\n**Response:** no.")
    _submit(ws, "idea.interview", FIXTURES["idea.interview"])
    for step in ("idea.competitors", "idea.market"):
        res = runner.invoke(app, ["skip", step, "--reason", "not now", "--workspace", str(ws)])
        assert res.exit_code == 0, res.output
    _submit(ws, "idea.discovery", FIXTURES["idea.discovery"])
    for i in range(4):
        _log_interview(ws, i)
    info = _next(ws)
    assert info["step"] == "idea.log"
    _log_interview(ws, 4)
    info = _next(ws)
    assert info["step"] == "idea.synthesis"
    assert info["gate_status"] == "fail"
    res = _submit(ws, "idea.synthesis", FIXTURES["idea.synthesis"])
    assert res.exit_code == 0, res.output
    assert (ws / "01-idea" / "synthesis-1.md").exists()
    info = _next(ws)
    assert info["step"] != "idea.synthesis"
    # log five more: the next action is synthesis again
    for i in range(5, 10):
        _log_interview(ws, i)
    info = _next(ws)
    assert info["step"] == "idea.synthesis"
    res = _submit(ws, "idea.synthesis", FIXTURES["idea.synthesis"])
    assert res.exit_code == 0, res.output
    assert (ws / "01-idea" / "synthesis-2.md").exists()


def test_optional_idea_steps_skippable(tmp_path):
    ws = _init(tmp_path)
    _submit(ws, "pre-idea", "### Counterargument 1\nbody\n\n**Response:** no.")
    res = runner.invoke(app, ["run", "idea.interview", "--workspace", str(ws),
                              "--answers-file", str(_answers_file(tmp_path))])
    assert res.exit_code == 0, res.output
    res = runner.invoke(app, ["skip", "idea.competitors", "--reason", "not now", "--workspace", str(ws)])
    assert res.exit_code == 0, res.output
    res = runner.invoke(app, ["skip", "idea.market", "--reason", "later", "--workspace", str(ws)])
    assert res.exit_code == 0, res.output
    info = _next(ws)
    assert info["step"] == "idea.discovery"
    status = runner.invoke(app, ["status", "--workspace", str(ws)])
    assert "skipped" in status.output


def test_full_idea_stage_via_cli_with_mock(tmp_path):
    ws = _init(tmp_path)
    answers = _answers_file(tmp_path)
    runner.invoke(app, ["skip", "idea.market", "--reason", "later", "--workspace", str(ws)])
    steps = [
        ["run", "idea.interview"], ["run", "idea.competitors"], ["run", "idea.discovery"],
        ["run", "idea.assumptions"], ["idea", "prototype"],
    ]
    for cmd in steps:
        res = runner.invoke(app, [*cmd, "--workspace", str(ws), "--answers-file", str(answers)])
        assert res.exit_code == 0, f"{cmd}: {res.output}"
    for i in range(5):
        _log_interview(ws, i)
    res = runner.invoke(app, ["run", "idea.synthesis", "--workspace", str(ws), "--answers-file", str(answers)])
    assert res.exit_code == 0, res.output
    for i in range(5):
        _log_tester(ws, i)
    res = _verdict(ws)
    assert res.exit_code == 0, res.output
    challenge = tmp_path / "challenge.yaml"
    challenge.write_text("- They will not pay.\n- Existing tools already solve it.\n")
    res = runner.invoke(app, ["challenge", "--workspace", str(ws), "--answers-file", str(challenge)])
    assert res.exit_code == 0, res.output
    res = runner.invoke(app, ["advance", "--workspace", str(ws)])
    assert res.exit_code == 0, res.output
    state = json.loads((ws / "state.json").read_text())
    assert state["completed"] == ["idea"]
    assert state["current_stage"] == "mvp"
