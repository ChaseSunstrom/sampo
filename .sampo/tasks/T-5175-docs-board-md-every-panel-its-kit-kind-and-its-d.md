---
id: T-5175
type: FEATURE
tier: S
status: planned
priority: normal
scope: [docs/board.md, plugin/tests/test_board_docs.py]
depends_on: [T-5166, T-5167, T-5168, T-5169, T-5171, T-5173, T-5163]
source: user
created: 2026-11-19T06:11:25Z
updated: 2026-11-26T01:51:13Z
parent: T-4328
big_key: docs
big_sig: 6a012835
harness_plan: big
batched_in: T-6780
---
# docs/board.md: every panel, its kit kind and its data
## Raw request
> Child docs of T-4328 (The live page and the Board): docs/board.md: every panel, its kit kind and its data
## Interpretation
T-4328's Design, the interfaces this child touches:
- none names its files: read T-4328's Design
## Assumptions (confidence)
## Acceptance criteria
- [ ] docs/board.md has a row per boardkit panel (the feed panels and the boardspecs panels) naming its kit kind and the snapshot fields it pictures, and says how All mode, the Network view and the Forge look draw — verify with `python3 plugin/tests/run.py test_board_docs`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] rewrite the panel table from boardkit.panels; a test diffs the table against boardkit.panels on a fixture snapshot  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:11:25Z created
- 2026-11-19T06:18:54Z set depends_on=['T-5166', 'T-5167', 'T-5168', 'T-5169', 'T-5171', 'T-5173', 'T-5163']
- 2026-11-26T01:51:13Z batched into T-6780
## Follow-ups captured
