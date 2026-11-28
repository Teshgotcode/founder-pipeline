---
name: Bug report
about: Something in the pipeline is broken or a gate misbehaves
labels: bug
---

**What happened?**
A clear description of the failure. If a gate failed when you expected it to
pass (or the reverse), include the gate name and message.

**How do we reproduce it?**
Steps from a fresh workspace, ideally:

```bash
founder init ws --name "Demo"
cd ws
founder ...   # the commands that trigger it
```

**What did you expect?**

**Environment**
- OS:
- Python version:
- How you run it: CLI / Claude Code plugin / agent skill
- Provider: anthropic / openai-compatible / mock
