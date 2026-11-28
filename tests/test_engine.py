"""Generic engine: gate check types (pass + fail each), skip/optional
semantics, `playbook --markdown`, and the generic `run` command."""

import json

from typer.testing import CliRunner

from founder_pipeline import engine
from founder_pipeline.engine import evaluate_check
from founder_pipeline.cli import app

runner = CliRunner()

STEP = {"id": "t", "kind": "chat", "stage": "idea", "required": True}


def _check(tmp_path, artifact, text, check):
    (tmp_path / artifact).parent.mkdir(parents=True, exist_ok=True)
    (tmp_path / artifact).write_text(text)
    return evaluate_check(tmp_path, check, STEP)


def test_sections_present(tmp_path):
    good = "## A\n" + "x" * 20 + "\n## B\n" + "y" * 20 + "\n"
    assert _check(tmp_path, "f.md", good, {"check": "sections_present", "artifact": "f.md", "sections": ["A", "B"], "min_chars": 20}).passed
    assert not _check(tmp_path, "f.md", "## A\nshort\n", {"check": "sections_present", "artifact": "f.md", "sections": ["A", "B"], "min_chars": 20}).passed
    r = _check(tmp_path, "f.md", good, {"check": "sections_present", "artifact": "f.md", "sections": ["A", "C"], "min_chars": 1})
    assert not r.passed
    assert "missing section" in r.message


def test_bullets_min_and_exact(tmp_path):
    lo = {"check": "bullets_min", "artifact": "f.md", "section": "S", "n": 2}
    ex = {"check": "bullets_exact", "artifact": "f.md", "section": "S", "n": 1}
    assert _check(tmp_path, "f.md", "## S\n- a\n- b\n", lo).passed
    assert not _check(tmp_path, "f.md", "## S\n- a\n", lo).passed
    assert _check(tmp_path, "f.md", "## S\n- a\n", ex).passed
    r = _check(tmp_path, "f.md", "## S\n- a\n- b\n", ex)
    assert not r.passed
    assert "exactly 1" in r.message


def test_bullet_pattern(tmp_path):
    c = {"check": "bullet_pattern", "artifact": "f.md", "section": "S", "pattern": r"\(problem:"}
    assert _check(tmp_path, "f.md", "## S\n- does x (problem: pain)\n", c).passed
    assert not _check(tmp_path, "f.md", "## S\n- does x\n", c).passed


def test_table_checks(tmp_path):
    table = (
        "| H1 | H2 | H3 |\n| --- | --- | --- |\n"
        "| a | b | yes |\n| c | d | no |\n"
    )
    assert _check(tmp_path, "f.md", table, {"check": "table_rows_min", "artifact": "f.md", "n": 2}).passed
    assert not _check(tmp_path, "f.md", table, {"check": "table_rows_min", "artifact": "f.md", "n": 3}).passed
    assert _check(tmp_path, "f.md", table, {"check": "table_columns", "artifact": "f.md", "n": 3}).passed
    r = _check(tmp_path, "f.md", "| H |\n| --- |\n| a |\n", {"check": "table_columns", "artifact": "f.md", "n": 3})
    assert not r.passed
    cv = {"check": "column_values", "artifact": "f.md", "column": -1, "values": ["yes", "no"]}
    assert _check(tmp_path, "f.md", table, cv).passed
    bad = table.replace("| no |", "| maybe |")
    r = _check(tmp_path, "f.md", bad, cv)
    assert not r.passed
    assert "yes or no" in r.message  # from the playbook's fail_msg shape


def test_checklist_min(tmp_path):
    c = {"check": "checklist_min", "artifact": "f.md", "n": 3}
    assert _check(tmp_path, "f.md", "- [ ] a: x\n- [ ] b: y\n- [x] c: z\n", c).passed
    assert not _check(tmp_path, "f.md", "- [ ] a: x\n- [ ] b: y\n", c).passed


def test_log_count(tmp_path):
    c = {"check": "log_count", "artifact": "f.md", "line": "- Has the problem: y", "n": 2}
    assert _check(tmp_path, "f.md", "- Has the problem: y\n- Has the problem: y\n", c).passed
    r = _check(tmp_path, "f.md", "- Has the problem: y\n", c)
    assert not r.passed
    assert "only 1 of 2" in r.message


def test_log_count_config_floor(tmp_path):
    (tmp_path / "founder.yaml").write_text("min_testers: 3\n")
    c = {"check": "log_count", "artifact": "f.md", "line": "- Has the problem: y", "n": 2, "config": "min_testers"}
    text = "- Has the problem: y\n- Has the problem: y\n"
    (tmp_path / "f.md").write_text(text)
    assert not evaluate_check(tmp_path, c, STEP).passed
    (tmp_path / "f.md").write_text(text + "- Has the problem: y\n")
    assert evaluate_check(tmp_path, c, STEP).passed


def test_ratio_min(tmp_path):
    c = {"check": "ratio_min", "artifact": "f.md", "field": "Disappointed", "value": "very", "min": 0.4}
    assert _check(tmp_path, "f.md", "- Disappointed: very\n- Disappointed: somewhat\n- Disappointed: very\n", c).passed
    assert not _check(tmp_path, "f.md", "- Disappointed: very\n- Disappointed: not\n- Disappointed: not\n", c).passed


def test_verdict_is(tmp_path):
    c = {"check": "verdict_is", "artifact": "f.md", "value": "yes"}
    assert _check(tmp_path, "f.md", "**Verdict:** yes\n", c).passed
    r = _check(tmp_path, "f.md", "**Verdict:** no\n", c)
    assert not r.passed
    assert "verdict is no" in r.message
    r = _check(tmp_path, "f.md", "nothing here\n", c)
    assert not r.passed
    assert "Verdict" in r.message


def test_file_exists_and_min_chars(tmp_path):
    assert not _check(tmp_path, "f.md", "", {"check": "file_exists", "artifact": "g.md"}).passed
    assert _check(tmp_path, "f.md", "x", {"check": "file_exists", "artifact": "f.md"}).passed
    c = {"check": "min_chars", "artifact": "f.md", "n": 10}
    assert _check(tmp_path, "f.md", "x" * 10, c).passed
    assert not _check(tmp_path, "f.md", "x", c).passed


def test_text_matches(tmp_path):
    c = {"check": "text_matches", "artifact": "f.md", "pattern": "severity"}
    assert _check(tmp_path, "f.md", "we define Severity levels\n", c).passed
    assert not _check(tmp_path, "f.md", "no levels here\n", c).passed


def test_rows_covered(tmp_path):
    src = (
        "| Decision | F | A | Stalls |\n| --- | --- | --- | --- |\n"
        "| Ship releases | Weekly | Founder | yes |\n"
        "| Refunds | Weekly | Founder | yes |\n"
        "| Copy edits | Daily | Anyone | no |\n"
    )
    (tmp_path / "decisions.md").write_text(src)
    good = (
        "| Decision | New owner or rule |\n| --- | --- |\n"
        "| Ship releases | On-call engineer |\n"
        "| Refunds | Support lead, up to 200 |\n"
    )
    c = {
        "check": "rows_covered", "artifact": "plan.md", "from": "decisions.md",
        "where": {"column": -1, "equals": "yes"}, "match_column": 0, "filled_column": 1,
    }
    assert _check(tmp_path, "plan.md", good, c).passed
    partial = "| Decision | New owner or rule |\n| --- | --- |\n| Ship releases | On-call engineer |\n"
    r = _check(tmp_path, "plan.md", partial, c)
    assert not r.passed
    assert "Refunds" in r.message
    empty = good.replace("Support lead, up to 200", "<owner>")
    r = _check(tmp_path, "plan.md", empty, c)
    assert not r.passed
    assert "no owner or rule" in r.message


# ---------------------------------------------------------------- CLI


def _init(tmp_path):
    ws = tmp_path / "ws"
    res = runner.invoke(app, ["init", str(ws), "--name", "Test Startup"])
    assert res.exit_code == 0, res.output
    return ws


def test_run_command_is_the_generic_llm_path(tmp_path):
    ws = _init(tmp_path)
    answers = tmp_path / "a.yaml"
    answers.write_text("- I am the founder and I have this problem.\n")
    res = runner.invoke(app, ["run", "idea.interview", "--workspace", str(ws), "--answers-file", str(answers)])
    assert res.exit_code == 0, res.output
    assert (ws / "01-idea" / "problem.md").exists()
    # run also accepts the challenge steps
    res = runner.invoke(
        app, ["run", "pre-idea", "--idea", "A doc-to-integration tool", "--workspace", str(ws)]
    )
    assert res.exit_code != 0  # no answers and not a tty: needs --answers-file


def test_run_rejects_log_and_verdict_steps(tmp_path):
    ws = _init(tmp_path)
    answers = tmp_path / "a.yaml"
    answers.write_text("- answer\n")
    res = runner.invoke(app, ["run", "idea.log", "--workspace", str(ws), "--answers-file", str(answers)])
    assert res.exit_code == 1
    assert "founder idea log" in res.output


def test_skip_hides_step_from_next_but_gates_still_hold(tmp_path):
    ws = _init(tmp_path)
    res = runner.invoke(app, ["next", "--json", "--workspace", str(ws)])
    info = json.loads(res.output)
    assert info["step"] == "pre-idea"

    res = runner.invoke(app, ["skip", "idea.interview", "--reason", "already validated by hand", "--workspace", str(ws)])
    assert res.exit_code == 0, res.output

    res = runner.invoke(app, ["next", "--json", "--workspace", str(ws)])
    info = json.loads(res.output)
    assert info["step"] != "idea.interview"

    # the skip is visible in status, and advance still fails on required gates
    res = runner.invoke(app, ["status", "--workspace", str(ws)])
    assert res.exit_code == 0
    assert "skipped" in res.output
    res = runner.invoke(app, ["advance", "--workspace", str(ws)])
    assert res.exit_code == 1


def test_next_marks_optional_steps_and_advance_ignores_them(tmp_path):
    ws = _init(tmp_path)
    # a fake optional step, as the v2 rounds will add (e.g. idea.competitors)
    fake = {
        "id": "idea.competitors", "stage": "idea", "kind": "chat", "required": False,
        "source": "playbook", "prompt": "idea_interview.md", "artifacts": ["01-idea/competitors.md"],
        "writer": "plain", "why": "map the competitors", "command": "founder prompt idea.competitors",
    }
    engine.STEPS.insert(2, fake)  # right after idea.interview
    try:
        res = runner.invoke(app, ["skip", "pre-idea", "--reason", "x", "--workspace", str(ws)])
        assert res.exit_code == 0, res.output

        # a required step still comes first when it is pending
        res = runner.invoke(app, ["next", "--json", "--workspace", str(ws)])
        info = json.loads(res.output)
        assert info["step"] == "idea.interview"
        assert info["optional"] is False

        # once the required step is done, next offers the optional one, marked optional
        answers = tmp_path / "a.yaml"
        answers.write_text("- I am the founder and I have this problem.\n")
        res = runner.invoke(app, ["run", "idea.interview", "--workspace", str(ws), "--answers-file", str(answers)])
        assert res.exit_code == 0, res.output
        res = runner.invoke(app, ["next", "--workspace", str(ws)])
        assert res.exit_code == 0, res.output
        assert "idea.competitors" in res.output
        assert "(optional)" in res.output

        # skipping the optional step moves next on to the following required step
        res = runner.invoke(app, ["skip", "idea.competitors", "--reason", "not now", "--workspace", str(ws)])
        assert res.exit_code == 0, res.output
        res = runner.invoke(app, ["next", "--json", "--workspace", str(ws)])
        info = json.loads(res.output)
        assert info["step"] == "idea.prototype"
        state = json.loads((ws / "state.json").read_text())
        assert state["skipped"]["idea.competitors"]["reason"] == "not now"
    finally:
        engine.STEPS.remove(fake)


def test_playbook_markdown_and_stage_filter(tmp_path):
    res = runner.invoke(app, ["playbook", "--markdown"])
    assert res.exit_code == 0, res.output
    assert "## Stage: idea" in res.output
    assert "| idea.interview | required |" in res.output
    res = runner.invoke(app, ["playbook", "mvp", "--markdown"])
    assert "## Stage: mvp" in res.output
    assert "## Stage: idea" not in res.output
    # plain mode shows the same content
    res = runner.invoke(app, ["playbook", "mvp"])
    assert res.exit_code == 0
    assert "mvp.scope" in res.output
    assert "Exit question" in res.output


def test_prompt_list_and_unknown_step(tmp_path):
    ws = _init(tmp_path)
    res = runner.invoke(app, ["prompt", "--list"])
    assert "idea.interview" in res.output
    res = runner.invoke(app, ["prompt", "nope", "--workspace", str(ws)])
    assert res.exit_code == 1
    assert "unknown step" in res.output
