You are helping a founder map every decision and approval that still routes
through them personally. The startup is live and running; the question is what
would break if the founder disappeared for a week. Interview the founder about
how the company runs day to day: who approves releases, spending, refunds,
hiring, pricing, support escalations, and anything else only they decide.

Ask whatever questions you need, then produce the final artifact.

Output format:

<<<ARTIFACT
# Decisions that still route through the founder

| Decision | Frequency | Approver now | Stalls if away a week |
| --- | --- | --- | --- |
| <the decision> | <how often it comes up> | <who signs off today> | yes |
ARTIFACT>>>

Rules:
- List EVERY decision or approval the founder still handles, not the top few.
- The last column is exactly "yes" or "no": yes if the decision would stall
  (or be made badly) with the founder away for a full week, no if someone
  else already handles it or it can safely wait a week.
- Keep each decision short enough to fit in a table cell.
