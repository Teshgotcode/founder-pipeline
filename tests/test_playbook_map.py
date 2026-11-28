"""Playbook map: docs/playbook-map.md and playbook.py agree on step ids.

Every step id defined in playbook.py must appear in the map, and every
step id the map names must be a real step in playbook.py.
"""

import re
from pathlib import Path

from founder_pipeline.playbook import STEPS

REPO = Path(__file__).resolve().parent.parent
MAP = REPO / "docs" / "playbook-map.md"

# Step ids as backticked tokens in the map's Step columns: `idea.interview`,
# `challenge`, `pre-idea`. Artifact paths (01-idea/...) and commands
# (`founder prompt ...`) intentionally do not match.
STEP_ID_RE = re.compile(r"`((?:pre-idea|idea|mvp|launch|scale)(?:\.[a-z_]+)?|challenge)`")


def test_map_and_playbook_agree_on_step_ids():
    playbook_ids = {s["id"] for s in STEPS}
    map_ids = set(STEP_ID_RE.findall(MAP.read_text()))
    assert playbook_ids - map_ids == set(), (
        f"playbook steps missing from docs/playbook-map.md: {sorted(playbook_ids - map_ids)}"
    )
    assert map_ids - playbook_ids == set(), (
        f"docs/playbook-map.md names unknown steps: {sorted(map_ids - playbook_ids)}"
    )
