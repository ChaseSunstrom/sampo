---
id: T-5146
type: FEATURE
tier: S
status: planned
priority: normal
scope: [docs/hands.md, plugin/tests/test_hands_doc.py]
depends_on: [T-5132, T-5137, T-5145]
source: user
created: 2026-11-19T06:10:55Z
updated: 2026-11-26T01:50:14Z
parent: T-4316
big_key: h11
big_sig: 8d192101
harness_plan: big
batched_in: T-6666
---
# One page on hands: how any model calls cards and skills, routing and the cards gap
## Raw request
> Child h11 of T-4316 (Hands): One page on hands: how any model calls cards and skills, routing and the cards gap
## Interpretation
T-4316's Design, the interfaces this child touches:
- none names its files: read T-4316's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] docs/hands.md names each MCP card tool, sampo card call, gap and bench --held, sampo models tag and every models.PURPOSES entry, and the test fails when one of them is missing or a named verb is unknown to the CLI — verify with `python3 plugin/tests/run.py test_hands_doc`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test first reading the doc and the CLI parser  <- CURRENT
2. [ ] write docs/hands.md task-first, with examples that run
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:10:55Z created
- 2026-11-26T01:50:14Z batched into T-6666
## Follow-ups captured
