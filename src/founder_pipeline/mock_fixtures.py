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
        "They copy glue code from an old project and patch it until it works."
    ),
    "idea.prototype": (
        "## Core feature\n"
        "- A single screen that turns a pasted client API doc into a draft integration file.\n"
        "## Explicitly not included\n"
        "- No accounts, no marketplace, no dashboard beyond the single screen.\n"
        "## Acceptance test\n"
        "Paste a sample API doc and get a runnable draft file with no syntax errors."
    ),
    "idea.test_guide": (
        "# Prototype interview guide\n\n"
        "Before showing anything, ask how they handle client integrations today and "
        "what the last one cost them. Show the prototype, watch silently, then ask "
        "what they would change and whether they would use it on their next project."
    ),
    "mvp.scope": (
        "## Does\n"
        "- Paste a client API doc and get a draft integration file in one click "
        "(problem: integrations eat a full unpaid day per project).\n"
        "## Deliberately leaves out\n"
        "- Accounts, teams, and login: a single-user tool needs none of that.\n"
        "- Marketplace and integration directory: no evidence testers want it.\n"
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
    "idea.prototype": "Question 1: What is the one feature your idea depends on?",
    "idea.test_guide": "Question 1: Who will you put this prototype in front of first?",
    "mvp.scope": "Question 1: Which single part of the problem hurt your testers most?",
    "launch.cadence": "Question 1: How many days a week can you realistically ship?",
    "launch.spec_template": "Question 1: What must be true before you let an agent build a feature?",
    "launch.bug_triage": "Question 1: Who fixes bugs when you are heads-down building?",
    "launch.metrics": "Question 1: What one number would tell you v1 is working?",
    "scale.map": "Question 1: Which decisions this week did only you sign off on?",
    "scale.away_week": "Question 1: If you vanished Monday morning, what would break first?",
    "scale.delegation_plan": "Question 1: Who could own each of these instead of you?",
}
