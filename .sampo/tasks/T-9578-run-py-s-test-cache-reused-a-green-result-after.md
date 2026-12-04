---
id: T-9578
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T16:26:16Z
updated: 2026-12-03T18:41:26Z
asked: derived
inferred_deps: [T-5121]
inferred_why: T-5121: named in its request
---
# run.py's test cache reused a green result after a test-file edit (0 tests ran, seen by…
## Raw request
> FIX: run.py's test cache reused a green result after a test-file edit (0 tests ran, seen by T-5121's builder with test_steward_labels): the cache key must include the test module's own content
## Interpretation
Reading 1 (chosen): a class whose test module is edited (a test body, an added test, a changed module constant or helper in that module) must be stale in run.py's test cache, so the next plain run executes it and prints a real ran count; T-5121's builder saw 'Ran 0 tests ... N more green in the cache' after editing plugin/tests/test_steward_labels.py. The class's cache record must be keyed on the test module's own content. Reading 2 (ruled out): turn the cache off or force a full run after any edit under plugin/tests, because the cache is the fast path every gate uses and T-3603's per-function keys exist so one edit reruns only the classes that ran it; a blanket rerun throws that away.
## Assumptions (confidence)
## Acceptance criteria
- [ ] after a scratch repo's class has run green and been cached, each of: an edited test body, an added test method, a changed module constant and a changed helper the test calls in the class's own test module makes stale() name that class, while an edit to a function in another module the class never ran does not — verify with `python3 plugin/tests/run.py test_run_cache -k TestFileEdit`
- [ ] a real second run after a test-file edit prints Ran N tests with N above 0 for that class, never 'Ran 0 tests ... more green in the cache' — verify with `python3 plugin/tests/run.py test_run_cache -k TestFileEdit`
- [ ] the existing cache tests stay green — verify with `python3 plugin/tests/run.py test_run_cache`
## Non-goals
## Approach (options → choice → why)
Option 1: reproduce first in test_run_cache.EndToEnd (its repo() helper gives a scratch repo plus stale()), with a new class TestFileEdit holding cases: edit a test method body, add a test method, change a module constant, change a module-level helper the class calls, change a class attribute; then close the exact gap in run.units/values/covered/run_paths. likely outcome: one precise fix, a cheap record, the reuse of T-3603 granularity kept. Option 2: use-what-exists: in the three run_paths call sites (red_inputs, the save path near 'new = {c: ...', the read() near the skip decision) add the class's own test module file as a whole-blob path ('plugin/tests/test_x.py') beside base, so any edit of the module makes every class in it stale. likely outcome: certain, 10 lines, but a one-test edit reruns every class of a big module (test_cli, test_lanes), costing CPU on each builder's iteration. Option 3: do-less: tell builders to use FOREMAN_NO_TEST_CACHE=1 when they edit tests (already done by hand in T-5121's log). fails if: the builder forgets and records 'green' evidence for a class that never ran, which is the bug as filed. Option 4: key the record on the module's units but also on the set of test ids the run collected (names plus a hash of each test's source via inspect). fails if: collecting needs importing the module in the parent, which run.py avoids for speed and isolation. Choice 1 (65%): reproduce and fix the real gap, with Option 2 as the fallback for the module's own file only if the gap cannot be closed with a bounded change; the verify test pins the behaviour either way.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] In plugin/tests/test_run_cache.py add class TestFileEdit(EndToEnd-style, using self.repo and stale()) with one test per edit kind (body, new test, constant, helper, class attribute) and a negative test for an unrelated module; run it and record which kinds are red today (the failing ones name the gap)  <- CURRENT
2. [ ] Find the gap in plugin/tests/run.py (units, values, covered, run_paths, the record save near 'new = {c: ...' and the skip decision in read()) and fix it so the class's own test module content is part of its digest; fall back to the module's whole blob for that class only if no bounded precise fix exists, noting the trade in the task log
3. [ ] Run python3 plugin/tests/run.py test_run_cache and test_steward_labels (twice, the second after a test edit) and show the second run prints a real ran count; update docs/map and MASTER.md lines if run.py's behaviour description changes
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_run_cache -k TestFileEdit` → ✗ exit 1 · run.py: no test matches test_run_cache with -k TestFileEdit [ran] [world c30dcdb9a4] (2026-12-03T18:41:26Z)
- (ac 2) `python3 plugin/tests/run.py test_run_cache -k TestFileEdit` → ✗ exit 1 · run.py: no test matches test_run_cache with -k TestFileEdit [ran] [world c30dcdb9a4] (2026-12-03T18:41:26Z)
## Log
- 2026-12-01T16:26:16Z created
## Follow-ups captured
