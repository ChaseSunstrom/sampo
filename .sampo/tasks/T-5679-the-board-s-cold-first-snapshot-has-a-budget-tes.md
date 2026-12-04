---
id: T-5679
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/live.py]
depends_on: []
source: user
created: 2026-11-22T06:08:46Z
updated: 2026-11-26T01:51:24Z
batched_in: T-6800
---
# The Board's cold first snapshot has a budget test (answers within 2 s with a cold stats…
## Raw request
> PERF: The Board's cold first snapshot has a budget test (answers within 2 s with a cold stats cache) @plugin/lib/sampo/live.py
> CONTEXT: (C55, saving 1) single flight and non-blocking cold stats are built (T-4071, live.py:62), growth and hook budgets are built (doctor.py:387-390, :206), idle priority exists for the session (cpu.py:16); no test pins a cold-start number for a surface, and there is no fixed-overhead-per-queue meter. Tier hint: S.
> DONE-WHEN: /api/state with an empty stats cache answers within the budget while the slow stats fill on a later snapshot :: python3 plugin/tests/run.py test_live -k cold_snapshot_budget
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
- 2026-11-22T06:08:46Z created
- 2026-11-26T01:51:24Z batched into T-6800
## Follow-ups captured
