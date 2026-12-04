---
id: T-8234
type: FIX
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]
depends_on: [T-8214]
source: discovered
created: 2026-11-29T21:29:06Z
updated: 2026-12-03T00:34:24Z
asked: derived
batched_in: T-8459
---
# FIX: serve._batch's direct-overlap hold compares the task's own scope with the running lanes' own files, not pair-widened footprints; tests for both paths (review of T-8214)
## Raw request
> FIX: serve._batch's direct-overlap hold compares the task's own scope with the running lanes' own files, not pair-widened footprints; tests for both paths (review of T-8214)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a passed task linked to a running lane only through a pair companion holds nothing, and the direct-overlap hold has a test a 'if clash:' mutant fails — verify with `python3 plugin/tests/run.py test_serve -k HoldCascade`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test first: running T-0001 on a.py; T-0002 [a.py,b.py]; T-0003 [b.py,a.py,e.py]; T-0004 [e.py] gives []; and with _pairs {p.py:[r.py]}, running r.py, T-0002 [p.py], T-0003 [p.py,v.py], T-0004 [v.py] gives [T-0004]  <- CURRENT
2. [ ] serve.py:928 (and siblings 933, 957 _head_hold): test _footprint(scope, {}, hubs) against a pairs-free index of the running lanes' own files; update the _batch docstring with the T-8214 rule
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T21:29:06Z created
- 2026-11-29T21:29:21Z set depends_on=['T-8214']
- 2026-11-29T23:28:39Z batched into T-8459
## Follow-ups captured
- [ ] FIX: FIX: run-task lock files never go away and a --task run's worker pool is per run, not shared (serve.py _queue_mark 2191, _run_lock 2155, _task_held 2219 momentary LOCK_SH vs _run_active EX) (f-e5896120 discovered)
- [ ] FIX: _plan_group head None: a scoped head skipped on the head path goes into skip without gapped, so _replan_due never frees it (serve.py run-long skip, pre-existing) (f-2cea979b discovered)
- [ ] FIX: a hand-over file restores gap times (serve.py gapped.update from hand) as monotonic values; across a reboot or a process that did not exec they mean another clock, so a gap can look over or held for hours (pre-existing, T-7148 code) (f-b669b27d discovered)
