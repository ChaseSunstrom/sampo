---
id: T-3149
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: [plugin/tests/test_hooks.py, plugin/tests/run.py]
depends_on: [T-3296]
source: discovered
created: 2026-11-05T05:37:01Z
updated: 2026-12-02T10:25:10Z
done_in: T-9215
---
# The Approvals test class reruns on every cached pass (~15 s): its children go untraced;…
## Raw request
> The Approvals test class reruns on every cached pass (~15 s): its children go untraced; trace them so it can be reused (T-3140 follow-up)
## Interpretation
- Reading 1 (chosen): the Approvals test class (test_hooks.py, class Approvals ~2232) reruns on every cached pass (~15 s) because its child processes are untraced. Trace them so the run cache can reuse the class. - Reading 2 (ruled out): leave the class uncached. Ruled out: it keeps the 15 s on every pass.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a second pass with no change to the hooks reuses the Approvals class — verify with `python3 plugin/tests/run.py test_hooks.Approvals`
- [ ] a change to a hook file reruns the class — verify with `python3 plugin/tests/run.py test_hooks.Approvals`
## Non-goals
## Approach (options → choice → why)
- Option A (chosen, 75%): trace the children with RUNPY_COVER as the parent records, so the class's coverage record includes them (run.py ~3329). - Option B: mark the class cacheable by hand. Rejected: wrong when a hook file changes. - Option C: split the class. Rejected: more tests to keep. - use-what-exists: RUNPY_COVER and the run cache from T-3593 on trunk. - do-less: leave it uncached. Rejected: the cost stays.
## Risks and rollback
Shares the RUNPY_COVER pass-through with T-3646; batch the two so one change lands both. Rollback: remove the tracing for this class.
## Execution prompt
## Steps
1. [ ] Red first: in plugin/tests/test_hooks.py add a check that the Approvals children write a coverage record; it fails now because they do not.  <- CURRENT
2. [ ] In plugin/tests/run.py pass RUNPY_COVER to the Approvals children the way the parent records it.
3. [ ] Run test_hooks.Approvals twice and check the second run is cached.
4. [ ] Close with `sampo task finish` and the lens 'edge: a hook file edit reruns the class'.
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-05T05:37:01Z created
- 2026-11-05T05:56:34Z blocked: needs T-3140's test cache merged first (its builder is fixing review findings)
- 2026-11-06T03:56:13Z set depends_on=['T-3296']
- 2026-11-06T03:56:13Z retargeted: T-3140 was dropped (no warm gain); the pass cache is now T-3296
- 2026-11-06T03:56:14Z unblocked
- 2026-12-01T03:52:36Z set scope=['plugin/tests/test_hooks.py', 'plugin/tests/run.py']
- 2026-12-01T03:54:34Z batched into T-9215
- 2026-12-02T10:25:09Z done in T-9215 (batch)
## Follow-ups captured
- [captured T-10005] PERFORMANCE: run.py imports every test module before it takes a CPU slot: a run waiting on a slot holds about 187 MB (test_run_slots -k Starve), so defer test-module imports until a slot is held (f-3666e10c discovered)
- [captured T-10006] PERFORMANCE: the run-cache digest costs ~10-20 s on every pass even when every class is cached: units() walks the tree and ast.dump()s each .py (run.py digest -> _units -> _own, 6 s of ast.dump in a 25 s profile) (f-a20a4048 discovered)
