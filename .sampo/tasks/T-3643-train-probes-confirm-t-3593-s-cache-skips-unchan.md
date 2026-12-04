---
id: T-3643
type: PERFORMANCE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/train.py, plugin/tests/test_train.py]
depends_on: []
source: discovered
created: 2026-11-07T11:00:11Z
updated: 2026-12-01T03:54:32Z
batched_in: T-9214
---
# Train probes: confirm T-3593's cache skips unchanged classes in probes (measure with…
## Raw request
> PERFORMANCE: train probes: confirm T-3593's cache skips unchanged classes in probes (measure with T-3596's phase minutes) and make the T-3531 green-evidence skip compare per-class coverage records instead of any base change to a linked file (0 'probe skipped' lines in 18 train logs)
## Interpretation
- Reading 1 (chosen): the train probes' green-evidence skip compares any base change to a linked file, so none of 18 train logs shows a probe skip. Compare per-class coverage records instead, so an unchanged class skips. T-3593's run cache is on trunk (579959fb5f), so this is the open part. - Reading 2 (ruled out): remove the skip. Ruled out: every class would run on every train.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a probe skips a class whose recorded files are unchanged — verify with `python3 plugin/tests/run.py test_train`
- [ ] a probe runs a class whose recorded file changed — verify with `python3 plugin/tests/run.py test_train`
## Non-goals
## Approach (options → choice → why)
- Option A (chosen, 75%): compare each class's coverage record with the base's; skip only when none of its recorded files changed (train.py ~1967 _base_shape_cached area). - Option B: keep the base-change comparison and widen the cache. Rejected: it does not explain the zero skips. - Option C: skip by class name. Rejected: wrong when a file moves. - use-what-exists: the runcover records from T-3593. - do-less: confirm the cache with the phase minutes and stop. Rejected: the zero-skip count stays.
## Risks and rollback
A class with no coverage record runs (the safe side). Rollback: restore the base comparison.
## Execution prompt
## Steps
1. [ ] Red first: in plugin/tests/test_train.py add a case with two classes, one changed and one unchanged, asserting only the unchanged one skips; it fails now because the base comparison skips neither.  <- CURRENT
2. [ ] In plugin/lib/sampo/train.py compare per-class coverage records in the green-evidence skip.
3. [ ] Run test_train and check the probe skip line appears for an unchanged class.
4. [ ] Close with `sampo task finish` and the lens 'edge: a class with no record still runs'.
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-07T11:00:11Z created
- 2026-12-01T03:52:16Z set scope=['plugin/lib/sampo/train.py', 'plugin/tests/test_train.py']
- 2026-12-01T03:54:32Z batched into T-9214
## Follow-ups captured
