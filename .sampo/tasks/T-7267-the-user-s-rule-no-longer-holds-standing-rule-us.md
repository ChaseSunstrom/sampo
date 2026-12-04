---
id: T-7267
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
# The user's rule no longer holds: Standing rule (user steer 2026-10-31 #2): finish round 1 completely, in order: …
## Raw request
> [steer-check 48a3a31b@78b719df9414] fm genesis steer (T-2350): the user's rule `Standing rule (user steer 2026-10-31 #2): finish round 1 completely, in order: …` has the check `python3 plugin/tests/run.py test_core test_hooks test_loop`, and at commit 78b719df9414 it fails: exit 1: FAILED (3 classes: test_hooks.StartRefusedPlanVerbs.test_the_plan_file_and_log_verbs_on_the_lanes_t…. Fix what broke the rule; the rule stands until the user's own steer reverses it.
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
