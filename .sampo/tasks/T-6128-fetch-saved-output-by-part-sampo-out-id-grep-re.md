---
id: T-6128
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-23T03:32:06Z
updated: 2026-11-23T03:39:59Z
asked: verbatim
batched_in: T-6149
---
# Fetch saved output by part. sampo out ID [--grep RE] [--lines A-B] [--around N] returns…
## Raw request
> FEATURE: Fetch saved output by part. sampo out ID [--grep RE] [--lines A-B] [--around N] returns only the needed part of a saved full output, and the compact note names this verb instead of a bare path the model then reads whole. It also works in sampo code and through Sampo's MCP server, so other agents get it too.
> CONTEXT: the user (2026-11-22): "I don't want to just integrate headroom, but remake its features in sampo if it would actually be useful… that's what I mean when I say decrease cost and token spend… genuinely groundbreaking ideas". Measured over 48 h of this project's transcripts by scratchpad tokmeasure.py. Cost is in input-token equivalents: cache read 0.1, cache write 1.25 (5 m) or 2 (1 h), output 5.
> DONE-WHEN: sampo out returns grep hits with context and a line range from a saved output, and the compact note names the verb :: python3 plugin/tests/run.py test_compact -k OutFetch
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-23T03:32:06Z created
- 2026-11-23T03:39:59Z batched into T-6149
## Follow-ups captured
