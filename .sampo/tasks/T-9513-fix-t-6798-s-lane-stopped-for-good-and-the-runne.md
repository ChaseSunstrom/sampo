---
id: T-9513
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:45:08Z
updated: 2026-12-03T17:40:15Z
asked: derived
trigger: lane-stuck
trigger_key: bd08c265ea8c6b44
inferred_deps: [T-6798]
inferred_why: T-6798: named in its request
---
# FIX: T-6798's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-6798's lane stopped for good, and the runner won't resume it
> lane stuck: T-6798
> CONTEXT: lane ~/.claude/foreman.lanes/T-6798 at 874ba0a5182b holds its work. Its last reasons: - 2026-11-28T03:25:02Z blocked: Close refused: the linked tests test_site_sampo.Built.test_no_page_names_foreman_outside_the_kept_forms and test_site_sections.ProvingData.test_the_parity_rollup_rides_with_the_runs fail at the lane base 874ba0a51 with the two test-file edits reverted (not caused by this batch; main is older than base). Captured as T-7569. The eight date batch criteria pass (test_d…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-6798: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:45:08Z created
- 2026-12-03T17:40:15Z dropped: stale: T-6798 lane removed and task unblocked 2026-12-03T06:11 (planned again); the stuck condition is gone
## Follow-ups captured
