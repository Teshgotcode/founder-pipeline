"""Gate plumbing shared by the engine: text helpers and the challenge check.

All stage/step gates are declarative data in playbook.py, evaluated by
engine.evaluate_check; only the cross-cutting challenge check lives here.
"""

import re
from dataclasses import dataclass
from pathlib import Path

from .state import challenge_path

COUNTER_HEADING = re.compile(r"^### Counterargument (\d+)\s*$", re.M)
RESPONSE = re.compile(r"\*\*Response:\*\*(.*)", re.S)
CHECKBOX = re.compile(r"^- \[([ xX])\]\s*(.*)$", re.M)

# Cell values that mean "not really filled in".
PLACEHOLDERS = {"tbd", "todo", "placeholder", "n/a", "..."}


@dataclass
class GateResult:
    name: str
    passed: bool
    message: str = ""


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


def table_rows(text: str) -> list[list[str]]:
    """Data rows of the first markdown table, header and separator skipped."""
    rows = []
    for line in text.splitlines():
        if not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if cells and all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
            continue
        rows.append(cells)
    return rows[1:] if rows else []  # drop the header row


def checkbox_items(text: str) -> list[tuple[bool, str]]:
    """(checked, text) pairs of every `- [ ]` / `- [x]` item."""
    return [(m.group(1).strip().lower() == "x", m.group(2)) for m in CHECKBOX.finditer(text)]


def norm_cell(cell: str) -> str:
    return re.sub(r"\s+", " ", cell).strip().lower()


def is_placeholder(value: str) -> bool:
    v = value.strip()
    return v.lower() in PLACEHOLDERS or bool(re.fullmatch(r"<[^>]*>", v))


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
