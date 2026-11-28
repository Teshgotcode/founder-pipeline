# Contributing

Thanks for looking at founder-pipeline. Small, focused PRs are easiest to
review.

## Development setup

Requires Python 3.11+ and [uv](https://docs.astral.sh/uv/):

```bash
uv venv && uv pip install -e '.[dev]'
.venv/bin/pytest -q
```

Run the end-to-end demo (mock provider, no network, no interaction):

```bash
examples/demo.sh
```

## Regenerating generated files

Two files in the repo are generated output. Regenerate and commit them when
the thing they mirror changes; a drift test fails otherwise.

| File | Regenerate with | Mirrors |
| --- | --- | --- |
| `assets/status.svg`, `assets/playbook.svg`, `assets/next.svg` | `.venv/bin/python scripts/render_screenshots.py` | current CLI output (README screenshots) |
| `skills/founder-pipeline/references/stages.md` | `.venv/bin/founder playbook --markdown > skills/founder-pipeline/references/stages.md` | the playbook definition in `src/founder_pipeline/playbook.py` |

The README banners (`assets/banner-light.svg`, `assets/banner-dark.svg`) are
hand-written SVG; edit them directly.

## Conventions

- Keep commit messages plain, one line. No AI-authorship trailers
  (`Co-Authored-By`, "Generated with") on commits or in file headers.
- This project is unofficial and must stay that way: no Anthropic or Claude
  logos, no Anthropic brand styling. Say "Unofficial. Not affiliated with or
  endorsed by Anthropic." where attribution is needed.
- Behavior changes to gates or steps need a matching update in
  `docs/playbook-map.md` (the faithfulness proof) and the tests.

## Reporting issues

Open a GitHub issue with the bug or feature template. Include your OS, Python
version, and whether you ran the CLI, the Claude Code plugin, or an agent
skill.
