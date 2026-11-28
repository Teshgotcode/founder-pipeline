"""Built-in mock artifacts and opening questions, keyed by step name.

Each fixture is a valid artifact for its step: it passes that step's gate.
"""

FIXTURES = {
    "challenge": (
        "### Counterargument 1\n"
        "You have not shown anyone wants this. Kill criteria: fewer than three of "
        "your testers describe the problem as painful. Evidence that would change "
        "my mind: testers describe the problem unprompted and ask when they can use it.\n"
        "### Counterargument 2\n"
        "An existing tool probably already covers your one core feature. Kill "
        "criteria: testers say they solve this inside something they already pay "
        "for. Evidence that would change my mind: testers describe workarounds they hate."
    ),
    "idea.interview": (
        "## Who has it\n"
        "Solo founders at small software agencies who hand-write client integrations.\n"
        "## How often\n"
        "Every new client project triggers the problem, roughly twice a month.\n"
        "## How badly\n"
        "Each integration eats a full unpaid day, and late delivery costs them goodwill.\n"
        "## What they do about it now\n"
        "They copy glue code from an old project and patch it until it works.\n"
        "## Testable hypothesis\n"
        "Solo founders at small software agencies lose 8+ unpaid hours per client "
        "integration because no tool turns an API doc into a draft integration."
    ),
    "idea.competitors": (
        "## Direct\n"
        "- DocStack sells API-doc-to-SDK generation to enterprises: they could add a "
        "solo tier tomorrow, which is why this is a real threat.\n"
        "## Indirect\n"
        "- Copy-paste from a previous project costs nothing, so the substitute is the "
        "founder's own habit; a real threat because it is free.\n"
        "## Potential acquirers\n"
        "- DocStack again: if the draft quality is good they would rather buy than build.\n"
        "## Adjacent\n"
        "- Freelance marketplaces one pivot away could bundle integration help with gigs.\n"
        "## Unresolved complaints\n"
        "G2 reviews of DocStack complain the output needs heavy rewrites for small APIs; "
        "the hypothesis addresses this by targeting solo-scale APIs the tool ignores."
    ),
    "idea.market": (
        "## TAM\n"
        "About 500k solo software contractors worldwide; assumes they all do client "
        "integrations, which is probably half true.\n"
        "## SAM\n"
        "About 50k English-speaking contractors who bill hourly and feel the pain weekly.\n"
        "## SOM\n"
        "About 500 in year one through two communities; assumes a 1% conversion.\n"
        "## Market state and buyers\n"
        "Expanding: more solo contractors every year. The buyer and the user are the "
        "same person, so there is no procurement to convince.\n"
        "## Trends\n"
        "- AI disclosure rules for client deliverables tighten over the next 2 years (headwind)\n"
        "- LLM document parsing keeps getting cheaper and better (tailwind)\n"
        "- More agencies shed staff to per-project contractors (tailwind)\n"
        "## User language\n"
        "\"I lose a whole day to plumbing every time a client hands me a Swagger file.\""
    ),
    "idea.discovery": (
        "## Target profile\n"
        "Solo founders and freelance developers at small software agencies, 0-5 people, "
        "senior enough to own client delivery themselves.\n"
        "## Personas\n"
        "- Priya: freelance backend developer, three retainer clients, does an "
        "integration roughly twice a month.\n"
        "## Founder's draft questions\n"
        "- Would you use a tool that turns API docs into draft integrations? (flagged: future-facing)\n"
        "- Draft 2: suggests hand-writing is a waste of time (leading)\n"
        "- Draft 3: asks generally how they handle integrations (too broad)\n"
        "## Interview questions\n"
        "\n"
        "### Priya\n"
        "- Tell me about the last time a client handed you a new API doc; what did you do next?\n"
        "- What did your most recent integration cost you in hours?\n"
        "## Question audit\n"
        "Question 1 is future-facing and socially desirable: people say yes to be "
        "nice. Rewritten: tell me about the last time a client handed you a new API "
        "doc; what did you do next, step by step?\n"
        "Question 2 is leading. Rewritten: what did that last integration cost you in "
        "hours, and how did that feel against the fixed fee?\n"
        "Question 3 is too broad. Rewritten: when you started your most recent "
        "integration, where did you copy the first code from?"
    ),
    "idea.synthesis": (
        "## Evidence supporting\n"
        "All five interviews described losing most of a day on a fresh integration; "
        "Priya quoted \"a whole day of plumbing\" unprompted.\n"
        "## Evidence challenging\n"
        "Two interviews said the copied glue code works well enough and they would "
        "not change habits for a tool that only half works.\n"
        "## Bias check\n"
        "Supporting is longer than challenging: is this the data, or what I wanted "
        "to find?"
    ),
    "idea.assumptions": (
        "## Riskiest assumptions\n"
        "\n"
        "| Assumption | Must be true | If it fails |\n"
        "| --- | --- | --- |\n"
        "| Pasted API docs are parseable enough to draft from | Most client docs describe endpoints in a regular shape | The prototype only handles the one demo doc and generalises never |\n"
        "| The draft saves the first half of the work | Reviewing a draft is faster than writing from scratch | Testers finish slower than hand-writing and drop off |\n"
        "| Solo contractors will adopt a paid single-purpose tool | They already pay for small tools that save hours | They stay on copy-paste because free beats faster |"
    ),
    "idea.prototype": (
        "## Core feature\n"
        "- A single screen that turns a pasted client API doc into a draft integration file.\n"
        "## Explicitly not included\n"
        "- No accounts, no marketplace, no dashboard beyond the single screen.\n"
        "## Acceptance test\n"
        "Paste a sample API doc and get a runnable draft file with no syntax errors."
    ),
    "mvp.scope": (
        "## Does\n"
        "- Paste a client API doc and get a draft integration file in one click "
        "(problem: integrations eat a full unpaid day per project).\n"
        "## Deliberately leaves out\n"
        "- Accounts, teams, and login: a single-user tool needs none of that.\n"
        "- Marketplace and integration directory: no evidence testers want it.\n"
        "## Feature amendment criteria\n"
        "- A feature is added only when three or more active users hit the same gap "
        "unprompted within one month and the gap traces to the problem statement.\n"
    ),
    "mvp.architecture": (
        "# CLAUDE.md\n\n"
        "AGENTS.md is the equivalent convention for other agents; this file uses the\n"
        "name the project's coding agents read.\n\n"
        "## Core problem\n"
        "Solo founders lose a full unpaid day to every client integration because no\n"
        "tool turns an API doc into a draft integration.\n"
        "## Users\n"
        "One developer at a time, pasting a doc and taking away a draft file.\n"
        "## Scale in six months\n"
        "A few hundred users, one request at a time; no queues, no team features.\n"
        "## Architectural principles\n"
        "- Stateless request handling: a paste is a single job.\n"
        "- Keep the parser and the renderer separate so each is testable.\n"
        "## Dependencies to avoid\n"
        "- Heavy document suites: they pull a runtime for one feature.\n"
        "## Accepted tradeoffs\n"
        "- No accounts: drafts are not stored server-side; persistence is the user's job.\n"
        "## Scope\n"
        "v1 scope lives in 02-mvp/scope.md; build nothing past it.\n"
    ),
    "mvp.security": (
        "## Authentication and session handling\n"
        "No accounts in v1, so nothing to authenticate. The one API endpoint is rate\n"
        "limited and unauthenticated by design.\n"
        "## Data exposure in API responses\n"
        "The API returns only the generated draft; error messages never echo user input.\n"
        "## Input validation and injection\n"
        "Pasted docs are treated as text, size-capped, and never rendered as HTML or\n"
        "executed.\n"
        "## Dependencies\n"
        "Dependencies are pinned; the lockfile was checked against known advisories.\n"
        "## Findings\n"
        "\n"
        "| Finding | Area | Status (open/fixed) |\n"
        "| --- | --- | --- |\n"
        "| Error handler echoed raw doc text | Input validation and injection | fixed |\n"
    ),
    "mvp.metrics": (
        "## Activation criteria\n"
        "A signup counts as activated when they paste a doc and download a draft.\n"
        "## Retention benchmarks\n"
        "A user is retained in a week when they run at least one new integration.\n"
        "## Day 7 target\n"
        "30% of activated users return by day 7.\n"
        "## Day 30 target\n"
        "15% of activated users return by day 30.\n"
        "## False positives\n"
        "- Signups without activation: they never pasted a doc.\n"
        "- Revenue without retention: an invoice from a user who never returns.\n"
        "- Enthusiasm without repeat use: praise in chat with no second session.\n"
        "## Adversarial case against our traction\n"
        "An integration is needed once per client, so returning users may just be\n"
        "agencies with more clients, not a habit; that is volume, not PMF.\n"
    ),
    "mvp.feedback": (
        "## Bug reports\n"
        "Every report collects: what they did, what they expected, what happened, and\n"
        "the doc that failed. Reports land in the tracker with the doc attached.\n"
        "## Feature requests\n"
        "Every request collects: who asked, how often they hit the gap, and what they\n"
        "do today instead.\n"
        "## Weekly synthesis\n"
        "Once a week the founder reads a digest: top bugs by frequency, requests\n"
        "grouped by theme, one quote per theme. The founder reviews it first;\n"
        "ambiguous feedback is interpreted by a human, never auto-triaged.\n"
    ),
    "mvp.pivot": (
        "## Segments\n"
        "Agencies with retainer clients respond and convert; one-off freelancers sign\n"
        "up once and never return.\n"
        "## Positioning or product\n"
        "The product does the job; the gap is positioning: it is pitched as a\n"
        "converter, not as a delivery-speed tool.\n"
        "## What must be true\n"
        "Retainer agencies must be a large enough share of signups and return weekly.\n"
        "That is realistic: they are already half of signups.\n"
        "## Decision\n"
        "adjust: the product works for retainer agencies, so fix positioning before\n"
        "changing anything else.\n"
    ),
    "launch.cadence": (
        "# Shipping cadence\n\n"
        "## Sprint cadence\n\n"
        "One-week sprints. Monday planning picks the one item from the MVP scope\n"
        "that moves the weekly metric. Work that does not ship in its week is cut\n"
        "or re-scoped at the next Monday planning, never carried silently.\n\n"
        "## Week plan\n\n"
        "| Day | Focus | Ship? |\n"
        "| --- | --- | --- |\n"
        "| Mon | Plan the sprint, pick the metric-moving item | no |\n"
        "| Tue | Build, risky changes behind a flag | no |\n"
        "| Wed | Build, no meetings | no |\n"
        "| Thu | Ship the sprint item to production | ship |\n"
        "| Fri | Ship bug fixes, review the release checklist | ship |\n\n"
        "## Release checklist\n\n"
        "- [ ] CI green and the change reviewed\n"
        "- [ ] Weekly metrics watched for a day after the ship\n"
    ),
    "launch.spec_template": (
        "# Spec template\n\n"
        "Copy this template with `founder launch spec <feature>` and fill every\n"
        "field before handing the spec to a coding agent. A spec is ready only\n"
        "when every field has real text; `<placeholders>` are not text.\n\n"
        "Problem: <which user pain this removes and where it came from>\n"
        "Done when: <the observable condition that makes this ready to ship>\n"
        "Out of scope: <what this feature deliberately does not do>\n"
        "In scope: <the exact behaviour to build>\n"
        "Acceptance test: <how we verify it works>\n"
    ),
    "launch.bug_triage": (
        "# Bug triage\n\n"
        "## Decision questions\n\n"
        "- Does the report lose user data, expose a security hole, or block every user from the core flow?\n"
        "- Is a core flow broken while a workaround still exists?\n"
        "- Can the user complete everything that actually matters today?\n\n"
        "## Now\n\n"
        "Data loss, security exposure, or every user blocked from the core flow.\n"
        "Whoever is closest drops everything; the fix lands within 24 hours.\n\n"
        "## Next\n\n"
        "A core flow is broken but a workaround exists. Fixed within three days\n"
        "by the owner named in routing.\n\n"
        "## Later\n\n"
        "Annoyances and polish where nothing that matters is blocked. Scheduled\n"
        "into a Friday fix batch or closed as wontfix within two weeks.\n\n"
        "## Routing\n\n"
        "The on-call owner triages every new report each morning against the\n"
        "decision questions and assigns the bucket.\n\n"
        "## Acknowledgement\n\n"
        "The reporter gets an answer the same day: the bucket, the owner, and the\n"
        "fix timeline. The reporter is told when the fix ships.\n"
    ),
    "launch.metrics": (
        "# Weekly metrics\n\n"
        "| Metric | Source |\n"
        "| --- | --- |\n"
        "| Activated signups | signup funnel query in the product db |\n"
        "| Weekly active users | analytics dashboard |\n"
        "| Bugs opened vs closed | issue tracker report |\n\n"
        "## Report template\n\n"
        "Week of <date>:\n"
        "- Activated signups: <n> (<change from last week>)\n"
        "- Weekly active users: <n> (<change>)\n"
        "- Bugs: <opened> opened / <closed> closed\n"
        "- Decision: what we change next week because of these numbers\n"
    ),
    "launch.founder_load": (
        "# Founder load\n\n"
        "| Task | Frequency | Category |\n"
        "| --- | --- | --- |\n"
        "| Support triage | Daily | automate |\n"
        "| Bug prioritization | Weekly | automate |\n"
        "| Sprint planning | Weekly | human-not-founder |\n"
        "| Pricing exceptions | Monthly | founder-judgment |\n"
        "| Weekly metrics report | Weekly | automate |\n\n"
        "### Support triage\n"
        "- Trigger: a new support message lands in the shared inbox\n"
        "- Decision rules: bugs to the tracker, questions get the docs link, refunds follow the standing policy\n"
        "- Output: a triaged ticket with a bucket\n"
        "- Destination: the issue tracker and a reply to the user\n\n"
        "### Bug prioritization\n"
        "- Trigger: Monday planning, or ten reports on one bug in a week\n"
        "- Decision rules: data loss and blocked users first, core flow next, polish last\n"
        "- Output: an ordered bug list\n"
        "- Destination: the sprint board\n\n"
        "### Weekly metrics report\n"
        "- Trigger: Friday 16:00\n"
        "- Decision rules: pull the three metrics, flag any drop over ten percent\n"
        "- Output: the filled weekly report\n"
        "- Destination: the shared drive and the founder's inbox\n"
    ),
    "launch.tech_debt": (
        "# Tech debt\n\n"
        "| Item | Type | Why it hurts | Sequencing |\n"
        "| --- | --- | --- | --- |\n"
        "| No timeout on the doc parser | weakness | a hung paste blocks every other request | fix-before-next-release |\n"
        "| No tests for the error paths | test gap | regressions reach users silently | parallel |\n"
        "| Parser and renderer tangled | refactor | every feature change breaks both | parallel |\n"
        "| Manual deploy script | refactor | deploys need the founder | accept |\n\n"
        "## CLAUDE.md note\n\n"
        "Record the MVP-era decisions from 02-mvp/CLAUDE.md verbatim in every agent\n"
        "context: stateless requests, drafts never stored, parser before renderer.\n"
        "Coding agents that reread them stop drifting.\n"
    ),
    "launch.compliance": (
        "# Compliance\n\n"
        "## Frameworks\n\n"
        "GDPR applies: we process EU users' pasted documents, so a DPA and a\n"
        "data-deletion flow are required. SOC 2 Type I is what the next ten\n"
        "prospects ask for, so it is the near-term framework. HIPAA: none, because\n"
        "we never touch health data.\n\n"
        "## Remediation sequence\n\n"
        "1. Data deletion on request within 30 days\n"
        "2. Signed DPA template\n"
        "3. SOC 2 Type I readiness: policies and access reviews\n\n"
        "## Documentation and controls\n\n"
        "An enterprise review asks for: security overview, subprocessor list,\n"
        "incident-response plan, uptime history, and the signed DPA. Keep each\n"
        "current in the shared drive.\n\n"
        "## Workstream owner\n\n"
        "The founding engineer owns the controls; the weekly ops review checks one\n"
        "item per week.\n"
    ),
    "launch.growth": (
        "# Growth channels\n\n"
        "| Channel | CAC | LTV | Payback |\n"
        "| --- | --- | --- | --- |\n"
        "| Founder posts in dev communities | $40 (estimate) | $310 (estimate) | 2 months (estimate) |\n"
        "| Sponsored newsletter slot | $120 measured | $310 | 3 months |\n\n"
        "Every channel needs all three numbers, even when the estimate is rough.\n"
        "The channel worth real hours is founder posts: lowest CAC, one-week\n"
        "payback, and it compounds.\n"
    ),
    "scale.map": (
        "# Decisions that still route through the founder\n\n"
        "| ID | Decision | Type | Frequency | Approver now | Stalls if away a week |\n"
        "| --- | --- | --- | --- | --- | --- |\n"
        "| D1 | Ship or hold a release to production | decision | Weekly | Founder | yes |\n"
        "| D2 | Refunds above 50 dollars | decision | Weekly | Founder | yes |\n"
        "| D3 | Copy changes on the landing page | workflow | Daily | Whoever noticed it | no |\n"
        "| D4 | Sending an offer letter | approval | Quarterly | Founder | yes |\n"
        "| D5 | Weekly metrics report | workflow | Weekly | Founder | no |\n"
    ),
    "scale.away_week": (
        "# Away week: day by day\n\n"
        "## Monday\n"
        "- D1: a release is ready but nobody holds the ship/hold call; the team waits.\n"
        "- D2: two refund requests above 50 dollars pile up in support.\n"
        "## Tuesday\n"
        "- D1: the release still sits; D5 (the metrics report) still goes out on time.\n"
        "## Wednesday\n"
        "- D2: support escalates: a customer wants a refund and no one may approve it.\n"
        "## Thursday\n"
        "- The team ships behind a flag to unblock themselves around D1.\n"
        "## Friday\n"
        "- D4: a candidate finishes onsite and the offer letter waits for the founder.\n"
        "## Weekend\n"
        "- Nothing new stalls; D3 landing-page copy and D5 reporting are already covered.\n"
    ),
    "scale.delegation_plan": (
        "# Delegation plan\n\n"
        "| ID | Decision | New owner or rule | Handoff criteria | Escalation path | Exception handling |\n"
        "| --- | --- | --- | --- | --- | --- |\n"
        "| D1 | Ship or hold a release to production | The on-call engineer ships anything that passes CI and review without a founder yes/no | CI green plus one reviewer approval | Anything destructive pages the founder | If CI is down for an hour, hold the release |\n"
        "| D2 | Refunds above 50 dollars | Support lead may refund up to 200 dollars on their own judgment | Account older than 30 days and a written request | Anything above 200 dollars escalates to the founder | Suspected fraud goes straight to the founder |\n"
        "| D4 | Sending an offer letter | The founder reviews every offer before it is sent | Scorecard completed by two interviewers | Founder reviews within 48 hours | Comp exceptions and counter-offers stay with the founder |\n"
    ),
    "scale.enterprise": (
        "# Enterprise readiness\n\n"
        "## Demanding prospects\n"
        "- A 200-person fintech: procurement expects SOC 2, a signed DPA and a 99.9% uptime SLA before any trial.\n"
        "- A hospital IT group: HIPAA controls and named support engineers, or the conversation ends.\n"
        "- A 500-seat agency chain: SSO, an audit log and priority support with a four-hour response.\n"
        "## Gaps\n"
        "No signed DPA, no uptime history, no SSO and no support SLAs; the fintech\n"
        "stalls at security review today.\n"
        "## Sequenced work\n"
        "1. Sign the DPA template and publish the subprocessor list\n"
        "2. Stand up a status page with uptime history\n"
        "3. SSO plus audit log\n"
        "4. Support SLAs with an on-call rotation\n"
    ),
    "scale.moat": (
        "# Moat\n\n"
        "## Edge cases a generic competitor gets wrong\n"
        "- Docs that describe auth flows before endpoints: a generic generator emits a draft that fails on first run; our parser handles the real client doc, and its regression test is the map of the moat.\n"
        "## Data flywheel\n"
        "- Which doc sections users edit most feeds section detection retraining\n"
        "- Which drafts are downloaded unedited ranks the templates by real acceptance\n"
        "- Which error messages trigger retry vs abandonment rewrites the top offenders each release\n"
        "## Moat narrative\n"
        "A well-resourced competitor can copy the parser in months, but not the\n"
        "thousand real client docs and their failure modes accumulated here; the\n"
        "test suite built from them is the map of the moat.\n"
        "## Incumbent copy test\n"
        "Users would stay: their saved correction patterns and integration history\n"
        "live here, and a copy ships none of the accumulated edge cases on day one.\n"
    ),
    "scale.lockin": (
        "# Lock-in audit\n\n"
        "Customers today: 10\n\n"
        "| Customer | Automations | Integrations | Team workflows | Switching cost |\n"
        "| --- | --- | --- | --- | --- |\n"
        "| Northwind Agency | 12 nightly draft jobs | Slack + Jira | two squads plan inside the app | 3 weeks of migration (estimate) |\n"
        "| Harbour Labs | nightly draft jobs | GitHub | review flow inside the app | 2 weeks (estimate) |\n"
        "| Kester & Co | 5 scheduled jobs | Slack | one squad | 2 weeks (estimate) |\n"
        "| Brightline | 8 nightly jobs | Jira + Linear | two squads | 4 weeks (estimate) |\n"
        "| Fjord Partners | 3 jobs | GitHub | solo | 1 week (estimate) |\n"
        "| Oswald Digital | 6 jobs | Slack + Notion | one squad | 2 weeks (estimate) |\n"
        "| Trellis AI | 10 nightly jobs | GitHub + Jira | two squads | 3 weeks (estimate) |\n"
        "| Meadow Works | 2 jobs | none | solo | 3 days (estimate) |\n"
        "| Quayside | 7 jobs | Linear | one squad | 2 weeks (estimate) |\n"
        "| Beacon Studio | 9 nightly jobs | Slack + GitHub | two squads | 3 weeks (estimate) |\n\n"
        "## Deepest lock-in patterns\n\n"
        "Nightly automation jobs and the shared sprint boards are the deepest:\n"
        "leaving means rebuilding schedules and retraining whole teams.\n"
    ),
    "scale.gtm": (
        "# Go-to-market\n\n"
        "## Segmentation\n\n"
        "Two segments carry the numbers: solo founders at software agencies (fast,\n"
        "self-serve) and small platform teams (slower, higher value). The\n"
        "positioning differs per segment.\n\n"
        "## Messaging\n\n"
        "Solo founders: stop losing a day to every client integration. Platform\n"
        "teams: from API doc to reviewable draft before the kickoff call.\n\n"
        "## Sales playbook\n\n"
        "Self-serve first; founder-assisted only for ten-plus seat teams. The\n"
        "playbook: demo on the prospect's own doc, then a two-week pilot with the\n"
        "draft acceptance metric.\n\n"
        "| Motion | Who or what runs it |\n"
        "| --- | --- |\n"
        "| Research and strategy | the founder, with agent-run competitor scans |\n"
        "| Recurring ops (outreach, follow-ups, reporting) | automation; the founder reviews exceptions |\n"
        "| Technical assets (demos, API docs) | the coding agent, refreshed from the parser repo |\n"
    ),
    "scale.knowledge": (
        "# Codified founder skills\n\n"
        "| Skill | Trigger | Steps | Owner |\n"
        "| --- | --- | --- | --- |\n"
        "| How I audit a client API doc | a prospect sends a doc | paste, run the audit checklist, note the three worst sections, send the summary | ops automation drafts, founder reviews |\n"
        "| How I write a launch post | every Thursday ship | pull the week's shipped items, draft in the house voice, cut to 150 words | agent drafts, founder approves |\n"
        "| How I triage a security report | any report tagged security | reproduce within a day, assess blast radius, patch or accept with a note | on-call engineer |\n"
    ),
}

QUESTIONS = {
    "challenge": "Question 1: Before I argue against it, describe the startup in one sentence.",
    "idea.interview": "Question 1: Who do you believe has this problem, and what do they do about it now?",
    "idea.competitors": "Question 1: Which existing tool would a customer reach for instead of yours?",
    "idea.market": "Question 1: How many people do you believe have this problem, and what is that number based on?",
    "idea.discovery": "Question 1: Draft the questions you would ask a target user; we will audit them together.",
    "idea.synthesis": "Question 1: Which interview surprised you the most, and why?",
    "idea.assumptions": "Question 1: What must be true for your solution to work at all?",
    "idea.prototype": "Question 1: What is the one feature your idea depends on?",
    "mvp.scope": "Question 1: Which single part of the problem hurt your testers most?",
    "mvp.architecture": "Question 1: What must every coding agent know before it touches this codebase?",
    "mvp.security": "Question 1: Where does untrusted input enter v1, and what happens to it?",
    "mvp.metrics": "Question 1: What single action proves a signup got value?",
    "mvp.feedback": "Question 1: Where do bug reports land today, and who reads them?",
    "mvp.pivot": "Question 1: Which iteration cycles produced no movement, and what did you try?",
    "launch.cadence": "Question 1: How many days a week can you realistically ship?",
    "launch.spec_template": "Question 1: What must be true before you let an agent build a feature?",
    "launch.bug_triage": "Question 1: Who fixes bugs when you are heads-down building?",
    "launch.metrics": "Question 1: What one number would tell you v1 is working?",
    "launch.founder_load": "Question 1: What did you personally do this week that someone or something else could have done?",
    "launch.tech_debt": "Question 1: Where does the codebase scare you before the next release?",
    "launch.compliance": "Question 1: What will your first enterprise buyer's security review ask for?",
    "launch.growth": "Question 1: Which channel brought your last ten users, and what did each cost you?",
    "scale.map": "Question 1: Which decisions this week did only you sign off on?",
    "scale.away_week": "Question 1: If you vanished Monday morning, what would break first?",
    "scale.delegation_plan": "Question 1: Who could own each of these instead of you?",
    "scale.enterprise": "Question 1: Which demanding prospect stalled longest in procurement?",
    "scale.moat": "Question 1: What does your product get right that a generic copy would get wrong first?",
    "scale.lockin": "Question 1: Which customer would hurt most to lose, and what would they have to rebuild?",
    "scale.gtm": "Question 1: Which segment actually converts, and who runs outreach when you are building?",
    "scale.knowledge": "Question 1: What do people ask you to explain again and again?",
}
