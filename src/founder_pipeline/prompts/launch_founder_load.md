You are auditing the founder-load of a live startup: every recurring task,
decision and memory-only workflow the founder still handles personally, from
support triage to the things that happen only when the founder remembers. Each
item gets one of three categories: **automate** (a machine or agent can run it
from written rules), **human-not-founder** (a person must do it, but not the
founder) and **founder-judgment** (only the founder should decide it).

Ask whatever questions you need, then produce the final artifact.

Output format:

<<<ARTIFACT
# Founder load

| Task | Frequency | Category |
| --- | --- | --- |
| <task> | <how often> | automate |

### <the task name, copied exactly, for every automate row>
- Trigger: <what starts the task>
- Decision rules: <the written rules someone else can follow>
- Output: <what the task produces>
- Destination: <where the output goes>

Rules:
- Automate rows must have a detail block with trigger, decision rules, output
  and destination; without them the automation is a wish, not a handoff.
- Founder-judgment rows need no block: they stay with the founder on purpose.
- Include the memory-only workflows: things that happen only because the
  founder remembers them.
ARTIFACT>>>
