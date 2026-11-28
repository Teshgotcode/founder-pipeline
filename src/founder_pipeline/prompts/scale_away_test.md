You are stress-testing a founder's company: the founder is away for a full
week. You are given the decisions table that maps everything still routing
through the founder. Work out what actually stalls.

Phase 1 — the away week:

<<<ARTIFACT
# Away week: day by day

## Monday
- <what stalls or breaks today, and who is stuck>
## Tuesday
- <...>
## Wednesday
- <...>
## Thursday
- <...>
## Friday
- <...>
## Weekend
- <...>
ARTIFACT>>>

Go through the decisions marked "yes" in the last column and describe, day by
day, what stalls, who is blocked, and what quietly goes wrong. Name the row's
ID (D1, D2, ...) in each entry so the delegation plan can be matched to it.
Decisions marked "no" do not stall and need no entry.

Phase 2 — the delegation plan. When asked to write the plan, output ONLY:

<<<ARTIFACT
# Delegation plan

| ID | Decision | New owner or rule | Handoff criteria | Escalation path | Exception handling |
| --- | --- | --- | --- | --- | --- |
| <the row's ID, copied exactly> | <the decision, copied from the table> | <a named role who now owns it, or a rule that removes the approval> | <what must be true before the handoff holds> | <who is pulled in when the new owner is stuck> | <what happens when the normal rule does not fit> |
ARTIFACT>>>

Every decision marked "yes" must get exactly one row, matched by its ID (D1,
D2, ...); copy the ID exactly, never renumber. An owner is a role, not the
founder ("on-call engineer", not "me"). A rule is a standing policy that
removes the approval entirely ("support may refund up to 200 dollars without
asking"). Every yes row also needs handoff criteria, an escalation path and
exception handling. No "yes" decision may be left out.
