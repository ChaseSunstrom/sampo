---
id: T-7638
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-28T08:51:46Z
updated: 2026-11-29T23:26:24Z
asked: derived
inferred_deps: [T-6607]
inferred_why: T-6607: named in its request
group: steer-check rules failing at 6e5f75357
batched_in: T-8346
---
# The user's rule no longer holds: Standing rules from batch T-6607: build on what exists and the genesis of genes…
## Raw request
> [steer-check b4ace46c@6e5f75357e39] fm genesis steer (T-2350): the user's rule `Standing rules from batch T-6607: build on what exists and the genesis of genes…` has the check `python3 plugin/tests/run.py test_standing_steers`, and at commit 6e5f75357e39 it fails: exit 1: run.py: no test matches test_standing_steers. Fix what broke the rule; the rule stands until the user's own steer reverses it.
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
- 2026-11-29T23:26:24Z batched into T-8346
## Follow-ups captured
