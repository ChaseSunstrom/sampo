---
id: T-7634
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
group: steer-check rules failing at 6e5f75357
batched_in: T-8346
---
# The user's rule no longer holds: Standing rule for #1 Initiative: fm find stays the free first pass, and detecti…
## Raw request
> [steer-check e6ebe9ac@6e5f75357e39] fm genesis steer (T-2350): the user's rule `Standing rule for #1 Initiative: fm find stays the free first pass, and detecti…` has the check `python3 plugin/tests/run.py test_find`, and at commit 6e5f75357e39 it fails: exit 1: FAILED (1 classes: test_verifying.Independent). Fix what broke the rule; the rule stands until the user's own steer reverses it.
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
