# Summary

What changed and why. Link the issue if there is one.

## Checklist

- [ ] `.venv/bin/pytest -q` passes (the full suite, including the drift tests)
- [ ] `examples/demo.sh` ends with `founder status` showing `(end) complete`
- [ ] If playbook steps or gates changed: `docs/playbook-map.md` updated, and
      `skills/founder-pipeline/references/stages.md` regenerated
      (`founder playbook --markdown`)
- [ ] If CLI output shown in the README changed: screenshots regenerated
      (`.venv/bin/python scripts/render_screenshots.py`)
- [ ] No AI-authorship trailers in the commit message; plain message
- [ ] No Anthropic/Claude logos or brand styling introduced; unofficial
      attribution kept where present
