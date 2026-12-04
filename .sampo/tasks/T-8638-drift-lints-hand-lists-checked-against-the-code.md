---
id: T-8638
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T06:04:50Z
updated: 2026-11-30T06:40:26Z
asked: verbatim
batched_in: T-8672
---
# Drift lints: hand lists checked against the code they mirror, builder contract text…
## Raw request
> FIX: Drift lints: hand lists checked against the code they mirror, builder contract text against the constant the pilot reads, and tests whose only path is a mock
>   REPO_SHAPE (core.py:8865) and LIVE_SCANS (train.py:7662) miss 73 whole-tree scanners, so 95 lane_train_red, 43 trunk_red_shape and 100 postmerge_inherited reds surfaced only after merge; fm-builder.md:80's WHY-NOT-CAUGHT wording drifted from the field the pilot parses; 28 tasks shipped tests whose only path to the behaviour was a mock.
>   Cause: the lists and the contract text are hand-kept with no check; no lint flags a test that asserts only on a mock it set up.
>   Fix: one lint module that derives the whole-tree scanner set from the tests (a class that walks the repo) and fails when REPO_SHAPE or LIVE_SCANS miss one; a check that every field the pilot parses appears verbatim in fm-builder.md and brief.md; a mock-only lint for new tests in a lane diff.
>   Overlaps: T-5796 T-6869 T-7403 T-8612.
> CONTEXT: The user asked on 2026-11-29: "And not just failures, but everything, why things took so long, weren't caught, or done quicker, and for cheaper, etc." Mined: the ledger since 2026-11-22 for time (where task hours go), cost (every recorded USD row), escapes (defects a later task found) and rework (repeat rounds, refusals, edits after start). Classes already covered by open tasks got data notes there; the items below are the classes no open task covers. Fix the class, not the instance.
> DONE-WHEN: removing a scanner from REPO_SHAPE, renaming a contract field, or adding a mock-only test each turns the lint red :: python3 plugin/tests/run.py test_shape test_contract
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
- 2026-11-30T06:04:50Z created
- 2026-11-30T06:40:26Z batched into T-8672
## Follow-ups captured
