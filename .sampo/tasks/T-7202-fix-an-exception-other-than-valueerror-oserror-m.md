---
id: T-7202
type: FIX
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/louhi.py, plugin/tests/test_louhi_loop.py]
depends_on: []
source: discovered
created: 2026-11-27T06:39:58Z
updated: 2026-11-29T23:27:30Z
planned_by: run-plan
plan_verify: [python3 -m pytest -q plugin/tests/test_louhi_loop.py, python3 -m pytest -q plugin/tests/test_louhi_models.py]
inferred_deps: [T-3971]
inferred_why: T-3971: named in its request
batched_in: T-8399
---
# FIX: an exception other than ValueError/OSError/ModelError from louhi.exam_loop writes no uplift row (T-3971 review)
## Raw request
> FIX: an exception other than ValueError/OSError/ModelError from louhi.exam_loop writes no uplift row (T-3971 review)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a KeyError from exam_loop writes a skipped uplift row — verify with `python3 plugin/tests/run.py test_genesis`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Read louhi.exam_loop and find the except clauses that catch ValueError, OSError and ModelError, and the code that writes the skipped uplift row.  <- CURRENT
2. [ ] Add a test in test_genesis that makes exam_loop raise KeyError and asserts a skipped uplift row is written; run `python3 plugin/tests/run.py test_genesis` and confirm it fails.
3. [ ] Widen the handler so any other Exception also writes a skipped uplift row, keeping the existing ValueError/OSError/ModelError behaviour unchanged.
4. [ ] Re-run `python3 plugin/tests/run.py test_genesis` and confirm the new test and the existing tests pass.
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-27T06:39:58Z created
- 2026-11-27T14:14:05Z planning pass: wrote steps from one model call
- 2026-11-27T14:14:13Z planning pass: scope plugin/lib/sampo/louhi.py, plugin/tests/test_louhi_loop.py
- 2026-11-29T23:27:30Z batched into T-8399
## Follow-ups captured
