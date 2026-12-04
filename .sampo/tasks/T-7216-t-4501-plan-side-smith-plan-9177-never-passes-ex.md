---
id: T-7216
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-27T07:16:03Z
updated: 2026-12-03T18:01:34Z
asked: derived
dropped_as: mistake
---
# T-4501 plan side: smith._plan (~9177) never passes expect_change to…
## Raw request
> T-4501 plan side: smith._plan (~9177) never passes expect_change to keep_hold/_keep_begin, so the planned-change exemption T-6617 added is dead on the production path; add a plan field for tests expected to change and pass it
> (a follow-up captured on T-6617)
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
- 2026-11-27T07:16:03Z created
- 2026-12-03T18:01:34Z dropped: keep_hold at _plan start runs before any plan exists by design; the exemption is applied at each check run from run.plan (smith.py:2873-2875, _keep_expect(_expected_change(self.plan))); test_smith_keep_passing green (33 tests OK, expect_change cases at :147-172)
## Follow-ups captured
