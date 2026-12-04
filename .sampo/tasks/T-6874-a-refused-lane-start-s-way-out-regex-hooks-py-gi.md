---
id: T-6874
type: SECURITY
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-26T03:01:25Z
updated: 2026-12-03T06:37:28Z
asked: derived
changes_asked: a6358e1427a7538b9
changes_asked_at: 2026-11-26T03:05:19Z
changes_asked_tree: 9d741c7e7ce8
---
# A refused lane start's way-out regex (hooks.py, 'git merge --ff-only' / 'sampo lane…
## Raw request
> A refused lane start's way-out regex (hooks.py, 'git merge --ff-only' / 'sampo lane start') is prefix-anchored, so a chained command like 'sampo lane start X; <anything>' passes the refusal; anchor it to the whole command with no shell syntax, like T-6871's _plan_verb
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
- 2026-11-26T03:01:25Z created
- 2026-12-03T06:37:28Z dropped: done on trunk: hooks.py:5459 uses _plain_words (whole command, T-7053); test_lanes test_a_refused_start_stays_refused_for_a_chained_command passes (covers 'sampo lane start X; ...')
## Follow-ups captured
