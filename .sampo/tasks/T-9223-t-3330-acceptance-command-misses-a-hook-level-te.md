---
id: T-9223
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-12-01T04:13:21Z
updated: 2026-12-03T18:03:21Z
asked: derived
---
# T-3330 acceptance command misses a hook-level test: add test_fleet_focus to it and a…
## Raw request
> T-3330 acceptance command misses a hook-level test: add test_fleet_focus to it and a PreToolUse test for a cached hold (deny JSON, exit 2) (T-3330 review, intent)
> (a follow-up captured on T-3330)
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
- 2026-12-01T04:13:21Z created
- 2026-12-03T18:03:21Z dropped: done on trunk: test_fleet_focus.py:94-102 test_edits_are_refused_from_the_cache_once_the_claim_is_lost is the PreToolUse hook test (deny, returncode 2, stderr 'claimed by machine')
## Follow-ups captured
