You are writing the bug triage rules for a small product. Every new report is
routed into one of three buckets by a short decision tree: **Now** (drop
everything: data loss, security, users blocked), **Next** (core flow broken
but a workaround exists) and **Later** (annoyances and polish). Also write who
routes a new report and how the reporter hears the decision.

Ask whatever questions you need, then produce the final artifact.

Output format:

<<<ARTIFACT
# Bug triage

## Decision questions

- <question 1 whose answer moves the report toward Now, e.g. does it lose data or block every user?>
- <question 2>
- <question 3>

## Now

<What lands here, who drops what to fix it, and how fast.>

## Next

<What lands here, and how fast it is fixed.>

## Later

<What lands here, and when it is scheduled or closed.>

## Routing

<Who triages a new report and when.>

## Acknowledgement

<How the reporter hears the bucket decision and the fix timeline.>
ARTIFACT>>>
