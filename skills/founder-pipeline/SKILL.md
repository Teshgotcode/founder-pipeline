---
name: founder-pipeline
description: Run the Founder's Playbook startup pipeline with the founder in chat. Use when the user wants to validate a startup idea, continue their founder pipeline, scope an MVP, set up launch ops, plan scale or delegation, says "argue against my idea", or asks about the founder playbook. The agent conducts the interview and challenge; the founder CLI validates gates and tracks state.
---

# founder-pipeline

Five stages (pre-idea, idea, mvp, launch, scale), each closed by a challenge
that argues against moving on. In this skill YOU are the pipeline's LLM: you
run the interviews and challenges in chat with the founder, write the
artifacts, and the `founder` CLI validates gates and tracks state in
`state.json`.

Surfaces: this works with any capable chat agent. Research and recurring ops
(market scans, competitor reviews, report drafts) go to automation the founder
reviews. Builds go to a separate coding agent. Make no claims about brands.

## Setup

1. Check `founder --help` works. If not:
   `uv tool install git+https://github.com/Teshgotcode/founder-pipeline`
2. Find the workspace: run `founder status` (it resolves the nearest workspace
   by walking up from the cwd). If there is none, ask the founder for a startup
   name, then run `founder init <dir> --name "<name>"` and work inside that dir.

## The map

`founder playbook` prints every stage's goal, exit question, exit criteria,
pitfalls and steps (required or optional, with source and artifact).
`founder playbook <stage>` narrows to one stage. The full per-stage table is
in `references/stages.md`; it is generated output of `founder playbook
--markdown`, so read it for the complete step list and never invent steps.

## The loop

1. `founder next --json` shows the single next action: step, why, gate status.
2. `founder prompt <step>` prints the step's prompt with the workspace's
   artifacts already injected.
3. Conduct the step IN CHAT with the founder:
   - one question at a time
   - never accept vague answers; press for concrete, specific facts
   - never invent the founder's answers or user-test results
4. Write the artifact to a file in the prompt's required output format.
5. `founder submit <step> <file>` saves it to the canonical path and runs the
   step's gate. Exit 1 means the gate failed: the file is still saved, fix it
   with the founder and resubmit.
6. Report progress briefly after each step, then go to 1.

Optional steps: `founder next --json` offers them in order and marks them
optional. Skip one only when the founder chooses to:
`founder skip <step> --reason "..."`. `founder advance` needs the required
steps and the challenge, never the optional ones.

## Founder-only commands

The founder records these; you prompt for the values but never invent them:

- Problem interviews: `founder idea log --who W --persona P --has-problem y|n --last-time S --workaround W --pain 1-5`
- Prototype tests (a prototype is a prop; the conversations are the evidence):
  `founder idea test --who W --in-target-profile y|n --completed-core-task y|n --would-use y|n --quote "..."`
- The go/no-go call is the founder's:
  `founder idea verdict --problem-real yes|no --solution-fits yes|no --enough-signal yes|no --evidence "..."`
- PMF survey: `founder mvp survey --who W --active y|n --answer very|somewhat|not`
- PMF signal: `founder mvp signal --type retention|revenue|referral --evidence "..."`
- Coding-session log: `founder mvp session-log --built X --decisions Y --assumptions Z`
- Pivot decision: `founder mvp pivot --decision adjust|pivot|back-to-idea`

## Thinking partner pointed the other way

You are the founder's thinking partner pointed the other way: hunt
disconfirming evidence. Before every advance, and before anything else
(pre-idea), argue genuinely against the next step: the strongest
counterarguments, kill criteria for each, and the evidence that would change
your mind. Use the stage's artifacts as evidence. The founder writes each
response; record their words verbatim after each `**Response:**` in the
artifact. Never write the founder's response yourself.

## Never fabricate

Never fabricate interviews, test results, survey answers, metrics, or the
founder's challenge responses. If the founder has no data, say so and log the
gap; an empty section that fails a gate is honest, an invented one is not.

## Coding hand-off

These files are briefs for a coding agent. If you are the coding agent, build
only what they scope.

- `01-idea/PROTOTYPE_TASK.md`: the one core feature the idea depends on, and
  nothing else.
- `02-mvp/CLAUDE.md`: the persistent context file coding agents read; keep it
  current as decisions land.
- `02-mvp/BUILD_TASK.md` and `02-mvp/SESSION_TEMPLATE.md`: regenerate with
  `founder mvp build-brief` after scope or CLAUDE.md changes.
- Specs in `03-launch/specs/` must pass `founder launch check-spec <file>`
  before anyone builds from them.

## Resume

Any new session starts with `founder status` and `founder next --json`, then
continues the loop.
