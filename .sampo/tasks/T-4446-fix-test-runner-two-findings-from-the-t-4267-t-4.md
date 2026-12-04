---
id: T-4446
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-12T07:05:32Z
updated: 2026-11-28T12:13:29Z
done_in: T-6677
---
# FIX: test runner, two findings from the T-4267/T-4268 close review. (1) run.py's run…
## Raw request
> FIX: test runner, two findings from the T-4267/T-4268 close review. (1) run.py's run record computes ok as 'not failed and not cpu_red and bool(total or skip)', ignoring joined, while the exit code and OK line count joined classes: an all-joined green run exits 0 and leaves a red record. (2) a join's marker is keyed on the class and its input digest and matched by test count only (Joins.path, want = len(parts[c])): when names select different tests of one class with the same count, run B could take run A's green for a test it never ran; check whether names can select below class level with the cache on, and if so put the selected ids into the marker's identity (the cache record has the same shape: check it too). Also low: night's wait for a land does not re-run the usage and panic stops after waiting and has no shared budget per night; argv and selection are stored unredacted in the run record. DONE-WHEN: tests in test_run_record and test_run_join show an all-joined run records ok, and two runs selecting different tests of one class never join.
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
- 2026-11-12T07:05:32Z created
- 2026-11-26T01:50:20Z batched into T-6677
- 2026-11-28T12:13:29Z done in T-6677 (batch)
## Follow-ups captured
