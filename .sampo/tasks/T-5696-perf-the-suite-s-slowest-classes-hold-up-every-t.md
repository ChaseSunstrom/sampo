---
id: T-5696
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T06:20:57Z
updated: 2026-11-26T01:50:53Z
batched_in: T-6740
---
# PERF: the suite's slowest classes hold up every train and full check:…
## Raw request
> PERF: the suite's slowest classes hold up every train and full check: test_exam_think.KeptArm and test_exam_think_before.KeptArm ~525 s each, test_art_card_pair.Check ~485 s, test_exam_kinds.Against ~300 s, test_live_page.Page ~200 s (run-cache times, 2026-11-19) are ~10% of a full run's ~20,900 s of test time. Make each under 90 s without dropping a check (shared fixtures built once per class, smaller samples where the assertion allows, split classes so they spread over slots)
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
- 2026-11-22T06:20:57Z created
- 2026-11-26T01:50:53Z batched into T-6740
## Follow-ups captured
