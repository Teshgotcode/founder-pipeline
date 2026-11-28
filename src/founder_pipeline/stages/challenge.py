"""Cross-cutting challenge: the LLM argues against the next step, the founder responds."""

import sys
from pathlib import Path

from ..gates import parse_counterarguments
from ..llm import build_llm
from ..session import extract_artifact
from ..state import STAGE_DIRS, challenge_path

PROMPTS = Path(__file__).parent.parent / "prompts"

VALID_STAGES = ("pre-idea", *STAGE_DIRS)


def collect_artifacts(ws: Path, stage: str) -> str:
    d = ws / STAGE_DIRS[stage]
    parts = []
    for f in sorted(d.glob("*.md")):
        if f.name == "challenge.md":
            continue
        parts.append(f"## {f.name}\n{f.read_text().strip()}")
    return "\n\n".join(parts) if parts else "No artifacts yet."


def write_challenge_file(ws: Path, stage: str, text: str) -> Path:
    """Shared writer for a challenge artifact (LLM path and `founder submit`)."""
    path = challenge_path(ws, stage)
    path.write_text(text if text.endswith("\n") else text + "\n")
    return path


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
        brief = f"Stage artifacts:\n{collect_artifacts(ws, stage)}"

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
    path = write_challenge_file(ws, stage, "\n".join(lines))
    return path
