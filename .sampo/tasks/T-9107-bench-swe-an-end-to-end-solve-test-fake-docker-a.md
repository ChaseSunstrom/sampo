---
id: T-9107
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T22:30:56Z
updated: 2026-12-03T17:58:30Z
asked: derived
---
# bench_swe: an end-to-end solve test (fake docker and model through the whole grading…
## Raw request
> bench_swe: an end-to-end solve test (fake docker and model through the whole grading path) is missing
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
- 2026-11-30T22:30:56Z created
- 2026-12-03T17:58:30Z dropped: done on trunk: plugin/tests/test_bench_swe.py SweBench (fake docker FakeDocker + mocked model through bench_swe.run: test_a_fixed_instance_is_resolved_and_a_do_nothing_one_is_not line 113, test_both_harnesses_run_per_instance... line 199) covers the whole grading path
## Follow-ups captured
