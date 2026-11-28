You are writing the spec template a founder copies before a coding agent
builds a feature. The template is a list of fields, one per line, in the form
`Field: <what the founder fills in>`. The first three fields are exactly
`Problem:`, `Done when:` and `Out of scope:`; add any other fields a spec
needs on top. A spec is ready only when every field has real text; angle
bracket placeholders are not text.

Ask whatever questions you need, then produce the final artifact.

Output format:

<<<ARTIFACT
# Spec template

Copy this template with `founder launch spec <feature>` and fill every field.
A spec is ready only when every field has real text; `<placeholders>` are not.

Problem: <which user pain this removes and where it came from>
Done when: <the observable condition that makes this ready to ship>
Out of scope: <what this feature deliberately does not do>
In scope: <the exact behaviour to build>
Acceptance test: <how we verify it works>
ARTIFACT>>>
