---
id: T-8425
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/tests/run.py, plugin/lib/fmguard.py, plugin/tests/test_guard.py, plugin/tests/test_guard_sampo.py, plugin/tests/test_suite_hygiene.py, plugin/tests/test_lane_train.py]
depends_on: []
source: followup
created: 2026-11-29T23:28:00Z
updated: 2026-12-03T00:11:51Z
asked: derived
batch: [T-7528, T-7883, T-8001, T-8004, T-8062, T-8159, T-8183, T-8202]
inferred_deps: []
---
# Batch: Test isolation: run.py child_env passes…; The live guard refuses python3 plugin/t…; test_guard lines 766-767 use…
## Raw request
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-7528 and T-8004: each test class gets its own FOREMAN_STATE and FOREMAN_HOME, and the runner signals only pids it started — verify with `python3 plugin/tests/run.py test_suite_hygiene -k ChildEnv`
- [ ] T-7883 and T-8001: the live guard allows run.py with a cd prefix and with timeout N in the main checkout, and the BASH_ENV path is one never created — verify with `python3 plugin/tests/run.py test_guard_sampo test_guard -k RunPy`
- [ ] T-8062 and T-8159: PluginChanges and DataPythonAfter pass on the lane head, or are recorded as red on trunk f97fe0b015 with the base commit named — verify with `python3 plugin/tests/run.py test_guard -k DataPythonAfter -k PluginChanges`
- [ ] T-8183 and T-8202: the live_shape tests and map_union_follow_up pass on the lane head or are recorded as red on the parent commit — verify with `python3 plugin/tests/run.py test_lane_train -k live_shape -k map_union_follow_up`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
Targeting only the runner's own pids (b) must not stop the runner from killing its own children on a timeout. Exempting the cd-prefixed and timeout-wrapped run.py forms (c) must not exempt a run.py from a foreign checkout; the test must refuse it. A path never created (d) must not exist on this box or in CI.
## Execution prompt
## Steps
1. [ ] T-7528/T-8004 red-first: a ChildEnv case in plugin/tests/test_suite_hygiene.py that starts a class and asserts its own FOREMAN_STATE and FOREMAN_HOME; fix plugin/tests/run.py child_env (45) and the literal-pid signals (1340, 1360).  <- CURRENT
2. [ ] T-7883 red-first: a RunPy case in plugin/tests/test_guard_sampo.py for the cd-prefixed and timeout-wrapped forms in the main checkout; fix the exemption in plugin/lib/fmguard.py state_env_run.
3. [ ] T-8001/T-8062/T-8159 red-first: change test_guard.py lines 766-767 to a never-created path; add the base-check for PluginChanges and DataPythonAfter; fix only what is red on the lane head.
4. [ ] T-8183/T-8202 red-first: run the live_shape cases on the parent commit by name and record the result in plugin/tests/test_lane_train.py; fix plugin/lib/sampo only if a case is red on the lane head.
5. [ ] Run each new case by -k per step; the full gates and the review run once at close.
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-29T23:28:00Z created
- 2026-12-01T03:50:54Z set scope=['plugin/tests/run.py', 'plugin/lib/fmguard.py', 'plugin/tests/test_guard.py', 'plugin/tests/test_guard_sampo.py', 'plugin/tests/test_suite_hygiene.py', 'plugin/tests/test_lane_train.py']
- 2026-12-01T04:43:13Z lead 2026-11-30 22:46: the run.py TMPDIR refusal builders report (T-7883) did not reproduce on trunk's guard: cd-prefixed, timeout-wrapped and bare forms all ran, in the main checkout and in a builder worktree; next report must quote the exact command
## Follow-ups captured
- [ ] FIX: plan_verify entries written as 'python3 -m pytest [-q] plugin/tests/test_x.py' (planner/model output) fail in every lane check here because pytest is not installed, ending in a capability-miss hand close (T-6711). When the test file's fold… (f-75f6f812 discovered) — whole text: audits/T-8425.finding-75f6f812.md
- [ ] FIX: FIX: the PlanGate AC1 test (a planned M head with no Approach or Interpretation) passes on the start tree: it never stamps a lane-bound base, so it does not exercise a lane made and never focused. Stamping base via lane new breaks the pool… (f-c16a0c20 discovered) — whole text: audits/T-8425.finding-c16a0c20.md
