---
id: T-7676
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-28T11:01:06Z
updated: 2026-11-29T23:26:50Z
asked: derived
deferred_from: T-7665
inferred_deps: [T-7665]
inferred_why: T-7665: named in its request
batched_in: T-8367
---
# Review findings left on T-7665 after its fix rounds
## Raw request
> The lane pilot accepted T-7665 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - edge: MEDIUM plugin/lib/sampo/lanes.py:9996 Each poll's project-lock wait in _pm_yield_store (lanes.py:9943, default LOCK_WAIT: 5 s from core.py:3982, up to 600 s for the CLI per cli.py:13926) runs after `spent` is summed (9996-9997) and is never counted, so with p.dir held by another process the wa
> - edge: LOW plugin/lib/sampo/lanes.py:9934 The stamp has no age, so a verify runner killed mid-wait (SIGKILL, OOM, machine restart) leaves pm_yield_spent near the limit in project meta; the next runner for the same pending unit, hours later, then yields only the remainder of one ship_life, and the 'ca
> - edge: LOW plugin/lib/sampo/train.py:3865 If _mark_phase_file cannot take the marker lock (30 s timeout, suppressed in _ship_run at train.py:3865-3866), phase_file stays None for the whole suite run, so _ship_in_suite (train.py:3699) reads the ship as not testing and the verify runs beside the suite:
> - intent: MEDIUM plugin/lib/sampo/lanes.py:10166 The request says the bound holds across passes, but _pm_pass's finally clears the yield stamp whenever a pass returns, even when no unit completed. So a verify that yielded 0.5 × ship_life and then hit a pass-ending return (the revert failing at lanes.p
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
- 2026-11-28T11:01:06Z created
- 2026-11-29T23:26:50Z batched into T-8367
## Follow-ups captured
