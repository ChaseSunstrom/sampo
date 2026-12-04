---
id: T-4031
type: FIX
tier: S
status: dropped
priority: normal
scope: [plugin/tests/test_fast_equiv.py, plugin/lib/sampo/hooks.py, sampo-fast/, CHANGELOG.md]
depends_on: []
source: discovered
created: 2026-11-09T05:05:58Z
updated: 2026-11-09T10:08:03Z
inferred_deps: [T-3538, T-4013]
inferred_why: T-3538: named in its request; T-4013: named in its request
group: test gates under machine load
base: 44bd60fc50cf4587806680a536a7b61f3d382e3f
base_tree: 3a3c4efdca9388ee8960a4f9d22b460d21e22586
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-09T10:06:46Z
plan0_scope: [plugin/tests/test_fast_equiv.py, plugin/lib/sampo/hooks.py, sampo-fast/, CHANGELOG.md]
---
# FIX: test_fast_equiv.Reads.test_read_cases fails under parallel load and passes alone:…
## Raw request
> FIX: test_fast_equiv.Reads.test_read_cases fails under parallel load and passes alone: it failed T-4029's close (2026-11-09, linked tests at load ~25) and parked T-3538 and T-4013 in a land train the same day (blamed on their diffs), yet reran green by itself in 3.5 s; find what the Read cases race on (a fast-path timeout falling back, a shared cache, a load-scaled deadline) and make it deterministic, so a flake never parks a lane
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] test_fast_equiv.Reads.test_read_cases passes when its Python and sampo-fast runs are slowed by load: the trees they leave are compared on what they decide, not on timing — verify with `python3 plugin/tests/run.py test_fast_equiv`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] reproduce under load and name the differing file  <- CURRENT
2. [ ] red test, then make the comparison or the writer deterministic
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-09T05:05:58Z created
- 2026-11-09T10:06:11Z planned: it has criteria and steps
- 2026-11-09T10:06:12Z set status=planned, scope=['plugin/tests/test_fast_equiv.py', 'plugin/lib/sampo/hooks.py', 'sampo-fast/', 'CHANGELOG.md']
- 2026-11-09T10:06:14Z lane: ~/.claude/foreman.lanes/T-4031 on foreman/T-4031
- 2026-11-09T10:06:46Z focused
- 2026-11-09T10:06:46Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-09T10:07:58Z lane removed: ~/.claude/foreman.lanes/T-4031
- 2026-11-09T10:08:03Z dropped: already fixed by T-2969 (be7783290, on build since 2026-11-09 05:11 UTC): the CI diff was hooks.log.last's epoch, ...194362 vs ...194363, the two runs straddling a second under load; T-2969 normalizes that epoch; 12 parallel runs here all green, and no Reads failure in the land log since
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3629 [FIX M, done, 2 steps] Timing tests go red under load and cost merge trains their lanes:… — lesson: A planted slowdown for a ratio rule has to scale with what it …
- T-1730 [FIX M, done, 3 steps] Load-proof tests: hook-call timeouts, redaction and loop-review races, and frame-count windows that fail only with buil… — lesson: Judge an…
- T-2763 [CLEAN S, done, 2 steps] fm friction's slow-gates line names machine load instead of reporting it as a regression: check_run records the load per core, a gate slo…
- decision 2026-11-05: [costly] T-3177 parked, branch kept (f5e8ec11): the machine-wide test slot pool at 2x cpu matches unpooled at 2 concurrent runs (19.1 vs 18.7 s) and…
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_breaker.py, plugin/tests/test_hooks.py
## Preflight
Changed in scope since this was planned (2026-11-09): CHANGELOG.md; re-ground the plan against them before editing
