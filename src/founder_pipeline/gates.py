"""Gates: checks that must pass before a stage can be advanced.

Stage-specific artifact gates are registered here in later rounds; the
cross-cutting challenge check lives here from the start.
"""

import re
from dataclasses import dataclass
from pathlib import Path

from .state import STAGE_DIRS, challenge_path

COUNTER_HEADING = re.compile(r"^### Counterargument (\d+)\s*$", re.M)
RESPONSE = re.compile(r"\*\*Response:\*\*(.*)", re.S)


@dataclass
class GateResult:
    name: str
    passed: bool
    message: str = ""


# stage -> list of callables (ws) -> GateResult; filled in by stage modules.
STAGE_GATES: dict[str, list] = {s: [] for s in STAGE_DIRS}


def parse_counterarguments(text: str) -> list[str]:
    """Split an artifact on `### Counterargument N` headings."""
    matches = list(COUNTER_HEADING.finditer(text))
    out = []
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        out.append(text[m.end():end].strip())
    return out


def section(text: str, title: str) -> str | None:
    """Return the body of a `## Title` section, or None if absent."""
    m = re.search(rf"^## {re.escape(title)}[ \t]*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    return m.group(1).strip() if m else None


def bullets(body: str) -> list[str]:
    """Return the bullet lines of a section body."""
    return [line for line in body.splitlines() if line.strip().startswith(("-", "*"))]


def check_challenge(ws: Path, stage: str) -> GateResult:
    path = challenge_path(ws, stage)
    if not path.exists():
        return GateResult(
            "challenge", False, f"{path.name} missing — run `founder challenge {stage}`"
        )
    counters = parse_counterarguments(path.read_text())
    if not counters:
        return GateResult("challenge", False, "no counterarguments found")
    for i, c in enumerate(counters, 1):
        m = RESPONSE.search(c)
        if not m or not m.group(1).strip():
            return GateResult(
                "challenge", False, f"counterargument {i} has no response"
            )
    return GateResult("challenge", True, f"{len(counters)} counterarguments answered")


def run_gates(ws: Path, stage: str) -> list[GateResult]:
    results = [fn(ws) for fn in STAGE_GATES.get(stage, [])]
    results.append(check_challenge(ws, stage))
    return results
