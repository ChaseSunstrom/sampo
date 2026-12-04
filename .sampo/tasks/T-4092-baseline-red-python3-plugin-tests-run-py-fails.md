---
id: T-4092
type: FIX
tier: M
status: dropped
priority: urgent
scope: []
depends_on: []
source: baseline
created: 2026-11-09T16:19:09Z
updated: 2026-11-19T14:23:53Z
trigger: baseline
trigger_key: 21fc6d6e670caa3b
baseline: true
---
# Baseline red: `python3 plugin/tests/run.py` fails…
## Raw request
> Baseline red: `python3 plugin/tests/run.py` fails test_code.EndToEnd.test_a_green_verify_after_the_steps_edits_closes_the_step_and_the_prompts_say_so. Captured by sampo check: the gates are red, so fix this before new work (it may not be this task's doing).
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
- 2026-11-09T16:19:09Z created
- 2026-11-17T02:15:13Z 2026-11-17: test_code -k test_a_green_verify_after_the_steps_edits_closes_the_step passes on trunk 7a3f2ec47 (✓ exit 0, 10.4 s); already green, close as fixed by later work once the checkout is free
- 2026-11-19T14:23:53Z dropped: green now: python3 plugin/tests/run.py test_code.EndToEnd on trunk ed117ccbf, 2026-11-19 (5 green in the run cache, OK); the red was a 2026-11-10 baseline
## Follow-ups captured
