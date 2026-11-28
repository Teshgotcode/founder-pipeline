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
        "Ship to production every Tuesday and Thursday. Each ship is one feature "
        "or one bug batch, never both, and risky changes go out behind a flag. "
        "Monday is planning: pick the one item from the MVP scope that moves the "
        "weekly metric. Wednesday and Friday are build days with no meetings. "
        "Work that does not ship in its week is cut or re-scoped at the next "
        "Monday planning, never carried silently."
    ),
    "launch.spec_template": (
        "# Spec template\n\n"
        "An item is filled when it is marked `- [x]` and has text after its colon.\n\n"
        "## Definition of ready\n\n"
        "- [ ] Problem: which user pain this removes and where it came from\n"
        "- [ ] In scope: the exact behaviour to build\n"
        "- [ ] Out of scope: what this feature deliberately does not do\n"
        "- [ ] Acceptance test: how we verify it works\n"
        "- [ ] Rollback: how we undo it if it breaks\n"
    ),
    "launch.bug_triage": (
        "# Bug triage\n\n"
        "New bugs get a severity and an owner the day they are found.\n\n"
        "| Severity | Meaning | SLA |\n"
        "| --- | --- | --- |\n"
        "| S1 | Data loss or the product is unusable | Fix within 24 hours; owner drops everything |\n"
        "| S2 | Core flow broken, workaround exists | Fix within 3 days |\n"
        "| S3 | Annoyance, nobody blocked | Fix within 2 weeks or close as wontfix |\n\n"
        "The owner is named at Monday planning. The owner fixes the bug or "
        "reassigns it before the SLA expires."
    ),
    "launch.metrics": (
        "# Weekly metrics\n\n"
        "- Activations: signups who completed the core action.\n"
        "- Weekly active users.\n"
        "- Bugs opened and closed, by severity.\n\n"
        "## Report template\n\n"
        "Week of <date>:\n"
        "- Activations: <n> (<change from last week>)\n"
        "- WAU: <n> (<change>)\n"
        "- Bugs: <opened> opened / <closed> closed\n"
        "- Decision: what we change next week because of these numbers\n"
    ),
    "scale.map": (
        "# Decisions that still route through the founder\n\n"
        "| Decision | Frequency | Approver now | Stalls if away a week |\n"
        "| --- | --- | --- | --- |\n"
        "| Ship or hold a release to production | Weekly | Founder | yes |\n"
        "| Refunds above 50 dollars | Weekly | Founder | yes |\n"
        "| Copy changes on the landing page | Daily | Whoever noticed it | no |\n"
        "| Hiring a new teammate | Quarterly | Founder | no |\n"
    ),
    "scale.away_week": (
        "# Away week: day by day\n\n"
        "## Monday\n"
        "- A release is ready but nobody holds the yes/no call; the team waits.\n"
        "- Two refund requests above 50 dollars pile up in support.\n"
        "## Tuesday\n"
        "- The release still sits; the weekly metric report slips.\n"
        "## Wednesday\n"
        "- Support escalates: a customer wants a refund and no one may approve it.\n"
        "## Thursday\n"
        "- The team ships behind a flag to unblock themselves.\n"
        "## Friday\n"
        "- Weekly metrics go out late; decisions about next week wait.\n"
        "## Weekend\n"
        "- Nothing new stalls; landing-page copy and hiring are already covered.\n"
    ),
    "scale.delegation_plan": (
        "# Delegation plan\n\n"
        "| Decision | New owner or rule |\n"
        "| --- | --- |\n"
        "| Ship or hold a release to production | The on-call engineer ships anything that passes CI and review without a founder yes/no |\n"
        "| Refunds above 50 dollars | Support lead may refund up to 200 dollars on their own judgment |\n"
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
    "scale.map": "Question 1: Which decisions this week did only you sign off on?",
    "scale.away_week": "Question 1: If you vanished Monday morning, what would break first?",
    "scale.delegation_plan": "Question 1: Who could own each of these instead of you?",
}
