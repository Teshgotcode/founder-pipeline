import json

from typer.testing import CliRunner

from founder_pipeline.cli import app

runner = CliRunner()


def _init(tmp_path):
    ws = tmp_path / "ws"
    res = runner.invoke(app, ["init", str(ws), "--name", "Test Startup"])
    assert res.exit_code == 0, res.output
    return ws


def test_advance_blocked_without_challenge(tmp_path):
    ws = _init(tmp_path)
    res = runner.invoke(app, ["advance", "--workspace", str(ws)])
    assert res.exit_code == 1
    assert "challenge" in res.output.lower()


def test_gate_reports_missing_challenge(tmp_path):
    ws = _init(tmp_path)
    res = runner.invoke(app, ["gate", "--workspace", str(ws)])
    assert res.exit_code == 1
    assert "missing" in res.output


def test_idea_stage_challenge_then_advance(tmp_path):
    ws = _init(tmp_path)
    answers = tmp_path / "answers.yaml"
    answers.write_text("- I build integrations by hand.\n")
    for cmd in (["run", "idea.interview"], ["run", "idea.discovery"],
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

    challenge_answers = tmp_path / "challenge.yaml"
    challenge_answers.write_text("- They will not pay.\n- Existing tools already solve it.\n")
    res = runner.invoke(
        app, ["challenge", "--workspace", str(ws), "--answers-file", str(challenge_answers)]
    )
    assert res.exit_code == 0, res.output

    text = (ws / "01-idea" / "challenge.md").read_text()
    assert "### Counterargument 1" in text
    assert "**Response:** They will not pay." in text
    assert "**Response:** Existing tools already solve it." in text

    res = runner.invoke(app, ["advance", "--workspace", str(ws)])
    assert res.exit_code == 0, res.output
    state = json.loads((ws / "state.json").read_text())
    assert state["current_stage"] == "mvp"
    assert state["completed"] == ["idea"]


def test_challenge_pre_idea(tmp_path):
    ws = _init(tmp_path)
    answers = tmp_path / "answers.yaml"
    answers.write_text("- No evidence yet.\n- Too crowded.\n")
    res = runner.invoke(
        app,
        [
            "challenge", "pre-idea",
            "--idea", "An app that reminds dog owners to walk their dogs",
            "--answers-file", str(answers),
            "--workspace", str(ws),
        ],
    )
    assert res.exit_code == 0, res.output
    assert (ws / "00-challenge.md").exists()


def test_challenge_fails_when_responses_missing(tmp_path):
    ws = _init(tmp_path)
    answers = tmp_path / "answers.yaml"
    answers.write_text("- Only one response.\n")
    res = runner.invoke(
        app, ["challenge", "--workspace", str(ws), "--answers-file", str(answers)]
    )
    assert res.exit_code == 1
    # the partially written file must not pass the gate
    res = runner.invoke(app, ["advance", "--workspace", str(ws)])
    assert res.exit_code == 1
