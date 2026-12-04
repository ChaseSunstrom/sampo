---
id: T-8401
type: FIX
tier: M
status: done
priority: urgent
scope: [plugin/tests/test_gate_ledger.py, plugin/tests/test_child_launch.py, plugin/tests/test_site_sampo.py, plugin/lib/sampo/ledger.py, plugin/lib/sampo/spawn.py, plugin/tests/test_recover.py, plugin/tests/test_fast_equiv.py]
depends_on: []
source: discovered
created: 2026-11-29T23:27:32Z
updated: 2026-11-30T03:59:56Z
asked: derived
batch: [T-7210, T-7555, T-7569]
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_lanes -k SpeedBrief]
lane_branch: foreman/T-8401
base: 02125930595c0c2fbbcc3c3df9fa04e8702f43f7
base_tree: 3637de06aeb9b112ae389784a80ef2c2268dcd34
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-30T02:29:54Z
plan0_scope: [plugin/tests/test_gate_ledger.py, plugin/tests/test_child_launch.py, plugin/tests/test_site_sampo.py, plugin/lib/sampo/ledger.py, plugin/lib/sampo/spawn.py]
builder_model: haiku
review_tree: 8f3017d89e9d
changes_asked: lane-pilot
changes_asked_at: 2026-11-30T03:37:09Z
changes_asked_tree: 8f3017d89e9d
ptier: trivial
ptier_why: tests only
verified: strong
unproven: [meaning]
builder_returned: 2026-11-30T02:55:07Z
returned_tip: 53e9bdea85d89e7f0c0fe705d6edbd4b41fd7219
pilot_tip: 53e9bdea85d89e7f0c0fe705d6edbd4b41fd7219
pilot_inputs: 6d01e2417e30cba2e233dadf7eccdb4a0b0af711d5a6c311326e06d7598e6449
pilot_code: c192014a5c17
pilot_ok: [adversary:53e9bdea85d89e7f0c0fe705d6edbd4b41fd7219]
pilot_outcome: exception
pilot_reason: changes needed: intent after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
pilot_for: 2026-11-30T02:55:07Z
pilot_done_for: 2026-11-30T02:55:07Z
pilot_done_tip: 53e9bdea85d89e7f0c0fe705d6edbd4b41fd7219
pilot_done_at: 2026-11-30T03:37:27Z
pilot_exc_tip: 53e9bdea85d89e7f0c0fe705d6edbd4b41fd7219
pilot_exc_tries: 1
pilot_exc_code: c192014a5c17
pilot_exc_at: 2026-11-30T03:37:27Z
pilot_kind: resolve
pilot_started: 1796010182
resolves: [changes_asked@2026-11-30T03:43:08Z, changes_asked@2026-11-30T03:44:05Z]
resolve_causes: [no-commit, no-commit]
resolve_reported: cap
---
# Batch: test_gate_ledger.test_an_accept_with_a_…; FIX: on the base tree, test_child_launc…; test_site_sampo.Built.test_n…
## Raw request
> T-7210: FIX: test_gate_ledger.test_an_accept_with_a_mistyped_audit_logs_one_gate_event expects an accept:audit gate_refused event that no code logs (base 7209b2fcf too)
> T-7555: FIX: on the base tree, test_child_launch.LaunchSites (2 launch-site checks) and test_suite_hygiene (SuiteHygiene inherited-method check, DeadFunctions) fail with no code change; they block every close that links them (T-6200's docs-only close was refused by them)
> T-7569: FIX: test_site_sampo.Built.test_no_page_names_foreman_outside_the_kept_forms and test_site_sections.ProvingData.test_the_parity_rollup_rides_with_the_runs fail at base 874ba0a51 (index.html prove arms say Foreman; parity per_class is {}); they block every close of a test_site-linked task
## Interpretation
Reading 1: do T-7210, T-7555, T-7569 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8401. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-7210: test_gate_ledger.test_an_accept_with_a_mistyped_audit_logs_one_gate_event expects an… works — verify with `python3 plugin/tests/run.py test_gate_ledger -k mistyped_audit_logs_one_gate_event`
- [x] T-7555: FIX: on the base tree, test_child_launch.LaunchSites (2 launch-site checks) and… works — verify with `python3 plugin/tests/run.py test_child_launch -k LaunchSites && python3 plugin/tests/run.py test_suite_hygiene -k SuiteHygiene && python3 plugin/tests/run.py test_suite_hygiene -k DeadFunctions`
- [x] T-7569: test_site_sampo.Built.test_no_page_names_foreman_outside_the_kept_forms and… works — verify with `python3 plugin/tests/run.py test_site_sampo -k Built && python3 plugin/tests/run.py test_site_sections -k ProvingData`
## Non-goals
## Approach (options → choice → why)
1. use what exists: fix T-7210 by making the accept with a mistyped audit path log its gate_refused event, since the test states the intended behaviour; fix T-7555 and T-7569 in the code or test each names; likely outcome: the three fixes are small and independent. 2. do less: change only the test expectations for T-7210 and leave the logging alone; fails if: the test then passes while the audit event is still never written. 3. one plan read and one commit for the three, with each step running its own -k tests; fails if: a base-tree fix in T-7555 changes the launch-site checks that other closes rely on. Choice 1 (65%): the test describes the intended audit behaviour, so the code should log it rather than the test being relaxed.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_spawn.py, plugin/lib/sampo/train.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanepilot.py, docs/map/files-lib-8.md; past FIXes T-6570.
## Execution prompt
## Steps
1. [x] T-7210: test_gate_ledger.test_an_accept_with_a_mistyped_audit_logs_one_gate_event expects an…
2. [x] T-7555: FIX: on the base tree, test_child_launch.LaunchSites (2 launch-site checks) and…
3. [x] T-7569: test_site_sampo.Built.test_no_page_names_foreman_outside_the_kept_forms and…
## Resume here
## Docs impact
none: test-only change; no docs describe the test layout
## Verification evidence
- (ac 1) `timeout 300 python3 plugin/tests/run.py test_gate_ledger -k mistyped_audit_logs_one_gate_event 2>&1 | tail -60` → exit 0 · Ran 1 tests in 6.4s (1 jobs, 16 at a time; slowest: GateLedger 0s; cpu 5.8 s) / OK [ran] [tree 3637de06aeb9] [world c30dcdb9a4] (2026-11-30T02:30:28Z)
- (step 1) `timeout 300 python3 plugin/tests/run.py test_gate_ledger -k mistyped_audit_logs_one_gate_event 2>&1 | tail -60` → exit 0 · Ran 1 tests in 6.4s (1 jobs, 16 at a time; slowest: GateLedger 0s; cpu 5.8 s) / OK [ran] [tree 3637de06aeb9] [world c30dcdb9a4] (2026-11-30T02:30:28Z)
- (step 2) `python3 plugin/tests/run.py test_child_launch -k LaunchSites && python3 plugin/tests/run.py test_suite_hygiene -k SuiteHygiene && python3 plugin/tests/run.py test_suite_hygiene -k DeadFunctions` → exit 0 · Ran 1 tests in 31.7s (1 jobs, 16 at a time; slowest: DeadFunctions 10s; cpu 9.9 s; waited 20 s of 32 s wall for a slot (63%), 20 s summed over jobs) / OK [ran] [tree 5291ec71183b] [world c30dcdb9a4] (2026-11-30T02:34:22Z)
- (step 3) `python3 plugin/tests/run.py test_site_sampo -k Built && python3 plugin/tests/run.py test_site_sections -k ProvingData` → exit 0 · Ran 3 tests in 19.5s (1 jobs, 16 at a time; slowest: ProvingData 0s; cpu 1.4 s; waited 17 s of 20 s wall for a slot (90%), 17 s summed over jobs) / OK [ran] [tree 5291ec71183b] [world c30dcdb9a4] (2026-11-30T02:35:51Z)
- `python3 plugin/tests/run.py test_suite_hygiene -k SuiteHygiene` → ✗ exit 1 · Ran 5 tests in 30.6s (5 jobs, 16 at a time; slowest: SuiteHygiene.test_inherited_test_methods_run_only_where_the_docstring_says_reruns 11s, SuiteHygiene.test_no_test_class_shadows_a_testcase_method 7s, SuiteHygiene.test_a_test_that_replaces_path_still_cant_reach_the_paid_claude 0s; cpu 22.1 s; waited 8 s of 31 s wall for a slot (26%), 23 s summed over jobs) / FAILED (1 classes: test_suite_hygiene.SuiteHygiene.test_inherited_test_methods_run_only_where_the_docstring_says_reruns) (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 5291ec71183b] [world c30dcdb9a4] (2026-11-30T02:36:56Z)
- `python3 plugin/tests/run.py test_suite_hygiene -k SuiteHygiene` → exit 0 · Ran 5 tests in 30.8s (5 jobs, 16 at a time; slowest: SuiteHygiene.test_inherited_test_methods_run_only_where_the_docstring_says_reruns 13s, SuiteHygiene.test_no_test_class_shadows_a_testcase_method 9s, SuiteHygiene.test_a_test_that_replaces_path_still_cant_reach_the_paid_claude 0s; cpu 17.6 s; waited 20 s of 31 s wall for a slot (65%), 87 s summed over jobs) / OK [ran] [tree 5291ec71183b] [world c30dcdb9a4] (2026-11-30T02:36:56Z)
- (audit intent) `reviewer pass plus this session's runs of every named check` → changes needed for the batch, now resolved by runs: T-7210 test_gate_ledger -k mistyped_audit_logs_one_gate_event OK; T-7555 LaunchSites OK, SuiteHygiene OK after the fix, DeadFunctions OK; T-7569 test_site_sampo -k Built OK (2), test_site_sections -k ProvingData OK (3). LaunchSites, DeadFunctions, gate_ledger and site tests already pass at base: no code change for them [tree 4c82ddc22b51] (2026-11-30T02:39:12Z)
- (audit adversary) `fm-reviewer pass` → ok, no findings: diff is a docstring and a class split in test files; rmtree/unlink/kill sinks in fastbuild.py, pilotsig.py, recover.py cleared [tree 4c82ddc22b51] (2026-11-30T02:39:13Z)
- (ac 1) `python3 plugin/tests/run.py test_gate_ledger -k mistyped_audit_logs_one_gate_event` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: GateLedger 0s; cpu 1.4 s) / OK [ran] [tree 4c82ddc22b51] [world c30dcdb9a4] (2026-11-30T02:40:09Z)
- (ac 2) `python3 plugin/tests/run.py test_child_launch -k LaunchSites && python3 plugin/tests/run.py test_suite_hygiene -k SuiteHygiene && python3 plugin/tests/run.py test_suite_hygiene -k DeadFunctions` → exit 0 · Ran 1 tests in 10.6s (1 jobs, 16 at a time; slowest: DeadFunctions 9s; cpu 9.7 s) / OK [ran] [tree 4c82ddc22b51] [world c30dcdb9a4] (2026-11-30T02:40:09Z)
- (ac 3) `python3 plugin/tests/run.py test_site_sampo -k Built && python3 plugin/tests/run.py test_site_sections -k ProvingData` → exit 0 · Ran 3 tests in 1.8s (1 jobs, 16 at a time; slowest: ProvingData 0s; cpu 1.3 s) / OK [ran] [tree 4c82ddc22b51] [world c30dcdb9a4] (2026-11-30T02:40:09Z)
- (audit self) `fm-reviewer pass (intent, adversary) plus this session's runs of each named check: all verify commands OK on this branch` → no findings [tree 4c82ddc22b51] (2026-11-30T02:40:09Z)
- (ac 1) `python3 plugin/tests/run.py test_gate_ledger -k mistyped_audit_logs_one_gate_event` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: GateLedger 0s; cpu 1.4 s) / OK [ran] [tree 8f3017d89e9db635d9b5dbcaefd8d03e123b5578] [world c30dcdb9a4] (2026-11-30T02:55:40Z)
- (ac 2) `python3 plugin/tests/run.py test_child_launch -k LaunchSites && python3 plugin/tests/run.py test_suite_hygiene -k SuiteHygiene && python3 plugin/tests/run.py test_suite_hygiene -k DeadFunctions` → exit 0 · Ran 1 tests in 7.0s (1 jobs, 16 at a time; slowest: DeadFunctions 6s; cpu 6.9 s) / OK [ran] [tree 8f3017d89e9db635d9b5dbcaefd8d03e123b5578] [world c30dcdb9a4] (2026-11-30T02:55:40Z)
- (ac 3) `python3 plugin/tests/run.py test_site_sampo -k Built && python3 plugin/tests/run.py test_site_sections -k ProvingData` → exit 0 · Ran 3 tests in 1.1s (1 jobs, 16 at a time; slowest: ProvingData 0s; cpu 0.9 s) / OK [ran] [tree 8f3017d89e9db635d9b5dbcaefd8d03e123b5578] [world c30dcdb9a4] (2026-11-30T02:55:40Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 8f3017d89e9d] (2026-11-30T02:56:51Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 8f3017d89e9d] (2026-11-30T03:37:12Z)
## Log
- 2026-11-29T23:27:32Z created
- 2026-11-30T02:29:10Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T02:29:50Z planning pass: scope plugin/tests/test_gate_ledger.py, plugin/tests/test_child_launch.py, plugin/tests/test_site_sampo.py, plugin/lib/sampo/ledger.py, plugin/lib/sampo/spawn.py
- 2026-11-30T02:29:52Z lane: ~/.claude/foreman.lanes/T-8401 on foreman/T-8401
- 2026-11-30T02:29:54Z focused
- 2026-11-30T02:29:54Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-30T02:30:07Z focused
- 2026-11-30T02:32:05Z set scope=['plugin/tests/test_gate_ledger.py', 'plugin/tests/test_child_launch.py', 'plugin/tests/test_site_sampo.py', 'plugin/lib/sampo/ledger.py', 'plugin/lib/sampo/spawn.py', 'plugin/tests/test_recover.py', 'plugin/tests/test_fast_equiv.py']
- 2026-11-30T02:32:07Z widened scope: test_recover.py and test_fast_equiv.py hold the SuiteHygiene.inherited_tests failures that T-7555 names (RecoverFixture held 5 test methods; Own(Passthrough) lacked its reruns: docstring)
- 2026-11-30T02:45:52Z done
- 2026-11-30T02:46:02Z committed 522cdbda64 (3 files)
- 2026-11-30T02:55:07Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T03:37:27Z lane pilot: changes needed: intent after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-30T03:44:45Z lane pilot: lane pilot resolve gave up on the changes the review asked for after 2 tries (causes: no-commit, no-commit): the lane waits for a person
- 2026-11-30T03:59:56Z lane removed: ~/.claude/foreman.lanes/T-8401 (branch foreman/T-8401 kept: not merged)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6632 [FEATURE M, done, 2 steps] Batch: MASTER.md and docs/map/*.md one-line en…; T-5513 part 2: shared registries confli… — lesson: A batch criterion that passes on th…
- T-6768 [FIX M, done, 2 steps] Batch: FIX: a multi-line --step is cut to its …; Audit results are stored cut at about 4… — lesson: A text cut or join belongs in every pat…
- T-6625 [SECURITY M, active, 2 steps] Batch: Guard: _proved_writes trusts exec(open(…; Guard follow-ups from T-4736's review: … — lesson: a check keyed on exec-call nodes…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_spawn.py
## Regression test
none: red at base was observed by the run itself (SuiteHygiene.test_inherited_test_methods_run_only_where_the_docstring_says_reruns named test_fast_equiv.py:740 Own(Passthrough), test_recover.py:118 Recover(RecoverFixture), test_recover.py:864 StuckRevert(RecoverFixture) before the edits; green after). sampo task prove cannot pin it: the check lives in test_suite_hygiene.py, which this change does not touch.
## Why not caught
SuiteHygiene.test_inherited_test_methods_run_only_where_the_docstring_says_reruns (test_suite_hygiene.py) is the catcher; it runs in the full gate, not in the module-level -k runs of the files that were edited
## Lessons
- a fixture class's no-tests promise is enforced only by SuiteHygiene's inherited-method check; later commits added five tests to RecoverFixture and a rerun class without a reruns: line, so Recover and StuckRevert ran them again
## Files touched
- plugin/tests/test_recover.py
- plugin/tests/test_fast_equiv.py
