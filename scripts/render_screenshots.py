#!/usr/bin/env python
"""Regenerate the README screenshots: assets/status.svg, assets/playbook.svg, assets/next.svg.

Runs the mock pipeline (no network, no interaction) to mid-MVP in a temp
workspace, then re-renders three CLI commands through a recording rich
Console and exports each as an SVG. Usage:

    .venv/bin/python scripts/render_screenshots.py
"""

import os
import tempfile
from pathlib import Path

from rich.console import Console
from rich.segment import Segment

import founder_pipeline.cli as cli

REPO = Path(__file__).resolve().parent.parent

ANSWERS = "- We hand-build client integrations and it eats a full unpaid day each time.\n"
CHALLENGE = (
    "- Five testers said they would pay; two already asked to buy.\n"
    "- Existing tools only cover the doc-conversion half of the work.\n"
)


def run_to_mid_mvp(tmp: Path) -> None:
    """Drive the mock pipeline from init to the MVP PMF steps (mirrors examples/demo.sh)."""
    (tmp / "answers.yaml").write_text(ANSWERS)
    (tmp / "challenge.yaml").write_text(CHALLENGE)
    answers, challenge = tmp / "answers.yaml", tmp / "challenge.yaml"

    os.chdir(tmp)
    cli.init(Path("acme"), name="Acme")
    os.chdir(tmp / "acme")

    capture("next.svg", lambda: cli.next_cmd(json_output=False, workspace=Path(".")), "founder next", tmp)
    cli.challenge(stage="pre-idea", idea="A tool that turns client API docs into draft integrations", answers_file=challenge, workspace=Path("."))
    cli.interview(answers_file=answers, workspace=Path("."))
    cli.run_cmd(step="idea.competitors", answers_file=answers, workspace=Path("."))
    cli.skip(step="idea.market", reason="no market data yet; revisit after synthesis", workspace=Path("."))
    cli.run_cmd(step="idea.discovery", answers_file=answers, workspace=Path("."))
    for i in range(1, 6):
        cli.log_entry(who=f"interview {i}", persona="solo founder", has_problem="y",
                      last_time="last client handoff", workaround="copied glue code", pain=4,
                      notes="confirmed the pain", workspace=Path("."))
    cli.run_cmd(step="idea.synthesis", answers_file=answers, workspace=Path("."))
    cli.run_cmd(step="idea.assumptions", answers_file=answers, workspace=Path("."))
    cli.prototype(answers_file=answers, run_agent=None, workspace=Path("."))
    for i in range(1, 6):
        cli.test_entry(who=f"tester {i}", in_target_profile="y", completed_core_task="y",
                       would_use="y", quote="when can I use this?", workspace=Path("."))
    cli.verdict(problem_real="yes", solution_fits="yes", enough_signal="yes",
                evidence="5 of 5 interviews confirmed the pain", workspace=Path("."))
    cli.challenge(stage="idea", answers_file=challenge, workspace=Path("."))
    cli.advance(workspace=Path("."))
    capture("playbook.svg", lambda: cli.playbook(stage="idea", markdown=False, workspace=Path(".")), "founder playbook idea", tmp)

    cli.scope(answers_file=answers, workspace=Path("."))
    cli.run_cmd(step="mvp.architecture", answers_file=answers, workspace=Path("."))
    cli.build_brief(workspace=Path("."))
    cli.session_log(built="the doc-to-draft screen", decisions="stateless requests, drafts never stored",
                    assumptions="docs arrive as plain text", workspace=Path("."))
    cli.run_cmd(step="mvp.security", answers_file=answers, workspace=Path("."))
    cli.run_cmd(step="mvp.metrics", answers_file=answers, workspace=Path("."))
    cli.skip(step="mvp.feedback", reason="no users yet; set up intake after the first ten", workspace=Path("."))
    cli.skip(step="mvp.pivot", reason="no stalled iteration cycles yet", workspace=Path("."))
    cli.survey(who="user 1", active="y", answer="very", workspace=Path("."))
    cli.signal(signal_type="retention", evidence="three of five early users came back the next week unprompted", workspace=Path("."))


def capture(name: str, fn, title: str, home: Path) -> None:
    rec = Console(record=True, width=100, force_terminal=True, color_system="truecolor")
    cli.console = rec
    fn()
    # the temp dir must never appear in a screenshot: show it as ~; patch the
    # recorded segments (not the exported SVG) so layout is recomputed
    prefixes = sorted({str(home), str(home.resolve())}, key=len, reverse=True)
    buf = rec._record_buffer
    for i, seg in enumerate(buf):
        text = seg.text
        text = text.replace(str(REPO) + "/src/", "")
        for prefix in prefixes:
            text = text.replace(prefix, "~")
        if text != seg.text:
            buf[i] = Segment(text, seg.style, seg.control)
    out = REPO / "assets" / name
    out.write_text(rec.export_svg(title=title))
    print(f"wrote {out.relative_to(REPO)}")


def main() -> None:
    tmp = Path(tempfile.mkdtemp(prefix="founder-shots-"))
    try:
        run_to_mid_mvp(tmp)
        capture("status.svg", lambda: cli.status(workspace=Path(".")), "founder status", tmp)
    finally:
        cli.console = Console()
        import shutil
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
