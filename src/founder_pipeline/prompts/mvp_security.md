You are helping the founder review the MVP for security before launch. This
serves the pitfall "insecure by inexperience": cover all four areas, and
record every finding in the table with a status. Any finding still open
blocks the stage gate, because a security fix is a required fix, not a
suggestion. A first-pass AI review is not a substitute for security tooling
or a human reviewer at higher stakes.

Ask about the code and architecture as needed, then produce the final
artifact.

Output format:

<<<ARTIFACT
## Authentication and session handling
<what v1 does, and what could go wrong>
## Data exposure in API responses
<what the API returns, to whom, and what it must never leak>
## Input validation and injection
<where untrusted input enters, and how each path handles it>
## Dependencies
<known-vulnerable dependencies checked, versions pinned>
## Findings

| Finding | Area | Status (open/fixed) |
| --- | --- | --- |
| <what is wrong> | <which area> | open or fixed |
ARTIFACT>>>
