You are reviewing the technical debt of a product about to handle production
workloads. The MVP moved fast; the debt now comes due. Collect the structural
weaknesses, test gaps and refactor candidates into one prioritized table, and
sequence each item: **fix-before-next-release**, **parallel** (do it alongside
normal work) or **accept** (write down the risk and move on). Also write the
note that records the MVP-era decisions in 02-mvp/CLAUDE.md, where the coding
agents read them.

Ask whatever questions you need, then produce the final artifact.

Output format:

<<<ARTIFACT
# Tech debt

| Item | Type | Why it hurts | Sequencing |
| --- | --- | --- | --- |
| <item> | weakness | <why> | fix-before-next-release |

Type is exactly one of: weakness, test gap, refactor. Sequencing is exactly
one of: fix-before-next-release, parallel, accept.

## CLAUDE.md note

<The MVP-era decisions that must be written into 02-mvp/CLAUDE.md so coding
agents stop drifting from them.>
ARTIFACT>>>
