<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
    <img src="assets/banner-light.svg" alt="founder-pipeline: argue against your startup before you build it. Idea, MVP, Launch, Scale, with a gate between stages and a challenge loop." width="1280">
  </picture>
</p>

<h1 align="center">founder-pipeline</h1>

<p align="center">Argue against your startup before you build it.<br>
The Founder's Playbook as a command-line pipeline: four stages, artifact gates,
and a challenge that argues against you before every advance.</p>

<p align="center">
  <a href="https://github.com/Teshgotcode/founder-pipeline/actions/workflows/ci.yml"><img src="https://github.com/Teshgotcode/founder-pipeline/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <img src="https://img.shields.io/badge/license-MIT-blue" alt="MIT license">
  <img src="https://img.shields.io/badge/python-3.11%2B-blue" alt="Python 3.11+">
  <img src="https://img.shields.io/badge/version-0.2.0-blue" alt="version 0.2.0">
  <img src="https://img.shields.io/badge/Claude%20Code-plugin-6E6EF7" alt="Claude Code plugin">
  <img src="https://img.shields.io/badge/Hermes-skill-6E6EF7" alt="Hermes skill">
</p>

<p align="center">Unofficial · based on Anthropic's <a href="https://claude.com/resources/guides/the-founders-playbook-building-an-ai-native-startup">Founder's Playbook</a> and the <a href="https://www.instagram.com/reel/DgQVPivho5c/">accompanying video</a>. Not affiliated with or endorsed by Anthropic.</p>

---

## Why

An LLM asked "is my startup idea good?" will say yes. It is a confirmation-bias
engine, and a founder talking to one is talking to an agreement machine. This
pipeline points it the other way:

- **Every stage has something to prove.** Evidence lives in artifacts you keep:
  interview logs, prototype test results, a PMF survey, a decision map.
- **Gates refuse to advance without evidence.** `founder advance` runs the
  stage's checks and exits non-zero on the first miss. Vibes are not a gate.
- **The agent argues, you decide.** Before every advance the LLM writes its
  strongest counterarguments, and every one must carry your own recorded
  response. It never writes your answers for you.
- **It never invents your data.** The prompts conduct interviews one question
  at a time and forbid the agent from inventing your answers or user-test
  results. Five interviews means five entries you logged.

<p align="center">
  <img src="assets/status.svg" alt="founder status mid-pipeline: idea done, MVP current, gate table with passes and one failing challenge" width="720">
</p>

## Quickstart

### Claude Code plugin

```
/plugin marketplace add Teshgotcode/founder-pipeline
/plugin install founder-pipeline@founder-pipeline
```

Then: *"run the founder pipeline on my idea."* No API key needed: the agent is
the pipeline's LLM.

### Hermes and other agents

```bash
scripts/install-skill.sh     # symlinks skills/founder-pipeline into agent skill dirs
```

Any agent that reads `SKILL.md` works the same way: it conducts the interview
and challenge in chat, and the CLI validates gates and tracks state.

### CLI only

```bash
uv tool install git+https://github.com/Teshgotcode/founder-pipeline
founder init my-startup --name "Acme"
cd my-startup
founder next        # the single next action, always
```

The `mock` provider (the default after `init`) makes the whole pipeline run
offline with deterministic artifacts, no API key.

## How it works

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
    E2 --> D[Launch: shipping cadence, spec template,\nbug triage, weekly metrics, growth with CAC/LTV]
    D --> G3{gate: ops docs real,\nfounder-load audited}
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

With an agent driving, the loop is the same five moves, over and over:

1. `founder next --json` names the single next action, from `state.json` plus disk.
2. `founder prompt <step>` prints that step's prompt with the workspace's
   artifacts injected as context.
3. The agent conducts the step in chat with you, one question at a time.
4. `founder submit <step> <file>` saves the artifact to its canonical path.
5. The gate runs. On a fail the file is kept; fix it and resubmit.

Any new session starts with `founder status` and `founder next`, and resumes
from `state.json`.

## The four stages

| Stage | Question it answers | Exit criteria |
| --- | --- | --- |
| **Idea** | Is this worth building? | Problem real and specific · solution fits the validated problem · enough signal that building is a reasoned decision |
| **MVP** | What should I build first? | An identifiable group returns (retention), pays (revenue) or refers (referral) |
| **Launch** | Which processes have you been skipping? | Repeatable channel-driven growth with CAC, LTV and payback known · product handles production workloads · operations run without founder bottlenecks |
| **Scale** | Does the company hold up without you running it day to day? | Sustainable as the founder steps back · systematic, auditable growth · governance satisfies demanding reviewers · a good answer to the incumbent copy test |

Every stage also closes with a **challenge**: the LLM's strongest
counterarguments against what you just built, each of which must carry your
own response before `founder advance` passes.

**Idea** — required: `idea.interview`, `idea.discovery`, `idea.log`,
`idea.synthesis`, `idea.assumptions`, `idea.prototype`, `idea.test`,
`idea.verdict`, `challenge`. Optional: `idea.competitors`, `idea.market`.
Key artifacts: `01-idea/problem.md`, `interview-log.md`, `synthesis-N.md`,
`prototype-spec.md` + `PROTOTYPE_TASK.md`, `verdict.md`.

**MVP** — required: `mvp.scope`, `mvp.architecture`, `mvp.build_brief`,
`mvp.security`, `mvp.metrics`, `mvp.pmf`, `challenge`. Optional:
`mvp.feedback`, `mvp.pivot`. Key artifacts: `02-mvp/scope.md`, `CLAUDE.md`,
`BUILD_TASK.md`, `SESSION_TEMPLATE.md`, `security-review.md`,
`measurement.md`, `pmf-survey.md`.

**Launch** — all required: `launch.cadence`, `launch.spec_template`,
`launch.bug_triage`, `launch.metrics` (the four run together as
`founder launch ops`), `launch.founder_load`, `launch.tech_debt`,
`launch.compliance`, `launch.growth`, `challenge`. Key artifacts: the four
`03-launch` ops docs, `founder-load.md`, `tech-debt.md`, `compliance.md`,
`growth.md`.

**Scale** — required: `scale.map`, `scale.away_week`, `scale.delegation_plan`,
`scale.knowledge`, `challenge`. Optional: `scale.enterprise`, `scale.moat`,
`scale.lockin`, `scale.gtm`. Key artifacts: `04-scale/decisions.md`,
`away-week.md`, `delegation-plan.md`, `skills.md`.

[docs/playbook-map.md](docs/playbook-map.md) is the faithfulness proof: every
element of the two sources mapped to the step that implements it and the gate
that checks it, with a drift test that keeps step ids in sync with the code.

## What makes it different

- **Gates are code, not vibes.** Each gate is a declarative check in
  [playbook.py](src/founder_pipeline/playbook.py) evaluated by the engine:
  section presence, bullet counts, table shapes, log counts, verdict lines, a
  40% Sean Ellis threshold at ten or more responses. If it fails, you do not
  advance.
- **The challenge uses your own responses.** The agent argues; you answer every
  counterargument in your own words, recorded verbatim. An unanswered
  counterargument blocks the advance.
- **The video's templates, built in.** The Problem / Done when / Out of scope
  spec (enforced by `founder launch check-spec` before any build), the Now /
  Next / Later bug triage with real routing questions, the weekday shipping
  plan with a marked ship day, and the decision map plus the away-a-week test.
- **Hand-off files for coding agents.** `PROTOTYPE_TASK.md`,
  `CLAUDE.md`, `BUILD_TASK.md` and `SESSION_TEMPLATE.md` are written to be
  handed to Claude Code, Hermes, or you in an editor: scope cut to one feature,
  decisions recorded where the agent reads them, five minutes of session log
  per build.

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

<details>
<summary><strong>Command reference</strong></summary>

| Command | What it does | Artifact |
| --- | --- | --- |
| `founder init <dir> --name X` | Create a workspace | `founder.yaml`, `state.json`, stage folders |
| `founder next [--json]` | The single next action, from state plus disk | output only |
| `founder prompt <step>` (`--list`) | Print an agent-mode step's prompt with context injected | output only |
| `founder submit <step> <file\|->` | Save an agent-written artifact, run its gate, record it | the step's canonical artifact |
| `founder run <step>` | Run one playbook step on the LLM path | the step's artifacts |
| `founder skip <step> --reason "..."` | Record why an optional step is skipped | updates `state.json` |
| `founder playbook [stage]` | Stage goal, exit criteria, pitfalls, steps | output only |
| `founder challenge pre-idea --idea "..."` | Argues against building a startup at all | `00-challenge.md` |
| `founder idea interview` | Interview until the problem is concrete, ending in a numbered testable hypothesis | `01-idea/problem.md` |
| `founder run idea.competitors` | Argue each competitor tier wins; unresolved complaints from reviews | `01-idea/competitors.md` |
| `founder run idea.market` | TAM/SAM/SOM with pressure-tested assumptions, 3 trends, user language | `01-idea/market.md` |
| `founder run idea.discovery` | Founder drafts questions first, then the audit rewrites them into past-behaviour questions | `01-idea/interview-guide.md` |
| `founder idea log --who W --persona P --has-problem y --last-time S --workaround W --pain 1-5` | Append one problem-interview entry | appends to `01-idea/interview-log.md` |
| `founder run idea.synthesis` | Split the evidence supporting and challenging the hypothesis (after every 5 entries) | `01-idea/synthesis-N.md` |
| `founder run idea.assumptions` | Exactly 3 riskiest assumptions with must-be-true and if-it-fails | `01-idea/assumptions.md` |
| `founder idea prototype [--run-agent "<cmd>"]` | Cut the idea to one core feature | `01-idea/prototype-spec.md`, `01-idea/PROTOTYPE_TASK.md` |
| `founder idea test --who W --in-target-profile y --completed-core-task y --would-use y --quote Q` | Append one prototype-test entry | appends to `01-idea/prototype-tests.md` |
| `founder idea verdict --problem-real yes\|no --solution-fits yes\|no --enough-signal yes\|no --evidence E` | Record each exit criterion and the go/no-go call | `01-idea/verdict.md` |
| `founder mvp scope` | What v1 does and deliberately leaves out | `02-mvp/scope.md`, `02-mvp/BUILD_TASK.md` |
| `founder run mvp.architecture` | Decisions written where coding agents read them | `02-mvp/CLAUDE.md` |
| `founder mvp build-brief` | Regenerate the build brief and session-log template | `02-mvp/BUILD_TASK.md`, `02-mvp/SESSION_TEMPLATE.md` |
| `founder mvp session-log --built B --decisions D --assumptions A` | Append one coding-session entry | appends to `02-mvp/session-log.md` |
| `founder run mvp.security` | Four security areas reviewed, findings closed | `02-mvp/security-review.md` |
| `founder run mvp.metrics` | Activation, retention, Day 7 / Day 30 targets before launch | `02-mvp/measurement.md` |
| `founder mvp survey --who W --active y --answer very` | Append one Sean Ellis answer | appends to `02-mvp/pmf-survey.md` |
| `founder mvp signal --type retention --evidence E` | Record one PMF signal | appends to `02-mvp/pmf-survey.md` |
| `founder mvp pivot --decision adjust\|pivot\|back-to-idea` | Record the pivot decision; `back-to-idea` resets the stage | `state.json` history |
| `founder launch ops` | Design the operating system | the four `03-launch` docs |
| `founder launch spec <feature>` | Create a feature spec from the DoR template | `03-launch/specs/<slug>.md` |
| `founder launch check-spec <file>` | Validate every DoR item is filled | exit code only |
| `founder scale map` | Map every decision still going through the founder | `04-scale/decisions.md` |
| `founder scale away-test` | Simulate a week away; delegate every stall | `04-scale/away-week.md`, `04-scale/delegation-plan.md` |
| `founder challenge [stage]` | Strongest counterarguments; you respond to each | `<stage>/challenge.md` |
| `founder gate [stage]` | Run the stage's artifact gates | exit code + table |
| `founder advance` | Move on (gates pass + challenge answered) | updates `state.json` |
| `founder status` | Stage progress and current gate results | output only |

</details>

<details>
<summary><strong>Workspace artifact tree</strong></summary>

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
│   ├── CLAUDE.md             # architectural decisions where coding agents read them
│   ├── BUILD_TASK.md
│   ├── SESSION_TEMPLATE.md
│   ├── security-review.md
│   ├── measurement.md
│   ├── pmf-survey.md
│   └── challenge.md
├── 03-launch/
│   ├── shipping-cadence.md   # weekday table with a marked ship day, release checklist
│   ├── spec-template.md      # Problem / Done when / Out of scope
│   ├── bug-triage.md         # Now / Next / Later with routing questions
│   ├── weekly-metrics.md
│   ├── founder-load.md
│   ├── tech-debt.md
│   ├── compliance.md
│   ├── growth.md
│   ├── specs/<slug>.md
│   └── challenge.md
└── 04-scale/
    ├── decisions.md          # Decision | Frequency | Approver now | Stalls if away a week
    ├── away-week.md          # day by day, what stalls without you
    ├── delegation-plan.md
    ├── skills.md
    └── challenge.md
```

</details>

## FAQ

**Is this official?**
No. Unofficial. Not affiliated with or endorsed by Anthropic. It is a faithful
implementation of the public [Founder's Playbook guide](https://claude.com/resources/guides/the-founders-playbook-building-an-ai-native-startup)
and the [video](https://www.instagram.com/reel/DgQVPivho5c/), with the mapping
documented step by step in [docs/playbook-map.md](docs/playbook-map.md).

**Does it need an API key?**
Not in agent or skill mode: your agent is the LLM, and the CLI only validates
gates and tracks state. The standalone LLM path needs a key, or use the
keyless `mock` provider.

**Can I skip steps?**
Optional steps, yes: `founder skip <step> --reason "..."` records why, and
`founder next` stops offering it. Required steps cannot be skipped past: the
stage gate blocks `founder advance` until their evidence exists.

**Which language?**
English. The prompts, artifacts and gate checks are all English.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Issues and PRs welcome.

If this helps you ship something real, star the repo.

## License

[MIT](LICENSE)

## Credits

- The Founder's Playbook: Building an AI-Native Startup (Anthropic, May 2026)
- The Founder's Playbook video: <https://www.instagram.com/reel/DgQVPivho5c/>
  (transcript: [docs/source-transcript.md](docs/source-transcript.md))
- Built by [Teshgotcode](https://github.com/Teshgotcode)
