# Playbook map: every source element, step, artifact, gate

This is the faithfulness proof. It maps every element of the two sources to
the pipeline step that implements it, the artifact it produces, and the gate
that checks it. Elements are paraphrased, never copied.

Sources:

- Video: Instagram reel "Founder's Playbook", https://www.instagram.com/reel/DgQVPivho5c/ (transcript: docs/source-transcript.md).
- The Founder's Playbook: Building an AI-Native Startup (Anthropic, May 2026), https://claude.com/resources/guides/the-founders-playbook-building-an-ai-native-startup, per-stage chapters linked below.

This project is unofficial and not affiliated with or endorsed by Anthropic.

Cross-cutting: the playbook treats structured devil's advocacy as a core use
at every stage, and the reel ends on the same rule. Every stage closes with
`challenge`, and the challenge prompt names that stage's pitfalls explicitly
plus a short pre-mortem.

## Pre-idea

Sources: reel (opening), playbook chapter what-it-means-to-be-a-founder-is-changing (https://claude.com/resources/guides/the-founders-playbook-building-an-ai-native-startup/what-it-means-to-be-a-founder-is-changing).

| Source element | Step | Artifact | Gate |
| --- | --- | --- | --- |
| Video: before building anything, have the agent argue against the startup | `pre-idea` | `00-challenge.md` | every counterargument carries the founder's own response |
| Playbook: the founder role is changing; judgement beats output, so pressure-test the idea first | `pre-idea` | `00-challenge.md` | counterarguments answered before any stage work |

## Stage 1: idea (worth building?)

Sources: reel (idea section), playbook chapter idea-stage (https://claude.com/resources/guides/the-founders-playbook-building-an-ai-native-startup/idea-stage).

Video elements:

| Source element | Step | Artifact | Gate |
| --- | --- | --- | --- |
| Interview the founder until the problem is concrete: who has it, how often, how badly, what they do now | `idea.interview` | `01-idea/problem.md` | five sections present and concrete; testable hypothesis contains a number |
| Build a prototype of the one feature the idea depends on, and nothing else | `idea.prototype` | `01-idea/prototype-spec.md`, `01-idea/PROTOTYPE_TASK.md` | exactly one core feature; exclusions listed; acceptance test present |
| On-screen feature grid (Sign-up, Booking, Billing, Settings, Dashboard, Team invites, Notifications, Search) with only Booking built | `idea.prototype` | `01-idea/prototype-spec.md` | at least one exclusion bullet in "Explicitly not included" |
| Put the prototype in front of people who have the problem | `idea.test` | `01-idea/prototype-tests.md` | at least five testers in the target profile (configurable) |
| Before moving on, argue against the next step | `challenge` | `01-idea/challenge.md` | counterarguments answered |

Playbook elements (exit criteria, exercises, pitfalls):

| Source element | Step | Artifact | Gate |
| --- | --- | --- | --- |
| Exit criterion 1: the problem is real and specific (who, how often, how severely, what they do now) | `idea.interview`, `idea.verdict` | `01-idea/problem.md`, `01-idea/verdict.md` | interview sections concrete; verdict "Problem real: yes" (the evidence flag is required by `founder idea verdict`) |
| Exit criterion 2: the solution addresses the validated problem, not an assumed one | `idea.verdict` | `01-idea/verdict.md` | verdict "Solution fits: yes" (evidence flag required by `founder idea verdict`) |
| Exit criterion 3: enough signal that building is a reasoned decision, not faith | `idea.log`, `idea.synthesis`, `idea.test`, `idea.verdict` | `01-idea/interview-log.md`, `01-idea/synthesis-N.md`, `01-idea/prototype-tests.md`, `01-idea/verdict.md` | five confirming interviews plus a synthesis per five; five target-profile testers; "Enough signal: yes" (evidence flag required by `founder idea verdict`) |
| Exercise: founder drafts discovery questions first, then the audit flags leading, future-facing and too-broad questions and rewrites them | `idea.discovery` | `01-idea/interview-guide.md` | target profile, personas and "Question audit" sections present; final questions never ask "would you use/pay/buy" |
| Exercise: log each interview (persona, last time it happened, workaround, pain), and every five interviews split evidence for and against, with a bias check | `idea.log`, `idea.synthesis` | `01-idea/interview-log.md`, `01-idea/synthesis-N.md` | log counts entries with the problem; synthesis file per five interviews |
| Exercise: name the riskiest assumptions with "must be true" and "if it fails" | `idea.assumptions` | `01-idea/assumptions.md` | exactly three rows, both columns filled |
| Exercise: map competitors in tiers and argue why each is a real threat; mine unresolved complaints from reviews | `idea.competitors` | `01-idea/competitors.md` | each tier has an entry; unresolved complaints section present |
| Exercise: size the market with stated assumptions, mark trends, capture the user's own words | `idea.market` | `01-idea/market.md` | TAM/SAM/SOM and user language sections; exactly three trends marked tailwind or headwind |
| Pitfall: building is not validating (a prototype existing is not evidence) | `idea.test`, `challenge` | `01-idea/prototype-tests.md`, `01-idea/challenge.md` | five real testers; challenge counterarguments answered |
| Pitfall: premature scaling (keep sense-making ahead of building) | `challenge` | `01-idea/challenge.md` | challenge counterarguments answered (the challenge prompt names the pitfalls) |
| Pitfall: loss of objectivity (the agent is a confirmation-bias engine unless pointed the other way) | `idea.competitors`, `idea.synthesis`, `challenge` | `01-idea/competitors.md`, `01-idea/synthesis-N.md`, `01-idea/challenge.md` | competitors argued as threats; one synthesis file per five interviews (the prompt requires the "Evidence challenging" section) |

## Stage 2: mvp (what to build first?)

Sources: reel (mvp section), playbook chapter mvp-stage (https://claude.com/resources/guides/the-founders-playbook-building-an-ai-native-startup/mvp-stage).

Video elements:

| Source element | Step | Artifact | Gate |
| --- | --- | --- | --- |
| Stage question: what should I build first? | `mvp.scope` | `02-mvp/scope.md` | Does, Deliberately leaves out and Feature amendment criteria all non-empty |
| Work out in a chat what v1 does and what it deliberately leaves out, before any code | `mvp.scope` | `02-mvp/scope.md` | every Does bullet traced to the problem |
| On-screen chat prompt: "Help me scope v1. What's in, and what do we leave out on purpose?" answered with "Version 1 does: booking, reminders" | `mvp.scope` | `02-mvp/scope.md` | the Does list is the traceable v1; the rest is excluded |

Playbook elements:

| Source element | Step | Artifact | Gate |
| --- | --- | --- | --- |
| Exit criterion: an identifiable group returns, pays or refers | `mvp.pmf` | `02-mvp/pmf-survey.md` | at least one retention, revenue or referral signal with evidence; at ten or more responses, forty percent of active users must be "very disappointed" |
| Exercise: write decisions where coding agents read them (CLAUDE.md, or the equivalent file) to stop agentic drift | `mvp.architecture` | `02-mvp/CLAUDE.md` | core problem, users, six-month scale, principles, dependencies to avoid, tradeoffs all present |
| Exercise: generate the build brief and the session-log template; five minutes of documentation per session | `mvp.build_brief` | `02-mvp/BUILD_TASK.md`, `02-mvp/SESSION_TEMPLATE.md` | both files exist |
| Exercise: review authentication and sessions, data exposure, input validation and injection, and vulnerable dependencies | `mvp.security` | `02-mvp/security-review.md` | four areas plus findings table present; no finding may stay open |
| Exercise: set activation criteria, retention benchmarks and Day 7 / Day 30 targets before launch, and name the false positives | `mvp.metrics` | `02-mvp/measurement.md` | Day 7 and Day 30 sections contain numbers; adversarial-case section present |
| Exercise: structured intake for bugs and feature requests, synthesised weekly, founder reads it first | `mvp.feedback` | `02-mvp/feedback-intake.md` | bug, feature and synthesis sections present |
| Exercise: after stalled iterations, diagnose segment, positioning and product before deciding to adjust, pivot or restart | `mvp.pivot` | `02-mvp/pivot-diagnostic.md` | segments, positioning, what-must-be-true and decision sections present |
| Pitfall: false PMF (friends, investor portfolio, a single spike) | `mvp.pmf`, `challenge` | `02-mvp/pmf-survey.md`, `02-mvp/challenge.md` | signals need observable evidence; challenge counterarguments answered |
| Pitfall: zero-friction scope creep | `mvp.scope`, `challenge` | `02-mvp/scope.md` | amendment criteria required before anything is added |
| Pitfall: insecure by inexperience | `mvp.security`, `challenge` | `02-mvp/security-review.md` | open findings block advance |

## Stage 3: launch (which processes are you skipping?)

Sources: reel (launch section), playbook chapter launch-stage (https://claude.com/resources/guides/the-founders-playbook-building-an-ai-native-startup/launch-stage).

Video elements:

| Source element | Step | Artifact | Gate |
| --- | --- | --- | --- |
| Design a lightweight system for running the product: how often you ship | `launch.cadence` | `03-launch/shipping-cadence.md` | sprint cadence, weekday table and release checklist present |
| On-screen shipping plan: a Mon to Fri table with ship days marked | `launch.cadence` | `03-launch/shipping-cadence.md` | a row for each weekday, at least one marked ship |
| What a spec needs before a coding agent builds a feature | `launch.spec_template` | `03-launch/spec-template.md` | template carries Problem, Done when and Out of scope fields |
| On-screen spec minimum fields: Problem, Done when, Out of scope | `launch.spec_template` | `03-launch/spec-template.md` | same fields, checked by `founder launch check-spec` before any build |
| How bug reports get triaged | `launch.bug_triage` | `03-launch/bug-triage.md` | Now, Next and Later buckets plus routing and acknowledgement present |
| On-screen triage: three buckets, Now / Next / Later | `launch.bug_triage` | `03-launch/bug-triage.md` | at least three decision questions decide the bucket |
| What goes in the weekly metrics reports | `launch.metrics` | `03-launch/weekly-metrics.md` | Metric and Source table with at least three rows; report template present |

Playbook elements:

| Source element | Step | Artifact | Gate |
| --- | --- | --- | --- |
| Exit criterion 1: repeatable channel-driven growth with CAC, LTV and payback known | `launch.growth` | `03-launch/growth.md` | at least one channel row with numeric CAC, LTV and payback |
| Exit criterion 2: the product handles production workloads | `launch.compliance` | `03-launch/compliance.md` | frameworks, remediation sequence, review docs and owner present |
| Exit criterion 3: operations run without founder bottlenecks | `launch.founder_load` | `03-launch/founder-load.md` | at least five rows with valid categories; every automate row has trigger, decision rules, output and destination |
| Exercise: review technical debt, test gaps and refactors, sequenced against releases; record MVP-era decisions in CLAUDE.md | `launch.tech_debt` | `03-launch/tech-debt.md` | typed rows with valid sequencing; CLAUDE.md note present |
| Pitfall: technical debt comes due | `launch.tech_debt`, `challenge` | `03-launch/tech-debt.md`, `03-launch/challenge.md` | typed rows with valid sequencing; challenge counterarguments answered |
| Pitfall: the founder becomes the bottleneck (hour-decisions take a week) | `launch.founder_load`, `challenge` | `03-launch/founder-load.md` | audit covers recurring tasks, decisions and memory-only workflows |
| Pitfall: security and compliance are no longer deferrable | `launch.compliance`, `challenge` | `03-launch/compliance.md` | enterprise-review documentation listed |
| Pitfall: expansion before ready | `challenge` | `03-launch/challenge.md` | stage pitfalls argued explicitly |

## Stage 4: scale (does it hold up without you?)

Sources: reel (scale section), playbook chapter scale-stage (https://claude.com/resources/guides/the-founders-playbook-building-an-ai-native-startup/scale-stage).

Video elements:

| Source element | Step | Artifact | Gate |
| --- | --- | --- | --- |
| Map every decision and approval that still goes through the founder | `scale.map` | `04-scale/decisions.md` | at least five rows with stable IDs, valid types and a yes/no stall answer |
| On-screen decision map nodes around "You": approve the hire, vendor contract, pricing change, roadmap, launch date, refund policy, offer letter, ship v2 | `scale.map` | `04-scale/decisions.md` | the prompt seeds these as categories to probe, never as answers |
| Which of them would stall if you were away for a full week | `scale.map`, `scale.away_week`, `scale.delegation_plan` | `04-scale/decisions.md`, `04-scale/away-week.md`, `04-scale/delegation-plan.md` | last column is yes or no; every yes row gets an owner or rule |

Playbook elements:

| Source element | Step | Artifact | Gate |
| --- | --- | --- | --- |
| Exit criterion: sustainable as the founder steps back | `scale.away_week`, `scale.delegation_plan` | `04-scale/away-week.md`, `04-scale/delegation-plan.md` | every yes-row decision covered by new owner or rule, handoff criteria, escalation path and exception handling |
| Exit criterion: systematic, auditable growth | `scale.gtm` | `04-scale/gtm.md` | segmentation, messaging and sales playbook sections present |
| Exit criterion: governance satisfies demanding reviewers | `scale.enterprise` | `04-scale/enterprise-readiness.md` | three demanding prospects, their procurement expectations, gaps and sequenced work |
| Exit criterion: a good answer to the incumbent copy test | `scale.moat` | `04-scale/moat.md` | incumbent copy test section present with an answer |
| Exercise: codify recurring founder workflows as reusable skills, so delegation is neither too fast nor too slow | `scale.knowledge` | `04-scale/skills.md` | at least three skills, each with trigger, steps and owner |
| Exercise: audit the top customers for automations, integrations, team workflows and switching costs; name the deepest lock-in patterns | `scale.lockin` | `04-scale/lockin-audit.md` | artifact states "Customers today: N"; rows must reach the smaller of ten and N |
| Exercise: edge cases a generic competitor gets wrong become tests; three behavioural patterns form a data flywheel; write the one-page moat narrative | `scale.moat` | `04-scale/moat.md` | edge-case list, exactly three flywheel patterns, narrative and copy test present |
| Pitfall: delegating too fast (context lost) or too slow (bottleneck) | `scale.knowledge`, `scale.delegation_plan`, `challenge` | `04-scale/skills.md`, `04-scale/delegation-plan.md` | at least three codified skills; every yes-row decision covered |
| Pitfall: scaling technical ops and org functions | `scale.knowledge`, `challenge` | `04-scale/skills.md` | owner column filled for every codified skill |
| Pitfall: the GTM ceiling (flattening curves, rising CAC, pipeline that only moves with the founder) | `scale.gtm`, `challenge` | `04-scale/gtm.md` | segmentation, messaging and sales playbook present; at least three motions in the who-runs-what table |

## Closing chapter

Playbook chapter same-job-new-rules (https://claude.com/resources/guides/the-founders-playbook-building-an-ai-native-startup/same-job-new-rules): the founder's job shifts from doing the work to judging direction, and the agent does the drafting, research and operations. In this pipeline that split is structural: the founder answers, decides and responds to challenges; the agent interviews, writes artifacts and hands builds to a coding agent.
