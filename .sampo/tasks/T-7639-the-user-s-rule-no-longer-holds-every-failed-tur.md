---
id: T-7639
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-28T08:51:46Z
updated: 2026-11-29T23:26:25Z
asked: derived
group: steer-check rules failing at 6e5f75357
batched_in: T-8346
---
# The user's rule no longer holds: Every failed turn and command across all projects' transcripts becomes Sampo in…
## Raw request
> [steer-check 565e7d66@6e5f75357e39] fm genesis steer (T-2350): the user's rule `Every failed turn and command across all projects' transcripts becomes Sampo in…` has the check `python3 plugin/tests/run.py test_repeats`, and at commit 6e5f75357e39 it fails: exit 1: FAILED (1 classes: test_repeats.FailureTextIsDefanged). Fix what broke the rule; the rule stands until the user's own steer reverses it.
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
- 2026-11-29T23:26:25Z batched into T-8346
## Follow-ups captured
