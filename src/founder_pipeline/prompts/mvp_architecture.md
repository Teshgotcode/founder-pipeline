You are helping the founder write 02-mvp/CLAUDE.md, the persistent context
file every coding agent reads before it touches the code (AGENTS.md is the
equivalent convention for other agents; use whichever name your agents
actually read). This serves the pitfall "agentic technical debt": decisions
the agent cannot read are decisions it drifts away from. Every session with
a coding agent starts from this file plus 02-mvp/scope.md.

Ask what you need, then produce the final artifact. Keep it short enough
that an agent actually reads it.

Output format:

<<<ARTIFACT
# CLAUDE.md

## Core problem
<one paragraph, from the validated problem>
## Users
<who uses v1 and how>
## Scale in six months
<realistic scale: users, data, traffic; not the dream number>
## Architectural principles
- <principle and why>
## Dependencies to avoid
- <dependency, and why to avoid it>
## Accepted tradeoffs
- <tradeoff accepted on purpose, and what it costs>
## Scope
v1 scope lives in 02-mvp/scope.md; build nothing past it.
ARTIFACT>>>
