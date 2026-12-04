---
id: T-7265
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T08:57:56Z
updated: 2026-11-30T20:38:49Z
asked: derived
done_in: T-8347
---
# The user's rule no longer holds: Standing rule: every capability Genesis builds must be called by a real session…
## Raw request
> [steer-check f52d7368@78b719df9414] fm genesis steer (T-2350): the user's rule `Standing rule: every capability Genesis builds must be called by a real session…` has the check `python3 plugin/tests/run.py test_genesis.GenesisCheck test_hooks.SessionStart`, and at commit 78b719df9414 it fails: exit 1: FAILED (1 classes: test_hooks.SessionStart.test_leads_given_a_room_are_cut_to_whole_rows_that_fit_i…. Fix what broke the rule; the rule stands until the user's own steer reverses it.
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
- 2026-11-27T08:57:56Z created
- 2026-11-29T23:26:26Z batched into T-8347
- 2026-11-30T20:38:49Z done in T-8347 (batch)
## Follow-ups captured
