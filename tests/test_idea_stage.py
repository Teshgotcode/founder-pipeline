from typer.testing import CliRunner

from founder_pipeline import engine
from founder_pipeline.cli import app

runner = CliRunner()


def gate_interview(ws):
    return engine.step_gate(ws, "idea.interview")


def gate_prototype(ws):
    return engine.step_gate(ws, "idea.prototype")


def gate_test(ws):
    log = engine.step_gate(ws, "idea.log")
    return log if not log.passed else engine.step_gate(ws, "idea.verdict")


def _init(tmp_path):
    ws = tmp_path / "ws"
    res = runner.invoke(app, ["init", str(ws), "--name", "Test Startup"])
    assert res.exit_code == 0, res.output
    return ws


def _answers_file(tmp_path, text="I am the founder and I have this problem."):
    p = tmp_path / "answers.yaml"
    p.write_text(f"- {text}\n")
    return p


def test_gates_pass_with_mock_fixtures(tmp_path):
    ws = _init(tmp_path)
    answers = _answers_file(tmp_path)
    for cmd in (["interview"], ["prototype"], ["test"]):
        res = runner.invoke(app, ["idea", *cmd, "--workspace", str(ws), "--answers-file", str(answers)])
        assert res.exit_code == 0, res.output
    assert gate_interview(ws).passed
    assert gate_prototype(ws).passed
    # test gate needs testers and a verdict first
    assert not gate_test(ws).passed
    for i in range(5):
        res = runner.invoke(
            app, ["idea", "log", "--who", f"tester {i}", "--has-problem", "y",
                  "--would-use", "y", "--workspace", str(ws)]
        )
        assert res.exit_code == 0, res.output
    assert not gate_test(ws).passed  # no verdict yet
    res = runner.invoke(app, ["idea", "verdict", "yes", "--reason", "people want it", "--workspace", str(ws)])
    assert res.exit_code == 0, res.output
    assert gate_test(ws).passed


def test_bad_artifacts_fail_gates(tmp_path):
    ws = _init(tmp_path)
    (ws / "01-idea" / "problem.md").write_text("## Who has it\neveryone\n")
    assert not gate_interview(ws).passed
    (ws / "01-idea" / "prototype-spec.md").write_text(
        "## Core feature\n- a\n- b\n## Explicitly not included\n- c\n"
    )
    assert not gate_prototype(ws).passed
    # the gate also requires a non-empty acceptance test
    (ws / "01-idea" / "prototype-spec.md").write_text(
        "## Core feature\n- a\n## Explicitly not included\n- c\n## Acceptance test\n"
    )
    result = gate_prototype(ws)
    assert not result.passed
    assert "Acceptance test" in result.message
    (ws / "01-idea" / "prototype-spec.md").write_text(
        "## Core feature\n- a\n## Explicitly not included\n- c\n## Acceptance test\npaste a doc, get a draft\n"
    )
    assert gate_prototype(ws).passed
    (ws / "01-idea" / "feedback-log.md").write_text("### Tester: x\n- Has the problem: n\n")
    assert not gate_test(ws).passed


def test_verdict_no_blocks(tmp_path):
    ws = _init(tmp_path)
    for i in range(5):
        runner.invoke(
            app, ["idea", "log", "--who", f"t{i}", "--has-problem", "y",
                  "--would-use", "y", "--workspace", str(ws)]
        )
    res = runner.invoke(app, ["idea", "verdict", "no", "--reason", "nobody cares", "--workspace", str(ws)])
    assert res.exit_code == 0, res.output
    result = gate_test(ws)
    assert not result.passed
    assert "verdict is no" in result.message


def test_fewer_than_min_testers_blocks(tmp_path):
    ws = _init(tmp_path)
    for i in range(4):  # min_testers is 5
        runner.invoke(
            app, ["idea", "log", "--who", f"t{i}", "--has-problem", "y",
                  "--would-use", "y", "--workspace", str(ws)]
        )
    runner.invoke(app, ["idea", "verdict", "yes", "--reason", "ok", "--workspace", str(ws)])
    result = gate_test(ws)
    assert not result.passed
    assert "4 of 5" in result.message


def test_run_agent_writes_brief(tmp_path):
    ws = _init(tmp_path)
    answers = _answers_file(tmp_path)
    res = runner.invoke(
        app,
        ["idea", "prototype", "--workspace", str(ws), "--answers-file", str(answers),
         "--run-agent", "echo {brief} > ran.txt"],
    )
    assert res.exit_code == 0, res.output
    ran = ws / "01-idea" / "prototype" / "ran.txt"
    assert ran.exists()
    assert "PROTOTYPE_TASK.md" in ran.read_text()
