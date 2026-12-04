---
id: T-7032
type: FIX
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/new.py, plugin/lib/sampo/foldcheck.py, plugin/lib/sampo/cli.py, plugin/tests/test_discovered_fold.py, plugin/tests/test_fold_check.py]
depends_on: []
source: discovered
created: 2026-11-27T00:25:00Z
updated: 2026-11-29T23:25:38Z
asked: derived
plan_verify: [python3 -m pytest -q plugin/tests/test_discovered_fold.py, python3 -m pytest -q plugin/tests/test_fold_check.py, python3 -m pytest -q plugin/tests/test_cli.py]
batched_in: T-8306
---
# sampo capture --new still folds the capture into a task that names the same file
## Raw request
> sampo capture --new still folds the capture into a task that names the same file
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] capture --new files its own task even when a planned task names the same file — verify with `python3 plugin/tests/run.py test_capture -k New`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Failing test, then honour --new before the scope join  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-27T00:25:00Z created
- 2026-11-27T12:29:20Z planning pass: scope plugin/lib/sampo/new.py, plugin/lib/sampo/foldcheck.py, plugin/lib/sampo/cli.py, plugin/tests/test_discovered_fold.py, plugin/tests/test_fold_check.py
- 2026-11-29T23:25:38Z batched into T-8306
## Follow-ups captured
