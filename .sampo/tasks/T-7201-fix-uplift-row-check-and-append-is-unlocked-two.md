---
id: T-7201
type: FIX
tier: S
status: planned
priority: normal
scope: [plugin/lib/fmgenesis.py, plugin/tests/test_genesis.py]
depends_on: []
source: discovered
created: 2026-11-27T06:39:57Z
updated: 2026-11-29T23:27:30Z
planned_by: run-plan
plan_verify: [python3 -m pytest -q plugin/tests/test_genesis.py]
inferred_deps: [T-3971]
inferred_why: T-3971: named in its request
batched_in: T-8399
---
# FIX: uplift row check-and-append is unlocked; two concurrent fm genesis select N can each write a row (T-3971 review)
## Raw request
> FIX: uplift row check-and-append is unlocked; two concurrent fm genesis select N can each write a row (T-3971 review)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] uplift writes one row per generation under concurrent select — verify with `python3 plugin/tests/run.py test_genesis`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write a failing test in test_genesis with two concurrent select N calls for the same generation  <- CURRENT
2. [ ] Wrap the uplift row check-and-append in a lock held across both the check and the write
3. [ ] Key the lock per generation so unrelated generations do not serialize
4. [ ] Run python3 plugin/tests/run.py test_genesis and confirm it passes
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-27T06:39:57Z created
- 2026-11-27T14:13:44Z planning pass: wrote steps from one model call
- 2026-11-27T14:13:51Z planning pass: scope plugin/lib/fmgenesis.py, plugin/tests/test_genesis.py
- 2026-11-29T23:27:30Z batched into T-8399
## Follow-ups captured
