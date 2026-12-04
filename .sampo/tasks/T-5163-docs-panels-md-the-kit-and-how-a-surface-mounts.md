---
id: T-5163
type: FEATURE
tier: M
status: planned
priority: normal
scope: [docs/panels.md, docs/board.md, plugin/tests/test_panel_docs.py]
depends_on: [T-5156, T-5161, T-5162]
source: user
created: 2026-11-19T06:11:12Z
updated: 2026-11-26T01:51:13Z
parent: T-4327
big_key: k12
big_sig: 9fef076b
harness_plan: big
batched_in: T-6780
---
# docs/panels.md: the kit and how a surface mounts it
## Raw request
> Child k12 of T-4327 (The panel kit): docs/panels.md: the kit and how a surface mounts it
## Interpretation
T-4327's Design, the interfaces this child touches:
- interface: docs/panels.md is the kit page: every registered kind with its brief and moves, every sampo panels action, the model, the two renderers, the motion subset, the feed map, the gate, the pins and the measure; docs/board.md The kit section points to it
## Assumptions (confidence)
## Acceptance criteria
- [ ] docs/panels.md names every registered kind with its brief and moves, every sampo panels action, the model, the empty state, the two renderers, the motion subset, the feed map, the gate, the pins and the measure, and docs/board.md The kit section points to it — verify with `python3 plugin/tests/run.py test_panel_docs`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing test reading the registry and the panels parser against docs/panels.md, then write the page and the pointer  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:11:12Z created
- 2026-11-26T01:51:13Z batched into T-6780
## Follow-ups captured
