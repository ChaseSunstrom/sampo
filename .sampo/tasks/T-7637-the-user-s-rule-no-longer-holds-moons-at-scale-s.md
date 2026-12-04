---
id: T-7637
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-28T08:51:46Z
updated: 2026-11-30T06:19:34Z
asked: derived
group: steer-check rules failing at 6e5f75357
done_in: T-8406
---
# The user's rule no longer holds: Moons at scale (standing rule), now enforced: the write rules, the grid, the ch…
## Raw request
> [steer-check 6c13f48c@6e5f75357e39] fm genesis steer (T-2350): the user's rule `Moons at scale (standing rule), now enforced: the write rules, the grid, the ch…` has the check `python3 plugin/tests/run.py test_moons_scale`, and at commit 6e5f75357e39 it fails: exit 1: FAILED (1 classes: test_moons_scale.KeepGrow). Fix what broke the rule; the rule stands until the user's own steer reverses it.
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
- 2026-11-28T08:51:46Z created
- 2026-11-29T23:27:38Z batched into T-8406
- 2026-11-30T06:19:34Z done in T-8406 (batch)
## Follow-ups captured
