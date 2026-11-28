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


def test_challenge_with_answers_file_then_advance(tmp_path):
    ws = _init(tmp_path)
    answers = tmp_path / "answers.yaml"
    answers.write_text("- They will not pay.\n- Existing tools already solve it.\n")
    res = runner.invoke(
        app, ["challenge", "--workspace", str(ws), "--answers-file", str(answers)]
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
