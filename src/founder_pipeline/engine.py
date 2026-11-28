"""The generic playbook engine.

Everything the per-stage modules used to hand-write is driven by the
declarative definition in playbook.py: running a step (LLM path), agent mode
(`next` / `prompt` / `submit`), gate checks, `skip`, `playbook` rendering and
the stage gates behind `advance`.
"""

import re
import sys
from datetime import datetime, timezone
from pathlib import Path

from .gates import (
    GateResult,
    bullets,
    check_challenge,
    checkbox_items,
    is_placeholder,
    norm_cell,
    parse_counterarguments,
    section,
    table_rows,
)
from .llm import build_llm
from .playbook import LAUNCH_OPS_STEPS, STAGES, STEPS, STAGE_META
from .session import extract_artifact, run_session
from .state import STAGE_DIRS, challenge_path, load_config, load_state, save_state

PROMPTS = Path(__file__).parent / "prompts"

VALID_STAGES = ("pre-idea", *STAGES)

INTERVIEW_LOG_TEMPLATE = (
    "# Interview log\n\nOne entry per problem interview. `founder idea log` appends here.\n\n"
)

PROTOTYPE_TESTS_TEMPLATE = (
    "# Prototype tests\n\n"
    "One entry per person you put the prototype in front of. A prototype is a prop; "
    "the conversations are the evidence.\n\n"
)

FOOTER = (
    "\n\n## Required output format\n\n"
    "Run this step in chat with the founder: one question at a time, and never invent "
    "their answers or user-test results. The format above is the required shape of the "
    "final artifact. When it is final, save it to a file and run:\n\n"
    "    founder submit {step} <file>\n\n"
    "<<<ARTIFACT / ARTIFACT>>> sentinels in the file are stripped on submit.\n"
)

SESSION_TEMPLATE = (
    "# MVP session log\n\n"
    "Five minutes of documentation per session, appended with "
    "`founder mvp session-log --built ... --decisions ... --assumptions ...`.\n\n"
    "## Session: <date>\n"
    "- Start: reread 02-mvp/scope.md and 02-mvp/CLAUDE.md before building.\n"
    "- Task: <what this session set out to build>\n"
    "- Constraints: <what it must not touch or add>\n"
    "- End: log what shipped, what was decided, what was assumed.\n"
)

CHALLENGE_AGENT_FORMAT = (
    "\n\n## Agent output format\n\n"
    "One heading per counterargument. After each counterargument's body, record\n"
    "the founder's response verbatim:\n\n"
    "### Counterargument 1\n"
    "<argument, kill criteria, evidence that would change your mind>\n\n"
    "**Response:** <the founder's own words>\n\n"
    "Ask the founder for a response to every counterargument and record it\n"
    "verbatim; never write the founder's response yourself.\n"
)


# ---------------------------------------------------------------- steps


def get_step(ws: Path, step_id: str, stage: str | None = None) -> dict:
    """One step definition by id; per-stage ids (challenge) resolve to the
    current stage unless a stage is given."""
    matches = [s for s in STEPS if s["id"] == step_id and (stage is None or s["stage"] == stage)]
    if len(matches) > 1 and stage is None:
        cur = load_state(ws)["current_stage"]
        matches = [s for s in matches if s["stage"] == cur] or matches
    if not matches:
        known = sorted({s["id"] for s in STEPS})
        raise ValueError(f"unknown step {step_id!r}; expected one of: {', '.join(known)}")
    return matches[0]


def _fmt(msg: str, **kw) -> str:
    try:
        return msg.format(**kw)
    except (KeyError, IndexError):
        return msg


def _read(ws: Path, rel: str) -> str | None:
    p = ws / rel
    return p.read_text() if p.exists() else None


def _missing(ws: Path, c: dict, name: str) -> GateResult:
    hint = c.get("hint")
    msg = f"{c['artifact']} missing" + (f" — run `{hint}`" if hint else "")
    return GateResult(name, False, msg)


def _require(ws: Path, rel: str, message: str) -> str:
    text = _read(ws, rel)
    if text is None:
        raise ValueError(message)
    return text


# ---------------------------------------------------------------- gate checks


def _check_file_exists(ws, c, step):
    if _read(ws, c["artifact"]) is None:
        return GateResult(step["id"], False, _fmt(c.get("fail_msg", "{artifact} missing"), artifact=c["artifact"]))
    return GateResult(step["id"], True, "exists")


def _check_min_chars(ws, c, step):
    text = _read(ws, c["artifact"])
    if text is None:
        return _missing(ws, c, step["id"])
    if len(text) < c["n"]:
        return GateResult(
            step["id"], False,
            _fmt(c.get("fail_msg", "{artifact} is shorter than {n} characters"),
                 artifact=Path(c["artifact"]).name, n=c["n"]),
        )
    return GateResult(step["id"], True, f"at least {c['n']} characters")


def _check_sections_present(ws, c, step):
    text = _read(ws, c["artifact"])
    if text is None:
        return _missing(ws, c, step["id"])
    for title in c["sections"]:
        body = section(text, title)
        if body is None:
            return GateResult(
                step["id"], False,
                _fmt(c.get("fail_msg", "missing section '## {section}'"), section=title,
                     artifact=Path(c["artifact"]).name),
            )
        if (
            len(body) < c.get("min_chars", 1)
            or body.lower().strip(". ").rstrip() in {"tbd", "todo", "placeholder", "n/a", "..."}
            or re.fullmatch(r"<[^>]*>", body)
        ):
            return GateResult(
                step["id"], False,
                _fmt(c.get("fail_msg", "section '## {section}' is a placeholder or too short"), section=title),
            )
    return GateResult(step["id"], True, "all sections present and concrete")


def _check_bullets(ws, c, step):
    body = section(_read(ws, c["artifact"]) or "", c["section"])
    found = bullets(body) if body else []
    n = c["n"]
    if c["check"] == "bullets_min" and len(found) < n:
        return GateResult(
            step["id"], False,
            _fmt(c.get("fail_msg", "'## {section}' needs at least {n} bullet(s)"), section=c["section"], n=n),
        )
    if c["check"] == "bullets_exact" and len(found) != n:
        return GateResult(
            step["id"], False,
            _fmt(c.get("fail_msg", "'## {section}' must have exactly {n} bullet(s), found {count}"),
                 section=c["section"], n=n, count=len(found)),
        )
    return GateResult(step["id"], True, f"{len(found)} bullet(s) in '## {c['section']}'")


def _check_bullet_pattern(ws, c, step):
    body = section(_read(ws, c["artifact"]) or "", c["section"])
    for b in (bullets(body) if body else []):
        if not re.search(c["pattern"], b):
            return GateResult(
                step["id"], False,
                _fmt(c.get("fail_msg", "'## {section}' bullet does not match {pattern}"),
                     section=c["section"], pattern=c["pattern"], bullet=b[:60]),
            )
    return GateResult(step["id"], True, "every bullet matches")


def _check_table_rows_min(ws, c, step):
    text = _read(ws, c["artifact"])
    rows = table_rows(text or "")
    n = c["n"]
    if c.get("cap_field"):
        # the artifact states how many there are (e.g. "Customers today: 4");
        # early companies have fewer than the target, so require min(n, stated)
        m = re.search(rf"^{re.escape(c['cap_field'])}:\s*(\d+)", text or "", re.M)
        n = min(n, int(m.group(1)) if m else n)
    if len(rows) < n:
        return GateResult(
            step["id"], False,
            _fmt(c.get("fail_msg", "table has fewer than {n} rows"), n=n, row="",
                 artifact=Path(c["artifact"]).name, count=len(rows)),
        )
    return GateResult(step["id"], True, f"{len(rows)} rows")


def _check_table_rows_exact(ws, c, step):
    rows = table_rows(_read(ws, c["artifact"]) or "")
    if len(rows) != c["n"]:
        return GateResult(
            step["id"], False,
            _fmt(c.get("fail_msg", "table must have exactly {n} rows, found {count}"), n=c["n"], count=len(rows), row=""),
        )
    return GateResult(step["id"], True, f"exactly {len(rows)} rows")


def _check_table_columns(ws, c, step):
    rows = table_rows(_read(ws, c["artifact"]) or "")
    for r in rows:
        if len(r) < c["n"]:
            return GateResult(
                step["id"], False, _fmt(c.get("fail_msg", "row needs at least {n} columns"), n=c["n"], row="|".join(r))
            )
    return GateResult(step["id"], True, f"every row has {c['n']} columns")


def _check_column_pattern(ws, c, step):
    rows = table_rows(_read(ws, c["artifact"]) or "")
    col = c["column"]
    for r in rows:
        if len(r) <= abs(col) - (1 if col < 0 else 0):
            return GateResult(step["id"], False, _fmt(c.get("fail_msg", "malformed row: {row}"), row="|".join(r), value=""))
        if not re.search(c["pattern"], r[col], re.I):
            return GateResult(
                step["id"], False,
                _fmt(c.get("fail_msg", "column {column} does not match {pattern}"), column=col, pattern=c["pattern"], row="|".join(r), value=r[col]),
            )
    return GateResult(step["id"], True, "column values match")


def _check_row_details(ws, c, step):
    """For each table row whose `where` column equals a value, a `### <row>`
    detail block must exist with a `- <Field>:` line per named field."""
    text = _read(ws, c["artifact"])
    if text is None:
        return _missing(ws, c, step["id"])
    where = c["where"]
    col = where["column"]
    tasks = [
        r[0] for r in table_rows(text)
        if len(r) >= abs(col) and norm_cell(r[col]) == where["equals"]
    ]
    for task in tasks:
        m = re.search(rf"^### {re.escape(task)}[ \t]*\n(.*?)(?=^### |^## |\Z)", text, re.M | re.S | re.I)
        if not m:
            return GateResult(step["id"], False, _fmt(c.get("fail_missing", "'{row}' has no detail block"), row=task))
        for f in c["fields"]:
            if not re.search(rf"^-\s*{re.escape(f)}\s*:", m.group(1), re.M | re.I):
                return GateResult(
                    step["id"], False, _fmt(c.get("fail_field", "'{row}' is missing '{field}'"), row=task, field=f)
                )
    return GateResult(step["id"], True, f"every {where['equals']} row has its details")


def _check_column_values(ws, c, step):
    rows = table_rows(_read(ws, c["artifact"]) or "")
    col = c["column"]
    for r in rows:
        if len(r) <= abs(col) - (1 if col < 0 else 0):
            return GateResult(step["id"], False, _fmt(c.get("fail_msg", "malformed row: {row}"), row="|".join(r)))
        v = r[col]
        if c.get("nonempty") and not v.strip():
            return GateResult(
                step["id"], False, _fmt(c.get("fail_msg", "column {column} must not be empty"), column=col, row="|".join(r), value=v)
            )
        if c.get("values") and norm_cell(v) not in c["values"]:
            return GateResult(
                step["id"], False,
                _fmt(c.get("fail_msg", "column {column} must be one of {values}, got: {value}"),
                     column=col, values=" or ".join(c["values"]), value=v),
            )
    return GateResult(step["id"], True, "column values valid")


def _check_checklist_min(ws, c, step):
    text = _read(ws, c["artifact"])
    if text is None:
        return _missing(ws, c, step["id"])
    items = checkbox_items(text)
    if len(items) < c["n"]:
        return GateResult(
            step["id"], False,
            _fmt(c.get("fail_msg", "{artifact} needs at least {n} checklist items"),
                 artifact=Path(c["artifact"]).name, n=c["n"]),
        )
    return GateResult(step["id"], True, f"{len(items)} checklist items")


def _check_log_count(ws, c, step):
    text = _read(ws, c["artifact"])
    if text is None:
        return GateResult(step["id"], False, c.get("fail_missing", f"{c['artifact']} missing — run `founder idea log`"))
    count = sum(1 for line in text.splitlines() if line.strip() == c["line"])
    n = load_config(ws).get(c["config"], c["n"]) if c.get("config") else c["n"]
    if count < n:
        return GateResult(
            step["id"], False,
            _fmt(c.get("fail_msg", "only {count} of {n} matching entries in {artifact}"),
                 count=count, n=n, artifact=c["artifact"]),
        )
    return GateResult(step["id"], True, f"{count} matching entries")


def _check_ratio_min(ws, c, step):
    text = _read(ws, c["artifact"])
    if text is None:
        return _missing(ws, c, step["id"])
    entries = [m.group(1).strip() for m in re.finditer(rf"^- {re.escape(c['field'])}:(.*)$", text, re.M)]
    hits = [e for e in entries if e.lower() == c["value"].lower()]
    ratio = len(hits) / len(entries) if entries else 0.0
    if ratio < c["min"]:
        return GateResult(
            step["id"], False,
            _fmt(c.get("fail_msg", "{field}: only {hits}/{total} are '{value}' (need at least {min})"),
                 field=c["field"], hits=len(hits), total=len(entries), value=c["value"], min=c["min"]),
        )
    return GateResult(step["id"], True, f"{len(hits)}/{len(entries)} are '{c['value']}'")


def _check_pmf(ws, c, step):
    """At least one retention/revenue/referral signal; at 10+ survey
    responses, 40% of active users must be 'very disappointed'."""
    text = _read(ws, c["artifact"])
    if text is None:
        return GateResult(
            step["id"], False,
            f"{c['artifact']} missing — run `founder mvp survey` and `founder mvp signal`",
        )
    signals = re.findall(r"^- Signal: (retention|revenue|referral)\b", text, re.M)
    if not signals:
        return GateResult(
            step["id"], False,
            "no retention, revenue or referral signal with evidence — run "
            "`founder mvp signal --type retention|revenue|referral --evidence \"...\"`",
        )
    entries = re.findall(r"- Active: (y|n)\n- Answer: (very|somewhat|not)", text)
    if len(entries) >= 10:
        active = [v for a, v in entries if a == "y"]
        if active:
            share = sum(1 for v in active if v == "very") / len(active)
            if share < 0.4:
                return GateResult(
                    step["id"], False,
                    f"only {round(share * 100)}% of active users are 'very disappointed' "
                    "(need 40% at 10+ responses) — run `founder mvp pivot` to diagnose",
                )
    return GateResult(step["id"], True, f"{len(signals)} signal(s), {len(entries)} survey response(s)")


def _check_verdict_is(ws, c, step):
    text = _read(ws, c["artifact"])
    if text is None:
        return GateResult(step["id"], False, c.get("fail_missing", f"{c['artifact']} missing"))
    label = c.get("label", "Verdict")
    m = re.search(rf"\*\*{re.escape(label)}:\*\*\s*(\w+)", text)
    if not m:
        return GateResult(step["id"], False, c.get("fail_missing", f"{c['artifact']} has no '**{label}:**' line"))
    if c.get("value") and m.group(1).lower() != c["value"]:
        return GateResult(
            step["id"], False,
            _fmt(c.get("fail_msg", "verdict is {found}, expected {value}"), found=m.group(1), value=c["value"]),
        )
    return GateResult(step["id"], True, f"{label} is {m.group(1)}")


def _check_text_matches(ws, c, step):
    text = _read(ws, c["artifact"])
    if text is None:
        return _missing(ws, c, step["id"])
    if not re.search(c["pattern"], text, re.I):
        return GateResult(
            step["id"], False,
            _fmt(c.get("fail_msg", "{artifact} does not match {pattern}"),
                 artifact=Path(c["artifact"]).name, pattern=c["pattern"]),
        )
    return GateResult(step["id"], True, "contains the required text")


def _check_text_not_matches(ws, c, step):
    text = _read(ws, c["artifact"])
    if text is None:
        return _missing(ws, c, step["id"])
    if c.get("section"):
        body = section(text, c["section"])
        if body is None:
            return GateResult(step["id"], False, _fmt("missing section '## {section}'", section=c["section"]))
        text = body
    m = re.search(c["pattern"], text, re.I)
    if m:
        return GateResult(
            step["id"], False,
            _fmt(c.get("fail_msg", "{artifact} must not match {pattern}"),
                 artifact=Path(c["artifact"]).name, pattern=c["pattern"], match=m.group(0)),
        )
    return GateResult(step["id"], True, "no banned phrasing found")


def _check_section_matches(ws, c, step):
    text = _read(ws, c["artifact"])
    if text is None:
        return _missing(ws, c, step["id"])
    body = section(text, c["section"])
    if body is None:
        return GateResult(step["id"], False, _fmt("missing section '## {section}'", section=c["section"]))
    if not re.search(c["pattern"], body):
        return GateResult(
            step["id"], False,
            _fmt(c.get("fail_msg", "'## {section}' does not match {pattern}"), section=c["section"], pattern=c["pattern"]),
        )
    return GateResult(step["id"], True, f"'## {c['section']}' matches")


def _check_rows_covered(ws, c, step):
    src = _read(ws, c["from"])
    rows = table_rows(src) if src is not None else []
    where = c["where"]
    mc = c["match_column"]
    cols = c["filled_columns"]
    target_rows = [
        r for r in rows
        if len(r) > abs(where["column"]) - (1 if where["column"] < 0 else 0)
        and norm_cell(r[where["column"]]) == where["equals"]
    ]
    plan = _read(ws, c["artifact"])
    prows = table_rows(plan) if plan is not None else []
    pmap = {
        norm_cell(r[mc]): r
        for r in prows if r and len(r) > mc
    }
    for r in target_rows:
        key = norm_cell(r[mc]) if len(r) > mc else ""
        row = pmap.get(key)
        if row is None:
            return GateResult(step["id"], False, _fmt(c.get("fail_missing", "row not covered: {row}"), row=r[mc]))
        for fc in cols:
            if len(row) <= fc or not row[fc].strip() or is_placeholder(row[fc]):
                return GateResult(step["id"], False, _fmt(c.get("fail_empty", "row has no owner or rule: {row}"), row=r[mc]))
    return GateResult(step["id"], True, f"every covered row ({len(target_rows)}) has an owner or rule")


def _check_synthesis_current(ws, c, step):
    # one synthesis file per `every` confirmed interviews, and at least one
    log = _read(ws, c["artifact"])
    logged = sum(1 for line in log.splitlines() if line.strip() == c["log_line"]) if log else 0
    found = len(list(ws.glob(c["glob"])))
    need = max(1, logged // c["every"])
    if found < need:
        msg = f"{logged} logged interviews need {need} synthesis file(s), found {found}"
        if c.get("hint"):
            msg += f" — run `{c['hint']}`"
        return GateResult(step["id"], False, msg)
    return GateResult(step["id"], True, f"{found} synthesis file(s) cover {logged} interviews")


def _check_challenge(ws, c, step):
    return check_challenge(ws, step["stage"])


# Check name -> function. Each takes (ws, check dict, step dict).
GATE_CHECKS = {
    "file_exists": _check_file_exists,
    "min_chars": _check_min_chars,
    "sections_present": _check_sections_present,
    "bullets_min": _check_bullets,
    "bullets_exact": _check_bullets,
    "bullet_pattern": _check_bullet_pattern,
    "table_rows_min": _check_table_rows_min,
    "table_rows_exact": _check_table_rows_exact,
    "table_columns": _check_table_columns,
    "column_values": _check_column_values,
    "column_pattern": _check_column_pattern,
    "row_details": _check_row_details,
    "checklist_min": _check_checklist_min,
    "log_count": _check_log_count,
    "ratio_min": _check_ratio_min,
    "verdict_is": _check_verdict_is,
    "text_matches": _check_text_matches,
    "text_not_matches": _check_text_not_matches,
    "section_matches": _check_section_matches,
    "rows_covered": _check_rows_covered,
    "synthesis_current": _check_synthesis_current,
    "challenge": _check_challenge,
    "pmf": _check_pmf,
}


def evaluate_check(ws: Path, c: dict, step: dict) -> GateResult:
    """One declarative gate check, dispatched by `check` type."""
    fn = GATE_CHECKS.get(c["check"])
    if fn is None:
        raise ValueError(f"unknown gate check {c['check']!r}")
    return fn(ws, c, step)


def step_gate_results(ws: Path, step: dict | str, gate: list | None = None) -> list[GateResult]:
    """The gate result for one step: its first failing check, or a pass.

    gate overrides the step's advance gate (used for the lighter done_gate).
    """
    if isinstance(step, str):
        step = get_step(ws, step)
    name = step["id"]
    if step["kind"] == "challenge":
        return [check_challenge(ws, step["stage"])]
    gate = step.get("gate", []) if gate is None else gate
    if not gate:
        missing = [a for a in step.get("artifacts", []) if not (ws / a).exists()]
        if missing:
            return [GateResult(name, False, f"{missing[0]} missing")]
        return []
    for c in gate:
        r = evaluate_check(ws, c, step)
        if not r.passed:
            return [GateResult(name, False, r.message)]
    return [GateResult(name, True, step.get("pass_msg", "ok"))]


def step_gate(ws: Path, step_id: str) -> GateResult:
    results = step_gate_results(ws, step_id)
    return results[0] if results else GateResult(step_id, True, "no gate")


def run_gates(ws: Path, stage: str) -> list[GateResult]:
    """A stage's advance gate: every required step's gate, in definition order."""
    out = []
    for s in STEPS:
        if s["stage"] == stage and s["required"]:
            out.extend(step_gate_results(ws, s))
    return out


# ---------------------------------------------------------------- writers


def _write_rel(ws: Path, rel: str, text: str) -> Path:
    path = ws / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n")
    return path


def _build_task(scope_text: str) -> str:
    does = section(scope_text, "Does")
    leaves = section(scope_text, "Deliberately leaves out") or ""
    return (
        "# BUILD_TASK\n\n"
        "Build exactly what is listed under **In scope**, and nothing else.\n\n"
        "## In scope\n\n"
        f"{does}\n\n"
        "## Explicitly out of scope — do NOT build any of this\n\n"
        f"{leaves}\n"
    )


def write_build_brief(ws: Path) -> list[Path]:
    """Regenerate the coding-agent brief from scope + CLAUDE.md, plus the
    session-log template (`founder mvp build-brief`)."""
    scope_text = _require(ws, "02-mvp/scope.md", "02-mvp/scope.md missing — run `founder mvp scope` first.")
    if not (ws / "02-mvp" / "CLAUDE.md").exists():
        raise ValueError(
            "02-mvp/CLAUDE.md missing — run `founder prompt mvp.architecture`, "
            "then `founder submit mvp.architecture <file>`"
        )
    brief = _build_task(scope_text) + (
        "\n## Persistent context\n\n"
        "Read 02-mvp/CLAUDE.md before building: it holds the architectural decisions. "
        "Do not build past the scope above.\n"
    )
    return [
        _write_rel(ws, "02-mvp/BUILD_TASK.md", brief),
        _write_rel(ws, "02-mvp/SESSION_TEMPLATE.md", SESSION_TEMPLATE),
    ]


def write_artifacts(ws: Path, step: dict, text: str) -> list[Path]:
    """Save the step's artifact(s) through its named writer."""
    w = step.get("writer") or "plain"
    if w == "challenge":
        path = challenge_path(ws, step["stage"])
        path.write_text(text if text.endswith("\n") else text + "\n")
        return [path]
    if w == "prototype":
        spec = _write_rel(ws, step["artifacts"][0], text)
        brief = _write_rel(
            ws, step["artifacts"][1],
            "# PROTOTYPE_TASK\n\n"
            "Build exactly the prototype described below, and nothing else. Give the task "
            "to a coding agent (Claude Code, Hermes, or similar), or build it manually.\n\n"
            f"{text.rstrip()}\n",
        )
        return [spec, brief]
    if w == "scope":
        path = _write_rel(ws, step["artifacts"][0], text)
        paths = [path]
        if step_gate(ws, step["id"]).passed:
            paths.append(_write_rel(ws, step["artifacts"][1], _build_task(text)))
        return paths
    if w == "synthesis":
        n = len(list((ws / "01-idea").glob("synthesis-*.md"))) + 1
        return [_write_rel(ws, f"01-idea/synthesis-{n}.md", text)]
    return [_write_rel(ws, step["artifacts"][0], text)]


# ---------------------------------------------------------------- prompts


def _problem_context(ws: Path) -> str:
    p = ws / "01-idea" / "problem.md"
    if not p.exists():
        raise ValueError("01-idea/problem.md missing — run `founder idea interview` first.")
    parts = [f"## Problem\n{p.read_text().strip()}"]
    for name in ("prototype-spec.md", "interview-log.md", "prototype-tests.md", "verdict.md"):
        f = ws / "01-idea" / name
        if f.exists():
            parts.append(f"## Prototype findings: {name}\n{f.read_text().strip()}")
    return "\n\n".join(parts)


def _ops_context(ws: Path) -> str:
    parts = []
    for name in ("shipping-cadence.md", "spec-template.md", "bug-triage.md", "weekly-metrics.md"):
        p = ws / "03-launch" / name
        if p.exists():
            parts.append(f"## {name}\n{p.read_text().strip()}")
    return "\n\n".join(parts) if parts else "No launch ops docs yet."


CONTEXTS = {
    "problem": lambda ws: "\n\nFounder context:\n" + _problem_context(ws),
    "scope": lambda ws: "\nThe MVP scope, for context:\n"
    + _require(ws, "02-mvp/scope.md", "02-mvp/scope.md missing — run `founder prompt mvp.scope`, then `founder submit mvp.scope <file>`"),
    "ops": lambda ws: "\n\nLaunch ops context:\n" + _ops_context(ws),
    "decisions": lambda ws: "\n\nDecisions table, for context:\n"
    + _require(ws, "04-scale/decisions.md", "04-scale/decisions.md missing — run `founder prompt scale.map`, then `founder submit scale.map <file>`"),
    "away_week": lambda ws: "\n\nThe away week you just wrote:\n" + _require(ws, "04-scale/away-week.md", "04-scale/away-week.md missing"),
    "interview_log": lambda ws: "\n\nThe interview log so far:\n"
    + _require(ws, "01-idea/interview-log.md", "01-idea/interview-log.md missing — run `founder idea log` first."),
}


def build_prompt(ws: Path, step: dict, footer: bool = False) -> str:
    text = (PROMPTS / step["prompt"]).read_text()
    for cname in step.get("context", []):
        text += CONTEXTS[cname](ws)
    if step.get("suffix"):
        text += step["suffix"]
    if footer:
        text += FOOTER.format(step=step["id"])
    return text


def collect_artifacts(ws: Path, stage: str) -> str:
    d = ws / STAGE_DIRS[stage]
    parts = []
    for f in sorted(d.glob("*.md")):
        if f.name == "challenge.md":
            continue
        parts.append(f"## {f.name}\n{f.read_text().strip()}")
    return "\n\n".join(parts) if parts else "No artifacts yet."


def _pitfalls_block(stage: str) -> str:
    """The stage's pitfalls, named explicitly for the challenge to argue."""
    meta = STAGE_META[stage]
    return (
        f"\n\n{stage} stage's known pitfalls — argue at least one of them explicitly:\n"
        + "\n".join(f"- {p}" for p in meta["pitfalls"])
        + "\n\nThen a short pre-mortem: it is 12 months later and this startup failed. Why?"
    )


def challenge_prompt(ws: Path, stage: str) -> str:
    if stage == "pre-idea":
        return (
            (PROMPTS / "challenge.md").read_text()
            + _pitfalls_block(stage)
            + "\n\nNo artifacts yet. Ask the founder to describe the startup idea in a few "
            "sentences, then argue against building it at all."
            + CHALLENGE_AGENT_FORMAT
        )
    return (
        (PROMPTS / "challenge.md").read_text()
        + _pitfalls_block(stage)
        + "\n\nStage artifacts:\n"
        + collect_artifacts(ws, stage)
        + CHALLENGE_AGENT_FORMAT
    )


def prompt_for(ws: Path, step_id: str) -> str:
    """The step's prompt markdown with the LLM path's context injected."""
    step = get_step(ws, step_id)
    if step["kind"] == "challenge":
        stage = load_state(ws)["current_stage"]
        if stage == "done":
            raise ValueError("pipeline is complete; nothing left to challenge")
        return challenge_prompt(ws, step["stage"]) + FOOTER.format(step=step_id)
    if step["kind"] != "chat":
        raise ValueError(f"step {step_id!r} has no chat prompt; use: {step.get('command')}")
    return build_prompt(ws, step, footer=True)


# ---------------------------------------------------------------- running


def run_challenge(ws: Path, stage: str, idea: str | None = None, answers: list[str] | None = None) -> Path:
    if stage not in VALID_STAGES:
        raise ValueError(f"unknown stage {stage!r}; expected one of {', '.join(VALID_STAGES)}")
    llm = build_llm(ws)
    system = (PROMPTS / "challenge.md").read_text()
    if stage == "pre-idea":
        if idea is None:
            if not sys.stdin.isatty():
                raise ValueError("pre-idea challenge needs --idea when not interactive")
            idea = input("Describe the startup idea in a few sentences: ")
        brief = (
            f"The founder wants to build this startup:\n{idea}\n\n"
            "There are no artifacts yet. Argue against building the startup at all."
        )
    else:
        brief = f"Stage artifacts:\n{collect_artifacts(ws, stage)}" + _pitfalls_block(stage)

    messages = [{"role": "user", "content": brief}]
    artifact = None
    reply = ""
    for _ in range(3):
        reply = llm.chat(system, messages, step="challenge")
        artifact = extract_artifact(reply)
        if artifact is not None:
            break
        messages += [
            {"role": "assistant", "content": reply},
            {"role": "user", "content": "Continue. Give me the counterarguments now."},
        ]
    counters = parse_counterarguments(artifact or reply)
    if not counters:
        raise ValueError("model output did not contain numbered counterarguments")

    lines = [f"# Challenge: {stage}", ""]
    for i, c in enumerate(counters, 1):
        if answers:
            response = answers.pop(0)
        elif sys.stdin.isatty():
            response = input(f"Response to counterargument {i}: ")
        else:
            raise ValueError(f"no response provided for counterargument {i}")
        lines += [f"### Counterargument {i}", c, "", f"**Response:** {response}", ""]
    return _write_rel(ws, str(challenge_path(ws, stage).relative_to(ws)), "\n".join(lines))


def run_step(ws: Path, step_id: str, answers: list[str] | None = None, idea: str | None = None):
    """The generic LLM path for one step. Returns (paths, gate results)."""
    step = get_step(ws, step_id)
    if step["kind"] == "challenge":
        path = run_challenge(ws, step["stage"], idea=idea, answers=answers)
        return [path], [check_challenge(ws, step["stage"])]
    if step["kind"] != "chat":
        raise ValueError(f"{step_id} is recorded with the CLI: {step.get('command')}")
    artifact = run_session(build_llm(ws), build_prompt(ws, step), answers=answers, step=step_id)
    paths = write_artifacts(ws, step, artifact)
    return paths, step_gate_results(ws, step)


def submit_artifact(ws: Path, step_id: str, text: str) -> tuple[list[Path], list[GateResult]]:
    """Save an agent-written artifact through the step's writer and run its gate."""
    step = get_step(ws, step_id)
    if step["kind"] in ("log", "verdict"):
        raise ValueError(f"{step_id} is recorded with the CLI: {step.get('command')}")
    stripped = extract_artifact(text)
    if stripped is not None:
        text = stripped
    if step["kind"] == "challenge":
        paths = write_artifacts(ws, step, text)
        results = [check_challenge(ws, step["stage"])]
    else:
        paths = write_artifacts(ws, step, text)
        results = step_gate_results(ws, step)
    state = load_state(ws)
    state.setdefault("submissions", {})[step_id] = {
        "file": str(paths[0].relative_to(ws)),
        "passed": all(r.passed for r in results),
    }
    save_state(ws, state)
    return paths, results


def skip_step(ws: Path, step_id: str, reason: str) -> dict:
    """Record why a step is skipped; `next` stops offering it."""
    get_step(ws, step_id)  # validate
    state = load_state(ws)
    skipped = state.setdefault("skipped", {})
    entry = {"reason": reason, "at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    skipped[step_id] = entry
    save_state(ws, state)
    return entry


# ---------------------------------------------------------------- next / status


def step_done(ws: Path, step: dict) -> bool:
    if step.get("advance"):
        return load_state(ws)["current_stage"] != step["stage"]
    gate = step.get("done_gate", step.get("gate"))
    return all(r.passed for r in step_gate_results(ws, step, gate=gate))


def _advance_step(stage: str) -> dict:
    return {
        "id": "advance",
        "stage": stage,
        "kind": "advance",
        "required": True,
        "advance": True,
        "command": "founder advance",
        "artifacts": [],
        "why": "all stage steps are done",
    }


def pipeline_steps() -> list[dict]:
    """The full step walk: pre-idea, then each stage's steps, challenge and advance."""
    out = []
    prev = None
    for s in STEPS:
        if prev is not None and s["stage"] != prev:
            out.append(_advance_step(prev))
        prev = s["stage"]
        out.append(s)
    if prev is not None:
        out.append(_advance_step(prev))
    return out


# LLM-path command hints in gate messages, mapped to their agent-mode commands.
_AGENT_HINTS = {
    "founder idea interview": "founder prompt idea.interview, then `founder submit idea.interview <file>`",
    "founder idea prototype": "founder prompt idea.prototype, then `founder submit idea.prototype <file>`",
    "founder mvp scope": "founder prompt mvp.scope, then `founder submit mvp.scope <file>`",
    "founder launch ops": "founder prompt launch.cadence (and the other three launch steps), "
    "then `founder submit <step> <file>`",
    "founder scale map": "founder prompt scale.map, then `founder submit scale.map <file>`",
    "founder scale away-test": "founder prompt scale.away_week, then `founder submit scale.away_week <file>`",
}


def _agent_hint(msg: str, stage: str) -> str:
    hints = dict(_AGENT_HINTS)
    if stage == "pre-idea":
        hints[f"founder challenge {stage}"] = (
            "founder prompt pre-idea`, then `founder submit pre-idea <file>`"
        )
    else:
        hints[f"founder challenge {stage}"] = (
            "founder prompt challenge, then `founder submit challenge <file>`"
        )
    for old, new in hints.items():
        msg = msg.replace(old, new)
    return msg


def _info(ws: Path, s: dict, skipped: dict) -> dict:
    why = s["why"]
    gate_status = None
    if s.get("advance"):
        failed = [r for r in run_gates(ws, s["stage"]) if not r.passed]
        if failed:
            gate_status = "fail"
            why = "failing gate: " + "; ".join(f"{r.name}: {r.message}" for r in failed)
        else:
            gate_status = "pass"
            why = "all stage gates pass"
    elif s["id"] in skipped:
        why = f"skipped: {skipped[s['id']]['reason']}"
    else:
        results = step_gate_results(ws, s)
        if results and not results[0].passed:
            gate_status = "fail"
            why = f"{results[0].name}: {results[0].message}"
        elif results:
            gate_status = "pass"
    prompt_file = s.get("prompt")
    return {
        "stage": s["stage"],
        "step": s["id"],
        "command": s.get("command") or (f"founder prompt {s['id']}" if s["kind"] in ("chat", "challenge") else None),
        "prompt_path": str(PROMPTS / prompt_file) if prompt_file else None,
        "artifact_paths": list(s.get("artifacts", [])),
        "gate_status": gate_status,
        "optional": not s["required"],
        "why": _agent_hint(why, s["stage"]),
    }


def next_action(ws: Path) -> dict:
    """The single next action for this workspace, from state.json plus disk."""
    state = load_state(ws)
    if state["current_stage"] == "done":
        return {
            "stage": "done",
            "step": "complete",
            "command": None,
            "prompt_path": None,
            "artifact_paths": [],
            "gate_status": "pass",
            "optional": False,
            "why": "all stages complete",
        }
    skipped = state.get("skipped", {})
    for s in pipeline_steps():
        if s.get("advance"):
            if not step_done(ws, s):
                return _info(ws, s, skipped)
            continue
        if s["id"] in skipped:
            continue
        if not step_done(ws, s):
            return _info(ws, s, skipped)
    raise RuntimeError("pipeline has no next step but is not done")  # pragma: no cover


# ---------------------------------------------------------------- playbook


def playbook_markdown(stage: str | None = None) -> str:
    """The playbook as markdown: stage goals, exit criteria, pitfalls, steps."""
    stages = [stage] if stage else ["pre-idea", *STAGES]
    lines = []
    for st in stages:
        meta = STAGE_META[st]
        lines += [f"## Stage: {st}", "", f"Goal: {meta['goal']}", "", f"Exit question: {meta['exit_question']}", "", "Exit criteria:"]
        lines += [f"- {c}" for c in meta["exit_criteria"]]
        lines += ["", "Pitfalls:"] + [f"- {p}" for p in meta["pitfalls"]]
        lines += ["", "| Step | Required | Source | Artifact |", "| --- | --- | --- | --- |"]
        for s in STEPS:
            if s["stage"] != st:
                continue
            req = "required" if s["required"] else "optional"
            lines.append(f"| {s['id']} | {req} | {s['source']} | {', '.join(s.get('artifacts', []))} |")
        lines.append("")
    return "\n".join(lines)
