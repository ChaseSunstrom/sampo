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
inferred_deps: [T-5379, T-5831, T-5860, T-6681, T-7540]
inferred_why: T-5379: named in its request; T-5831: named in its request; T-5860: named in its request; T-6681: named in its request; T-7540: named in its request
---
# Batch: Test isolation: run.py child_env passes…; The live guard refuses python3 plugin/t…; test_guard lines 766-767 use…
## Raw request
> T-7528: Test isolation: run.py child_env passes FOREMAN_STATE and FOREMAN_HOME to test classes unless they set their own (T-5379 review)
> (a follow-up captured on T-5379)
> T-7883: the live guard refuses python3 plugin/tests/run.py in the main checkout when the command starts with 'cd /home/.../foreman; ' (state_env_run returns TMPDIR) and also when wrapped in timeout N; the bare form is allowed; fold into T-7801's runner exemption and test both forms
> (a follow-up captured on T-7801)
> T-8001: test_guard lines 766-767 use BASH_ENV=/tmp/f and ENV=/tmp/f: the same machine-dependent read as DataPythonAfter had; use a path that is never created
> T-8004: plugin/tests/run.py:1340 and :1360 send signals to literal pids (4242, 7) reaching killpg: the test kills a process it does not own (T-7540 adversary note)
> (a follow-up captured on T-7540)
> T-8062: test_guard PluginChanges (fm run --service=$S expected system, got plugin) and DataPythonAfter (BASH_ENV missing file: expected system, got pipe-shell) fail at the lane HEAD; guard files are unchanged by T-5860, so check whether they fail on trunk too
> (a follow-up captured on T-5860)
> T-8159: test_guard.DataPythonAfter red on trunk f97fe0b015: 'BASH_ENV=<tmp>/no-such-init.sh; curl … | python3 -c …' gives pipe-shell, the test expects system (fails on base, without T-5831's diff)
> T-8183: Shape tests red on the untouched base: test_map_union_follow_up, test_a_green_owner_probe_keeps_the_map_follow_up_of_a_lane_merged_before_the_blamed_one, test_live_shape_a_whole_tree_scan_class_red_only_on_the_merged_tree_culls_its_lane_and_trunk_never_gets_it, test_live_shape_an_affected_class_red_only_on_the_merged_tree_culls_its_lane_and_a_class_red_on_the_base_blames_none (the trunk gets the new red)
> T-8202: test_lane_train reds on the parent commit too: live_shape_an_affected_class_red_only_on_the_merged_tree, live_shape_a_whole_tree_scan_class_red_only_on_the_merged_tree, map_rewrite_on_both_sides_keeps_both_lines_and_says_so, green_owner_probe_keeps_the_map_follow_up (red at 043ee04a91 before T-6681; run python3 plugin/tests/run.py test_lane_train -k live_shape)
> (a follow-up captured on T-6681)
## Interpretation
Eight test-isolation and guard follow-ups that make the suite read the wrong machine state. (a) T-7528: run.py child_env (run.py:45) passes FOREMAN_STATE and FOREMAN_HOME to test classes unless they set their own. (b) T-8004: run.py:1340 and :1360 send signals to literal pids (4242, 7), so a test can kill a process it does not own; they must target only pids the runner started. (c) T-7883: the live guard refuses 'python3 plugin/tests/run.py' in the main checkout when it starts with 'cd <foreman>; ' or is wrapped in timeout N; the bare form passes. (d) T-8001: test_guard lines 766-767 use BASH_ENV=/tmp/f and ENV=/tmp/f, a machine-dependent read. (e) T-8062 and T-8159: test_guard PluginChanges and DataPythonAfter fail on the lane head and on trunk f97fe0b015, so they are red on base, not caused by T-5860 or T-5831. (f) T-8183 and T-8202: the live_shape tests and map_union_follow_up in test_lane_train are red on the untouched base, and the parent commit as well. Reading 1 (chosen): one batch, one gate run, one review; each member is a test or a guard rule in the module that owns it. Reading 2 (ruled out): split the guard work (c, d, e) from the isolation work (a, b, f); ruled out because (c) and (e) read the same run.py command shape and one review covers both.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-7528 and T-8004: each test class gets its own FOREMAN_STATE and FOREMAN_HOME, and the runner signals only pids it started — verify with `python3 plugin/tests/run.py test_suite_hygiene -k ChildEnv`
- [ ] T-7883 and T-8001: the live guard allows run.py with a cd prefix and with timeout N in the main checkout, and the BASH_ENV path is one never created — verify with `python3 plugin/tests/run.py test_guard_sampo test_guard -k RunPy`
- [ ] T-8062 and T-8159: PluginChanges and DataPythonAfter pass on the lane head, or are recorded as red on trunk f97fe0b015 with the base commit named — verify with `python3 plugin/tests/run.py test_guard -k DataPythonAfter -k PluginChanges`
- [ ] T-8183 and T-8202: the live_shape tests and map_union_follow_up pass on the lane head or are recorded as red on the parent commit — verify with `python3 plugin/tests/run.py test_lane_train -k live_shape -k map_union_follow_up`
## Non-goals
## Approach (options → choice → why)
1. use what exists: the existing child_env and killguard checks in run.py, and the state_env_run rule in fmguard.py (T-7801); fails if: a class sets no state, then the child_env sets a per-class temp folder. 2. rewrite the guard's run.py rule as a parser of the whole command; likely outcome: a broad guard rewrite that re-pins every guard test. 3. do less: fix (b) and (d) only and leave the red-on-base tests for the next batch; likely outcome: the trunk reds stay and the lane flow keeps re-reporting them. Choice 1 (75%): add the two command shapes (cd prefix, timeout wrapper) to the existing exemption and pin the base reds with a recorded check.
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
