"""Skill packaging: frontmatter parses, JSON manifests parse, and every
`founder <cmd>` mentioned in SKILL.md exists in the Typer app (drift test)."""

import json
import re
from pathlib import Path

import typer.main
import yaml

from founder_pipeline.cli import app

REPO = Path(__file__).resolve().parent.parent
SKILL = REPO / "skills" / "founder-pipeline" / "SKILL.md"

COMMAND_RE = re.compile(r"`founder ([a-z][a-z0-9_-]+(?: [a-z][a-z0-9_.-]+)*)`")


def _command_tree() -> dict[str, set[str]]:
    """Top-level command name -> its subcommand names (empty if not a group)."""
    root = typer.main.get_command(app)
    return {
        name: set(getattr(cmd, "commands", {}))
        for name, cmd in root.commands.items()
    }


def _frontmatter() -> dict:
    text = SKILL.read_text()
    assert text.startswith("---\n"), "SKILL.md must start with frontmatter"
    return yaml.safe_load(text.split("---\n", 2)[1])


def test_skill_frontmatter_parses():
    fm = _frontmatter()
    assert fm["name"] == "founder-pipeline"
    assert "validate a startup idea" in fm["description"]
    assert "argue against my idea" in fm["description"]


def test_plugin_manifests_parse():
    plugin = json.loads((REPO / ".claude-plugin" / "plugin.json").read_text())
    marketplace = json.loads((REPO / ".claude-plugin" / "marketplace.json").read_text())
    assert plugin["name"] == "founder-pipeline"
    assert plugin["author"]["name"] == "Teshgotcode"
    assert marketplace["name"] == "founder-pipeline"
    assert marketplace["plugins"][0]["source"] == "./"


def test_stages_reference_matches_generator():
    from founder_pipeline.engine import playbook_markdown

    ref = REPO / "skills" / "founder-pipeline" / "references" / "stages.md"
    assert ref.exists(), "references/stages.md missing"
    assert ref.read_text() == playbook_markdown(), (
        "references/stages.md is stale; regenerate with `founder playbook --markdown`"
    )


def test_skill_is_concise():
    lines = [line for line in SKILL.read_text().splitlines()]
    assert len(lines) < 250, f"SKILL.md is {len(lines)} lines; keep it under 250"


def test_every_command_in_skill_exists_in_cli():
    tree = _command_tree()
    text = SKILL.read_text()
    assert COMMAND_RE.search(text), "SKILL.md mentions no commands"
    for m in COMMAND_RE.finditer(text):
        tokens = m.group(1).split()
        first, rest = tokens[0], tokens[1:]
        assert first in tree, f"unknown command in SKILL.md: founder {m.group(1)}"
        if rest and tree[first]:
            assert rest[0] in tree[first], (
                f"unknown subcommand in SKILL.md: founder {m.group(1)}"
            )
