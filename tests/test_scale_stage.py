import json
from pathlib import Path

from typer.testing import CliRunner

from founder_pipeline import engine
from founder_pipeline.cli import app
from founder_pipeline.mock_fixtures import FIXTURES

runner = CliRunner()

FIXTURE_DIR = Path(__file__).parent / "fixtures"
ANSWERS = FIXTURE_DIR / "answers.yaml"
CHALLENGE = FIXTURE_DIR / "challenge.yaml"


def gate_decisions(ws):
    return engine.step_gate(ws, "scale.map")


def gate_delegation(ws):
    return engine.step_gate(ws, "scale.delegation_plan")


DECISION_HEADER = "| ID | Decision | Type | Frequency | Approver now | Stalls if away a week |"
PLAN_HEADER = "| ID | Decision | New owner or rule | Handoff criteria | Escalation path | Exception handling |"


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
    assert DECISION_HEADER in text
    assert "| D1 |" in text and "| D5 |" in text
    assert gate_decisions(ws).passed


def test_scale_gate_fails_on_missing_rows_bad_id_or_bad_yes_no(tmp_path):
    ws = _init(tmp_path)
    d = ws / "04-scale"
    result = gate_decisions(ws)
    assert not result.passed
    (d / "decisions.md").write_text(
        "# Decisions\n\n" + DECISION_HEADER + "\n| --- | --- | --- | --- | --- | --- |\n"
        "| D1 | Ship releases | decision | Weekly | Founder | yes |\n"
        "| D2 | Refunds | decision | Weekly | Founder | yes |\n"
        "| D3 | Landing copy | workflow | Daily | Anyone | no |\n"
        "| D4 | Offer letters | approval | Quarterly | Founder | yes |\n"
        "| D5 | Metrics report | workflow | Weekly | Founder | maybe |\n"
    )
    result = gate_decisions(ws)
    assert not result.passed
    assert "yes or no" in result.message
    (d / "decisions.md").write_text(
        "# Decisions\n\n" + DECISION_HEADER + "\n| --- | --- | --- | --- | --- | --- |\n"
        "| D1 | Ship releases | decision | Weekly | Founder | yes |\n"
        "| D2 | Refunds | decision | Weekly | Founder | yes |\n"
        "| D3 | Landing copy | workflow | Daily | Anyone | no |\n"
        "| D4 | Offer letters | approval | Quarterly | Founder | yes |\n"
        "|  | Ship releases | decision | Weekly | Founder | yes |\n"
    )
    result = gate_decisions(ws)
    assert not result.passed
    assert "stable ID" in result.message
    (d / "decisions.md").write_text(
        "# Decisions\n\n" + DECISION_HEADER + "\n| --- | --- | --- | --- | --- | --- |\n"
    )
    result = gate_decisions(ws)
    assert not result.passed
    assert "at least 5" in result.message


def test_scale_away_test_writes_plan_and_passes_gate(tmp_path):
    ws = _init(tmp_path)
    _run(["scale", "map", "--workspace", str(ws), "--answers-file", str(ANSWERS)])
    _run(["scale", "away-test", "--workspace", str(ws), "--answers-file", str(ANSWERS)])
    week = (ws / "04-scale" / "away-week.md").read_text()
    assert "## Monday" in week
    plan = (ws / "04-scale" / "delegation-plan.md").read_text()
    assert PLAN_HEADER in plan
    assert gate_delegation(ws).passed


def test_scale_delegation_gate_fails_when_yes_row_missing(tmp_path):
    ws = _init(tmp_path)
    _run(["scale", "map", "--workspace", str(ws), "--answers-file", str(ANSWERS)])
    plan = ws / "04-scale" / "delegation-plan.md"
    good = FIXTURES["scale.delegation_plan"]
    # all yes-rows (D1, D2, D4) covered with all four fields -> pass
    plan.write_text(good)
    assert gate_delegation(ws).passed
    # one yes-row missing -> fail
    plan.write_text(good.replace(
        "| D2 | Refunds above 50 dollars | Support lead may refund up to 200 dollars on their own judgment "
        "| Account older than 30 days and a written request "
        "| Anything above 200 dollars escalates to the founder "
        "| Suspected fraud goes straight to the founder |\n", ""))
    result = gate_delegation(ws)
    assert not result.passed
    assert "D2" in result.message
    # an empty required field -> fail
    plan.write_text(good.replace("CI green plus one reviewer approval", ""))
    result = gate_delegation(ws)
    assert not result.passed
    assert "D1" in result.message
    # a placeholder value -> fail
    plan.write_text(good.replace("CI green plus one reviewer approval", "<criteria>"))
    result = gate_delegation(ws)
    assert not result.passed
    assert "D1" in result.message


def test_away_test_matches_by_id_even_when_text_paraphrased(tmp_path):
    ws = _init(tmp_path)
    _run(["scale", "map", "--workspace", str(ws), "--answers-file", str(ANSWERS)])
    # the founder paraphrases every decision after the fact; the IDs hold
    decisions = ws / "04-scale" / "decisions.md"
    decisions.write_text(
        "# Decisions\n\n" + DECISION_HEADER + "\n| --- | --- | --- | --- | --- | --- |\n"
        "| D1 | Push code live to customers | decision | Weekly | Founder | yes |\n"
        "| D2 | Give customers their money back | decision | Weekly | Founder | yes |\n"
        "| D3 | Words on the home page | workflow | Daily | Whoever noticed it | no |\n"
        "| D4 | Write an offer for a candidate | approval | Quarterly | Founder | yes |\n"
        "| D5 | Send numbers to the team | workflow | Weekly | Founder | no |\n"
    )
    plan = ws / "04-scale" / "delegation-plan.md"
    plan.write_text(FIXTURES["scale.delegation_plan"])
    assert gate_delegation(ws).passed


def test_away_test_blocked_without_decisions(tmp_path):
    ws = _init(tmp_path)
    res = runner.invoke(app, ["scale", "away-test", "--workspace", str(ws), "--answers-file", str(ANSWERS)])
    assert res.exit_code == 1
    assert "decisions.md" in res.output


def test_scale_optional_step_gates(tmp_path):
    ws = _init(tmp_path)
    d = ws / "04-scale"
    d.mkdir(exist_ok=True)
    # enterprise: three prospects required
    (d / "enterprise-readiness.md").write_text(FIXTURES["scale.enterprise"])
    assert engine.step_gate(ws, "scale.enterprise").passed
    (d / "enterprise-readiness.md").write_text(FIXTURES["scale.enterprise"].replace(
        "- A 500-seat agency chain: SSO, an audit log and priority support with a four-hour response.\n", ""))
    r = engine.step_gate(ws, "scale.enterprise")
    assert not r.passed
    assert "Demanding prospects" in r.message

    # moat: exactly three flywheel patterns
    (d / "moat.md").write_text(FIXTURES["scale.moat"])
    assert engine.step_gate(ws, "scale.moat").passed
    (d / "moat.md").write_text(FIXTURES["scale.moat"].replace(
        "- Which error messages trigger retry vs abandonment rewrites the top offenders each release\n", ""))
    r = engine.step_gate(ws, "scale.moat")
    assert not r.passed
    assert "Data flywheel" in r.message

    # lockin: top ten customers
    (d / "lockin-audit.md").write_text(FIXTURES["scale.lockin"])
    assert engine.step_gate(ws, "scale.lockin").passed
    (d / "lockin-audit.md").write_text(FIXTURES["scale.lockin"].replace(
        "| Beacon Studio | 9 nightly jobs | Slack + GitHub | two squads | 3 weeks (estimate) |\n", ""))
    r = engine.step_gate(ws, "scale.lockin")
    assert not r.passed
    assert "top 10" in r.message

    # gtm: three motions with named runners
    (d / "gtm.md").write_text(FIXTURES["scale.gtm"])
    assert engine.step_gate(ws, "scale.gtm").passed
    (d / "gtm.md").write_text(FIXTURES["scale.gtm"].replace(
        "| Technical assets (demos, API docs) | the coding agent, refreshed from the parser repo |\n", ""))
    r = engine.step_gate(ws, "scale.gtm")
    assert not r.passed
    assert "who-runs-what" in r.message


def test_scale_knowledge_gate_requires_three_skills(tmp_path):
    ws = _init(tmp_path)
    d = ws / "04-scale"
    d.mkdir(exist_ok=True)
    (d / "skills.md").write_text(FIXTURES["scale.knowledge"])
    assert engine.step_gate(ws, "scale.knowledge").passed
    (d / "skills.md").write_text(FIXTURES["scale.knowledge"].replace(
        "| How I triage a security report | any report tagged security | reproduce within a day, "
        "assess blast radius, patch or accept with a note | on-call engineer |\n", ""))
    r = engine.step_gate(ws, "scale.knowledge")
    assert not r.passed
    assert "at least 3" in r.message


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
    for step in ("launch.founder_load", "launch.tech_debt", "launch.compliance", "launch.growth"):
        _run(["run", step, "--workspace", str(ws), "--answers-file", str(ANSWERS)])
    _run(["challenge", "--workspace", str(ws), "--answers-file", str(CHALLENGE)])
    _run(["advance", "--workspace", str(ws)])
    _run(["scale", "map", "--workspace", str(ws), "--answers-file", str(ANSWERS)])
    _run(["scale", "away-test", "--workspace", str(ws), "--answers-file", str(ANSWERS)])
    for step in ("scale.enterprise", "scale.moat", "scale.lockin", "scale.gtm"):
        _run(["skip", step, "--reason", "not yet", "--workspace", str(ws)])
    _run(["run", "scale.knowledge", "--workspace", str(ws), "--answers-file", str(ANSWERS)])
    _run(["challenge", "--workspace", str(ws), "--answers-file", str(CHALLENGE)])
    _run(["advance", "--workspace", str(ws)])
    state = json.loads((ws / "state.json").read_text())
    assert state["current_stage"] == "done"
    assert state["completed"] == ["idea", "mvp", "launch", "scale"]
    res = runner.invoke(app, ["status", "--workspace", str(ws)])
    assert res.exit_code == 0, res.output
    assert "complete" in res.output


def _drop_customer_rows(text, keep):
    """Keep only the first `keep` customer rows of the lock-in table."""
    out, seen = [], 0
    for line in text.splitlines():
        if line.startswith("| ") and "---" not in line and not line.startswith("| Customer "):
            seen += 1
            if seen > keep:
                continue
        out.append(line)
    return "\n".join(out) + "\n"


def test_scale_lockin_gate_scales_to_customers_stated(tmp_path):
    ws = _init(tmp_path)
    d = ws / "04-scale"
    d.mkdir(exist_ok=True)
    fix = FIXTURES["scale.lockin"]

    # early company with 4 customers: 4 rows is enough
    (d / "lockin-audit.md").write_text(_drop_customer_rows(fix.replace("Customers today: 10", "Customers today: 4"), 4))
    assert engine.step_gate(ws, "scale.lockin").passed
    (d / "lockin-audit.md").write_text(_drop_customer_rows(fix.replace("Customers today: 10", "Customers today: 4"), 3))
    r = engine.step_gate(ws, "scale.lockin")
    assert not r.passed
    assert "top 4" in r.message

    # ten customers stated: the full ten rows are required
    (d / "lockin-audit.md").write_text(fix)
    assert engine.step_gate(ws, "scale.lockin").passed
    (d / "lockin-audit.md").write_text(_drop_customer_rows(fix, 9))
    r = engine.step_gate(ws, "scale.lockin")
    assert not r.passed
    assert "top 10" in r.message
