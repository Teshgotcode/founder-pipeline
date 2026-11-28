---
name: founder-pipeline
description: Run the Founder's Playbook startup pipeline with the founder in chat. Use when the user wants to validate a startup idea, continue their founder pipeline, scope an MVP, set up launch ops, plan scale or delegation, says "argue against my idea", or asks about the founder playbook. The agent conducts the interview and challenge; the founder CLI validates gates and tracks state.
---

# founder-pipeline

Four stages (idea, mvp, launch, scale), each closed by a challenge that argues
against moving on. In this skill YOU are the pipeline's LLM: you run the
interviews and challenges in chat with the founder, write the artifacts, and
the `founder` CLI validates gates and tracks state in `state.json`.

## Setup

1. Check `founder --help` works. If not:
   `uv tool install git+https://github.com/Teshgotcode/founder-pipeline`
2. Find the workspace: run `founder status` (it resolves the nearest workspace
   by walking up from the cwd). If there is none, ask the founder for a startup
   name, then run `founder init <dir> --name "<name>"` and work inside that dir.

## The loop

1. `founder next --json` — the single next action: step, why, gate status.
2. `founder prompt <step>` — the step's prompt with the workspace's artifacts
   already injected.
3. Conduct the step IN CHAT with the founder:
   - one question at a time
   - never accept vague answers; press for concrete, specific facts
   - never invent the founder's answers or user-test results
4. Write the artifact to a file in the prompt's required output format.
5. `founder submit <step> <file>` — saves it to the canonical path and runs the
   step's gate. Exit 1 means the gate failed: the file is still saved, fix it
   with the founder and resubmit.
6. Report progress briefly after each step, then go to 1.

Steps you cannot do for the founder:

- User tests: help write the guide (`founder prompt idea.test_guide`), then log
  what the founder reports, one entry per tester:
  `founder idea log --who W --has-problem y|n --would-use y|n --notes "..."`
- The go/no-go verdict is the founder's call:
  `founder idea verdict yes|no --reason "..."`
- `founder advance` only after the stage's challenge has the founder's response
  to every counterargument.

## Challenge rule

Before every advance, and before anything else (pre-idea), argue genuinely
against the next step: the strongest counterarguments, kill criteria for each,
and the evidence that would change your mind. Use the stage's artifacts as
evidence. The founder writes each response; record their words verbatim after
each `**Response:**` in the artifact. Never write the founder's response
yourself.

## Coding hand-off

- `01-idea/PROTOTYPE_TASK.md` and `02-mvp/BUILD_TASK.md` are briefs for a
  coding agent. If you are a coding agent you may build the prototype
  yourself: the one core feature only, nothing else.
- `03-launch/specs/<slug>.md` must pass `founder launch check-spec <file>`
  before anyone builds it.

## Resume

Any new session starts with `founder status` and `founder next --json`, then
continues the loop.

## Stage reference

| Stage | Steps (in order) | Gate | Artifacts |
| --- | --- | --- | --- |
| pre-idea | pre-idea challenge | every counterargument answered | `00-challenge.md` |
| idea | idea.interview, idea.prototype, idea.test_guide, idea.log, idea.verdict, challenge, advance | problem concrete, one core feature, min testers confirmed, verdict yes | `01-idea/problem.md`, `prototype-spec.md`, `interview-guide.md`, `feedback-log.md`, `verdict.md`, `challenge.md` |
| mvp | mvp.scope, challenge, advance | every Does bullet traced to the problem | `02-mvp/scope.md` |
| launch | launch.cadence, launch.spec_template, launch.bug_triage, launch.weekly_metrics, challenge, advance | the four ops docs are real | `03-launch/shipping-cadence.md`, `spec-template.md`, `bug-triage.md`, `weekly-metrics.md` |
| scale | scale.map, scale.away_week, scale.delegation_plan, challenge, advance | every yes-row decision gets an owner or rule | `04-scale/decisions.md`, `away-week.md`, `delegation-plan.md` |
