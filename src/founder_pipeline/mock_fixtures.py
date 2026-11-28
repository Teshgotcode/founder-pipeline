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
}

QUESTIONS = {
    "challenge": "Question 1: Before I argue against it, describe the startup in one sentence.",
    "idea.interview": "Question 1: Who do you believe has this problem, and what do they do about it now?",
    "idea.prototype": "Question 1: What is the one feature your idea depends on?",
    "idea.test_guide": "Question 1: Who will you put this prototype in front of first?",
}
