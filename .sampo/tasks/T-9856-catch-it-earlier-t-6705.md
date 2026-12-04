---
id: T-9856
type: FEATURE
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-12-02T02:37:41Z
updated: 2026-12-03T17:59:45Z
asked: derived
---
# Catch it earlier (T-6705):…
## Raw request
> T-6705 (Batch: The Stop drive tells the session to run…; FIX: a paused machine makes sampo lane …; FIX: outside a git checkout …) wasn't caught before it shipped: SubagentInFlight.test_a_lone_builder_subagent_names_the_queued_task_too: red on the merged tip (found by the 11-29 intent audit) until the lone-builder rule and the test were made to agree (e0914805c4, 62cf90866d); the test now pins the rule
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
- 2026-12-02T02:37:41Z created
- 2026-12-03T17:59:45Z dropped: done on trunk: test_drive_wait_queue.SubagentInFlight.test_a_lone_builder_subagent_names_the_queued_task_too pins the lone-builder rule (plugin/tests/test_drive_wait_queue.py:132), 13 tests green alone
## Follow-ups captured
