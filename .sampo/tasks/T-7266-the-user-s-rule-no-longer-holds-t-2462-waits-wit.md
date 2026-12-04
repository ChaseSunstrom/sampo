---
id: T-7266
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T08:57:56Z
updated: 2026-11-30T06:19:34Z
asked: derived
done_in: T-8406
---
# The user's rule no longer holds: T-2462 waits with T-2441 until round 1 is done; the drive holds Foreman-filed i…
## Raw request
> [steer-check 078b04e3@78b719df9414] fm genesis steer (T-2350): the user's rule `T-2462 waits with T-2441 until round 1 is done; the drive holds Foreman-filed i…` has the check `python3 plugin/tests/run.py test_hooks`, and at commit 78b719df9414 it fails: exit 1: FAILED (3 classes: test_hooks.StartRefusedPlanVerbs.test_the_plan_file_and_log_verbs_on_the_lanes_t…. Fix what broke the rule; the rule stands until the user's own steer reverses it.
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
- 2026-11-29T23:27:38Z batched into T-8406
- 2026-11-30T06:19:34Z done in T-8406 (batch)
## Follow-ups captured
