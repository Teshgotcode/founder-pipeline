# founder-pipeline

The Founder's Playbook as a command-line pipeline: four stages, an artifact gate
at every stage, and a challenge that argues against you before you move on.

Based on the Founder's Playbook video:
<https://www.instagram.com/reel/DgQVPivho5c/>. The full source transcript is in
[docs/source-transcript.md](docs/source-transcript.md).

## The core idea

Building a startup is four stages: **idea, mvp, launch, scale**. Each stage has
something to prove before you move on, and every artifact is a file you keep.
At every step an LLM first argues *against* what you are about to do: against
building the startup at all, against the idea, against the MVP scope, against
your launch system, and against your delegation plan. You answer every
counterargument, then the stage gate checks the evidence is real. If a gate
fails, `founder advance` refuses.

```mermaid
flowchart TD
    A[founder challenge pre-idea] --> B[Idea: interview, one-feature prototype, 5 user tests, verdict]
    B --> G1{gate: problem concrete,\none core feature,\n5 confirmations + verdict yes}
    G1 -- pass --> C1[challenge: argue against the idea]
    C1 --> E1[founder advance]
    E1 --> C[MVP: what v1 does,\nwhat it leaves out]
    C --> G2{gate: every Does bullet\ntraced to the problem}
    G2 -- pass --> C2[challenge: argue against the scope]
    C2 --> E2[founder advance]
    E2 --> D[Launch: shipping cadence, spec template,\nbug triage, weekly metrics]
    D --> G3{gate: all four ops docs real}
    G3 -- pass --> C3[challenge: argue against the ops system]
    C3 --> E3[founder advance]
    E3 --> F[Scale: map every decision\nstill going through you]
    F --> AW[away-test: a week without you,\na delegation plan for every stall]
    AW --> G4{gate: every yes-row decision\ngets an owner or rule}
    G4 -- pass --> C4[challenge: argue against the plan]
    C4 --> E4[founder advance]
    E4 --> Z[complete]
    G1 -- fail --> B
    G2 -- fail --> C
    G3 -- fail --> D
    G4 -- fail --> F
```

## Install

Requires Python 3.11+. With [uv](https://docs.astral.sh/uv/):

```bash
git clone <this repo> && cd founder-pipeline
uv venv && uv pip install -e .
.venv/bin/founder --help
```

For development (tests included): `uv pip install -e '.[dev]'`, then
`.venv/bin/pytest -q`.

## Configuration

`founder init <dir> --name X` writes a `founder.yaml` in the workspace:

```yaml
name: my-startup
provider: anthropic        # anthropic | openai-compatible | mock
model: claude-sonnet-5-5
base_url:                  # full API prefix; set it for non-default endpoints
min_testers: 5
```

**Anthropic**: keys come from `ANTHROPIC_API_KEY` (a `.env` in the workspace or
cwd is loaded). `base_url` overrides `https://api.anthropic.com`.

**OpenAI-compatible** (OpenRouter example):

```yaml
provider: openai-compatible
model: openai/gpt-5.1
base_url: https://openrouter.ai/api/v1
```

Keys come from `OPENAI_API_KEY`.

**Mock** (`provider: mock`, the default after `init`): deterministic built-in
artifacts, so the whole pipeline runs offline. Or script your own replies:

```yaml
provider: mock
mock_responses:
  - "Question 1: Who has this problem?"
  - "<<<ARTIFACT\nDraft artifact\nARTIFACT>>>"
```

## Walkthrough

```bash
founder init my-startup --name "Acme"
cd my-startup

# before anything: the LLM argues against building a startup at all
founder challenge pre-idea --idea "A tool that turns client API docs into draft integrations"

# IDEA
founder idea interview      # 01-idea/problem.md incl. a testable hypothesis
founder run idea.competitors   # optional: argue the competitors win
founder run idea.market        # optional: TAM/SAM/SOM, trends, user language
founder run idea.discovery  # founder drafts questions, then the audit rewrites them
founder idea log --who "Priya" --persona "solo founder" --has-problem y \
  --last-time "..." --workaround "..." --pain 4   # after every 5: founder run idea.synthesis
founder run idea.assumptions   # exactly 3 riskiest assumptions
founder idea prototype      # 01-idea/prototype-spec.md + PROTOTYPE_TASK.md
founder idea test --who "Priya" --in-target-profile y --completed-core-task y \
  --would-use y --quote "..."                     # a prototype is a prop
founder idea verdict --problem-real yes --solution-fits yes --enough-signal yes \
  --evidence "5 of 5 interviews confirmed the pain"
founder challenge           # argues against the idea; you answer
founder advance             # gate must pass + every counterargument answered

# MVP
founder mvp scope           # 02-mvp/scope.md + BUILD_TASK.md
founder challenge && founder advance

# LAUNCH
founder launch ops          # the four 03-launch operating docs
founder launch spec "dark mode"          # 03-launch/specs/dark-mode.md from the template
founder launch check-spec 03-launch/specs/dark-mode.md   # exit 1 until every DoR item is filled
founder challenge && founder advance

# SCALE
founder scale map           # 04-scale/decisions.md: everything still going through you
founder scale away-test     # 04-scale/away-week.md + delegation-plan.md
founder challenge && founder advance

founder status              # (end) complete
```

Non-interactive (CI, coding agents): every LLM step takes
`--answers-file answers.yaml`, a YAML list with one answer per question.

`founder status` shows the stage table plus the current stage's gate results;
`founder gate [stage]` shows them on demand.

## Use as an agent skill

The pipeline runs without any LLM keys when an agent (Claude Code, Hermes, or
any agent that reads `SKILL.md`) is the LLM: the agent conducts the interview
and the challenge in chat with you, writes the artifacts, and the CLI only
validates gates and tracks state. A new session resumes from `state.json`.

**Claude Code plugin:**

```
/plugin marketplace add Teshgotcode/founder-pipeline
/plugin install founder-pipeline@founder-pipeline
```

**Hermes or manual install** (symlinks `skills/founder-pipeline` into the agent
skill dirs that exist, never overwriting a non-symlink):

```bash
scripts/install-skill.sh
```

**How the loop works:** `founder next --json` names the single next action,
`founder prompt <step>` prints that step's prompt with the workspace's
artifacts injected, the agent conducts the step in chat (one question at a
time, never inventing your answers or user-test results), writes the artifact,
and `founder submit <step> <file>` saves it to the canonical path and runs the
gate. On a gate fail the file is still saved; fix it with the agent and
resubmit. Any new session starts with `founder status` and `founder next`.

## Command reference

| Command | What it does | Artifact |
| --- | --- | --- |
| `founder init <dir> --name X` | Create a workspace | `founder.yaml`, `state.json`, stage folders |
| `founder next [--json]` | The single next action, from state plus disk | output only |
| `founder prompt <step>` (`--list`) | Print an agent-mode step's prompt with context injected | output only |
| `founder submit <step> <file\|->` | Save an agent-written artifact, run its gate, record it | the step's canonical artifact |
| `founder challenge pre-idea --idea "..."` | Argues against building a startup at all | `00-challenge.md` |
| `founder idea interview` | Interview until the problem is concrete, ending in a numbered testable hypothesis | `01-idea/problem.md` |
| `founder run idea.competitors` (optional) | Argue each competitor tier wins; unresolved complaints from reviews | `01-idea/competitors.md` |
| `founder run idea.market` (optional) | TAM/SAM/SOM with pressure-tested assumptions, 3 trends, user language | `01-idea/market.md` |
| `founder run idea.discovery` | Founder drafts questions first, then the audit rewrites them into past-behaviour questions | `01-idea/interview-guide.md` |
| `founder idea log --who W --persona P --has-problem y/n --last-time S --workaround W --pain 1-5` | Append one problem-interview entry | appends to `01-idea/interview-log.md` |
| `founder run idea.synthesis` | Split the evidence supporting and challenging the hypothesis (after every 5 entries) | `01-idea/synthesis-N.md` |
| `founder run idea.assumptions` | Exactly 3 riskiest assumptions with must-be-true and if-it-fails | `01-idea/assumptions.md` |
| `founder idea prototype [--run-agent "<cmd>"]` | Cut the idea to one core feature | `01-idea/prototype-spec.md`, `01-idea/PROTOTYPE_TASK.md` |
| `founder idea test --who W --in-target-profile y/n --completed-core-task y/n --would-use y/n --quote Q` | Append one prototype-test entry | appends to `01-idea/prototype-tests.md` |
| `founder idea verdict --problem-real yes\|no --solution-fits yes\|no --enough-signal yes\|no --evidence E` | Record each exit criterion and the go/no-go call | `01-idea/verdict.md` |
| `founder mvp scope` | What v1 does and deliberately leaves out | `02-mvp/scope.md`, `02-mvp/BUILD_TASK.md` |
| `founder launch ops` | Design the operating system | the four `03-launch` docs |
| `founder launch spec <feature>` | Create a feature spec from the DoR template | `03-launch/specs/<slug>.md` |
| `founder launch check-spec <file>` | Validate every DoR item is filled | exit code only |
| `founder scale map` | Map every decision still going through the founder | `04-scale/decisions.md` |
| `founder scale away-test` | Simulate a week away; delegate every stall | `04-scale/away-week.md`, `04-scale/delegation-plan.md` |
| `founder challenge [stage]` | Strongest counterarguments; you respond to each | `<stage>/challenge.md` |
| `founder gate [stage]` | Run the stage's artifact gates | exit code + table |
| `founder advance` | Move on (gates pass + challenge answered) | updates `state.json` |
| `founder status` | Stage progress and current gate results | output only |

## Artifacts

```
<workspace>/
├── founder.yaml
├── state.json
├── 00-challenge.md
├── 01-idea/
│   ├── problem.md            # who has it, how often, how badly, what they do now, testable hypothesis
│   ├── competitors.md        # optional: Direct/Indirect/Potential acquirers/Adjacent + complaints
│   ├── market.md             # optional: TAM/SAM/SOM, market state, trends, user language
│   ├── interview-guide.md    # target profile, personas, audited past-behaviour questions
│   ├── interview-log.md      # one entry per problem interview
│   ├── synthesis-N.md        # evidence supporting / challenging, one per 5 interviews
│   ├── assumptions.md        # exactly 3 riskiest assumptions
│   ├── prototype-spec.md     # one core feature, exclusions, acceptance test
│   ├── PROTOTYPE_TASK.md     # brief for a coding agent
│   ├── prototype-tests.md    # one entry per prototype tester
│   ├── verdict.md            # 3 exit criteria + evidence + go/no-go
│   └── challenge.md
├── 02-mvp/
│   ├── scope.md              # Does (each traced to the problem) / Deliberately leaves out
│   ├── BUILD_TASK.md
│   └── challenge.md
├── 03-launch/
│   ├── shipping-cadence.md
│   ├── spec-template.md      # definition-of-ready checklist
│   ├── bug-triage.md         # severity, owner, SLA
│   ├── weekly-metrics.md
│   ├── specs/<slug>.md
│   └── challenge.md
└── 04-scale/
    ├── decisions.md          # Decision | Frequency | Approver now | Stalls if away a week
    ├── away-week.md          # day by day, what stalls without you
    ├── delegation-plan.md    # Decision | New owner or rule
    └── challenge.md
```

## Hand-off to a coding agent

Three artifacts are written to be handed to a coding agent (Claude Code,
Hermes, or you in an editor):

- **`01-idea/PROTOTYPE_TASK.md`** — build exactly the one core feature, nothing
  else. `founder idea prototype --run-agent "<cmd>"` runs your command with
  `{brief}` replaced by the brief path, inside `01-idea/prototype/`.
- **`02-mvp/BUILD_TASK.md`** — the v1 scope as an in-scope / out-of-scope brief.
- **`03-launch/specs/<slug>.md`** — a feature spec whose definition-of-ready
  checklist must pass `founder launch check-spec` before anyone builds it.

`examples/demo.sh` runs the entire pipeline with the mock provider in a temp
directory, no network and no interaction, and prints `founder status` at the
end.
