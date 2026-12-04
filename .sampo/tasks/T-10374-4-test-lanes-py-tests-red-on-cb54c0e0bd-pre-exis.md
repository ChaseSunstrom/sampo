---
id: T-10374
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-12-03T13:26:22Z
updated: 2026-12-03T17:52:54Z
asked: derived
---
# 4 test_lanes.py tests red on cb54c0e0bd (pre-existing, not from T-6675):…
## Raw request
> 4 test_lanes.py tests red on cb54c0e0bd (pre-existing, not from T-6675): test_a_lane_without_edit_is_not_bound_to_a_task_the_builder_did_not_read, RecoverAfterStop::test_a_lane_touched_after_the_return_or_whose_stamp_a_resume_cleared_is_left_alone, DerivedChangelog::test_a_refused_builder_report_gives_no_subject_line, DerivedChangelog::test_derived_changelog_refuses_a_subject_that_starts_with_none
> (a follow-up captured on T-6675)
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
- 2026-12-03T13:26:22Z created
- 2026-12-03T17:52:54Z dropped: stale: the four named test_lanes tests (without_edit_is_not_bound, touched_after_the_return, refused_builder_report, derived_changelog_refuses_subject) all pass on trunk foreman/build (4 passed)
## Follow-ups captured
