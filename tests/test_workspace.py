import json

from typer.testing import CliRunner

from founder_pipeline.cli import app

runner = CliRunner()


def _init(tmp_path):
    ws = tmp_path / "ws"
    res = runner.invoke(app, ["init", str(ws), "--name", "Test Startup"])
    assert res.exit_code == 0, res.output
    return ws


def test_init_creates_workspace(tmp_path):
    ws = _init(tmp_path)
    assert (ws / "founder.yaml").exists()
    for d in ["01-idea", "02-mvp", "03-launch", "04-scale"]:
        assert (ws / d).is_dir()
    state = json.loads((ws / "state.json").read_text())
    assert state["current_stage"] == "idea"
    assert state["name"] == "Test Startup"


def test_status_shows_stage_and_gates(tmp_path):
    ws = _init(tmp_path)
    res = runner.invoke(app, ["status", "--workspace", str(ws)])
    assert res.exit_code == 0, res.output
    assert "idea" in res.output
    assert "FAIL" in res.output  # challenge gate not satisfied yet


def test_next_without_workspace_clean_error(tmp_path):
    missing = tmp_path / "nonexistent"
    res = runner.invoke(app, ["next", "--workspace", str(missing)])
    assert res.exit_code == 2
    assert "No founder workspace found" in res.output
    assert str(missing) in res.output
    assert 'founder init <dir> --name "<name>"' in res.output


def test_next_json_without_workspace(tmp_path):
    missing = tmp_path / "nonexistent"
    res = runner.invoke(app, ["next", "--json", "--workspace", str(missing)])
    assert res.exit_code == 2
    payload = json.loads(res.output)
    assert payload["error"].startswith("No founder workspace found")
    assert payload["hint"] == 'founder init <dir> --name "<name>"'


def test_status_without_workspace_clean_error(tmp_path):
    res = runner.invoke(app, ["status", "--workspace", str(tmp_path / "nonexistent")])
    assert res.exit_code == 2
    assert "No founder workspace found" in res.output
