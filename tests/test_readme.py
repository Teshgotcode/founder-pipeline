"""README drift test: every `founder <cmd>` in README.md exists in the CLI.

Same contract as the SKILL.md drift test in test_skill.py.
"""

from founder_pipeline.cli import app
from test_skill import COMMAND_RE, _command_tree

from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
README = REPO / "README.md"


def test_every_command_in_readme_exists_in_cli():
    tree = _command_tree()
    text = README.read_text()
    matches = list(COMMAND_RE.finditer(text))
    assert matches, "README mentions no commands"
    for m in matches:
        tokens = m.group(1).split()
        first, rest = tokens[0], tokens[1:]
        assert first in tree, f"unknown command in README.md: founder {m.group(1)}"
        if rest and tree[first]:
            assert rest[0] in tree[first], (
                f"unknown subcommand in README.md: founder {m.group(1)}"
            )


def test_readme_assets_exist():
    for name in ("assets/banner-light.svg", "assets/banner-dark.svg",
                 "assets/status.svg", "assets/playbook.svg", "assets/next.svg"):
        assert (REPO / name).exists(), f"README asset missing: {name}"


def test_readme_links_resolve():
    """Every relative markdown link in README.md points at a file in the repo."""
    import re

    text = README.read_text()
    for m in re.finditer(r"\]\(([^)#]+?)(?:#[^)]*)?\)", text):
        target = m.group(1)
        if target.startswith(("http://", "https://", "mailto:")):
            continue
        assert (REPO / target).exists(), f"README links to missing file: {target}"
