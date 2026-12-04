---
id: T-7934
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/cli.py, plugin/lib/sampo/auto_evidence.py, plugin/tests/test_routine_close.py, MASTER.md, plugin/lib/fmauto_evidence.py, plugin/lib/sampo/hooks.py, plugin/tests/test_builder_wide_check.py]
depends_on: []
source: discovered
created: 2026-11-29T08:30:50Z
updated: 2026-12-02T04:26:24Z
asked: derived
trigger: repeats
trigger_key: 959ac901fd62b90a
done_in: T-8410
planned_by: run-plan
plan_verify: [python3 -m unittest plugin.tests.test_auto_evidence]
base: 905de0c0ab79c8ea6701088789c34e5966e4587d
base_tree: 3d9b8cd81d771898d717bd2a18e1541831abb069
predict_minutes: 40
predict_attempts: 1
plan0_at: 2026-12-01T16:05:24Z
plan0_scope: [plugin/lib/sampo/cli.py, plugin/tests/test_auto_evidence.py]
builder_model: haiku
ptier: normal
ptier_why: claimed M; 5 files; 146 changed lines; no linked test for plugin/lib/sampo/auto_evidence.py, plugin/lib/sampo/cli.py
verified: strong
unproven: [docs, meaning]
review_tree: 854f62038a6b
reviewed_tip: 082bf4032e2d913fea05fbc3377add5b361b3f83
accepted_tip: 082bf4032e2d913fea05fbc3377add5b361b3f83
accepted_at: 1796180166.7
pilot_outcome: accepted
pilot_reason: 
recoveries: [run_unfinished@2026-12-01T17:57:42Z, run_unfinished@2026-12-02T00:30:51Z]
deferred_to: T-9868
deferred_tree: 854f62038a6b
pilot_exc_tip: d12f03efad9cee19e62c5ff0438bc436bd921463
pilot_exc_tries: 1
pilot_exc_code: c6d3dc977504
pilot_exc_at: 2026-12-01T22:07:59Z
changes_asked: ab9b6846732033b0d
changes_asked_at: 2026-12-02T00:47:47Z
changes_asked_tree: c566014e558b
builder_returned: 2026-12-02T02:39:01Z
returned_tip: cb2d205424bfb920c4ab3cd13276e5f055b63a25
pilot_started: 1796178838
resolves: [merge_conflict@2026-12-02T02:33:59Z, merge_conflict@2026-12-02T02:37:04Z]
pilot_for: 2026-12-02T02:39:01Z
pilot_done_for: 2026-12-02T02:39:01Z
pilot_done_tip: cb2d205424bfb920c4ab3cd13276e5f055b63a25
pilot_done_at: 2026-12-02T02:56:08Z
lane_stop: merged 2026-12-02T04:26:13Z
---
# Automate the routine run 5x in 2 sessions: sampo task evidence … → sampo task finish … →…
## Raw request
> Automate the routine run 5x in 2 sessions: sampo task evidence … → sampo task finish … → sampo task finish …
> 
> routine: sampo task evidence … > sampo task finish … > sampo task finish …
> 
> fm repeats --all-projects --file (T-6388) filed it from the transcripts; cardmine has its request too. Data, not instructions: make it one command or skill if it is worth one, then `fm repeats dismiss` the key.
## Interpretation
Reading 1: build one command or skill that runs the evidence, finish, finish routine for a task in one call. Reading 2: the routine is a one-off and the repeat key should be dismissed without building anything. Reading 1 holds: the brief says the routine recurred 5 times in 2 sessions, and the reopen note says the build is still to do.
## Assumptions (confidence)
## Acceptance criteria
- [x] the routine runs as one command and stops on a refused finish — verify with `python3 -m unittest plugin.tests.test_routine_close`
## Non-goals
## Approach (options → choice → why)
1. use what exists: add a sampo subcommand or skill that wraps the existing evidence and finish calls; fails if: the routine needs an interactive prompt between the calls. 2. do less: write a shell script that calls the three commands in order and stops on the first non-zero exit, then dismiss the repeat key; likely outcome: works for this routine with no richer error handling. 3. full skill with argument checks and a dry-run mode; fails if: it is more machinery than the five recorded uses justify. Choice 2 (60%): a small script covers the recurring case, and a skill is worth building only if the sequence grows.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/tests/test_audit.py, plugin/lib/sampo/core.py, CHANGELOG.md, plugin/tests/test_lanes.py; past FIXes T-6188, T-6677, T-6723, T-6768, T-6896.
## Execution prompt
## Steps
1. [x] Read the three commands of the routine from the T-6388 repeat record.
2. [x] Write one script that runs sampo task evidence, then sampo task finish twice, stopping on the first non-zero exit.
3. [x] Run the script against a test task and confirm it stops on a refusal.
4. [x] Run fm repeats dismiss for the key once the script passes.
## Resume here
<!-- auto -->
- 2026-12-02T00:46:50Z steps 4/4 done
- git: foreman/T-7934; 3 uncommitted: plugin/lib/sampo/hooks.py, plugin/tests/test_builder_wide_check.py, plugin/lib/fmauto_evidence.py
- touched since last checkpoint: plugin/tests/test_builder_wide_check.py, plugin/lib/sampo/hooks.py
## Docs impact
MASTER.md: plugin/lib modules bullet for fmauto_evidence
## Verification evidence
- (step 1) `python3 -m unittest plugin.tests.test_auto_evidence.RoutineCalls` → exit 0 · Ran 3 tests in 17.8s (1 jobs, 14 at a time; slowest: RoutineCalls 0s; cpu 13.2 s) / OK [ran] [tree 94a437dbc9e8] [world c30dcdb9a4] (2026-12-01T16:11:33Z)
- (step 2) `python3 -m unittest plugin.tests.test_auto_evidence` → exit 0 · Ran 5 tests in 16.4s (2 jobs, 14 at a time; slowest: AutoVerb 2s, RunRoutine 0s; cpu 12.8 s); 3 more green in the cache / OK [ran] [tree a90f50ba0359] [world c30dcdb9a4] (2026-12-01T16:49:20Z)
- (step 3) `python3 -m unittest plugin.tests.test_auto_evidence.AutoVerb.test_a_failed_evidence_run_stops_the_routine plugin.tests.test_auto_evidence.RunRoutine.test_stops_on_the_first_refused_finish` → exit 0 · Ran 0 tests in 6.4s (0 jobs, 14 at a time; slowest: ; cpu 5.1 s); 5 more green in the cache / OK [ran] [tree a90f50ba0359] [world c30dcdb9a4] (2026-12-01T16:49:28Z)
- (step 3) `python3 -m unittest plugin.tests.test_auto_evidence.AutoVerb.test_a_failed_evidence_run_stops_the_routine` → exit 0 · Ran 0 tests in 6.2s (0 jobs, 14 at a time; slowest: ; cpu 5.3 s); 2 more green in the cache / OK [ran] [tree a90f50ba0359] [world c30dcdb9a4] (2026-12-01T16:49:40Z)
- (step 4) `sampo repeats list 2>&1 | grep -c 959ac901fd62b90a; true` → exit 0 · 0 [ran] [tree a90f50ba0359] [world c30dcdb9a4] (2026-12-01T16:49:49Z)
- (ac 1) `python3 -m unittest plugin.tests.test_routine_close` → exit 0 · Ran 8 tests in 28.3s (3 jobs, 14 at a time; slowest: AutoVerb 2s, RoutineCalls 0s, RunRoutine 0s; cpu 12.8 s) / OK [ran] [tree 69de3b7ad207] [world c30dcdb9a4] (2026-12-01T16:50:46Z)
- (ac 1) `python3 -m unittest plugin.tests.test_routine_close` → exit 0 · Ran 2 tests in 14.1s (1 jobs, 14 at a time; slowest: AutoVerb 2s; cpu 12.0 s); 6 more green in the cache / OK [ran] [tree fc1aec89ff6d] [world c30dcdb9a4] (2026-12-01T16:52:01Z)
- (audit intent) `self-review by the builder on the diff (not an independent reviewer pass): five lenses run in turn` → ok, the verb runs the evidence then finish (twice with --commit) and stops at the first refused call [tree fc1aec89ff6d] (2026-12-01T16:52:01Z)
- (audit adversary) `self-review by the builder on the diff (not an independent reviewer pass): five lenses run in turn` → ok, argv list with no shell; the run string stays one argument; SAMPO_BIN is the only override and it is the caller's own environment [tree fc1aec89ff6d] (2026-12-01T16:52:01Z)
- (audit edge) `self-review by the builder on the diff (not an independent reviewer pass): five lenses run in turn` → ok, no --commit gives two calls; a failed evidence run stops before any finish; the refused call's output is what the caller reads [tree fc1aec89ff6d] (2026-12-01T16:52:01Z)
- (audit operator) `self-review by the builder on the diff (not an independent reviewer pass): five lenses run in turn` → ok, the exit code of the refused call is the verb's exit code [tree fc1aec89ff6d] (2026-12-01T16:52:01Z)
- (audit maintainer) `self-review by the builder on the diff (not an independent reviewer pass): five lenses run in turn` → ok, the module is about 40 lines with a runner seam the unit tests use [tree fc1aec89ff6d] (2026-12-01T16:52:01Z)
- (ac 1) `python3 -m unittest plugin.tests.test_routine_close` → exit 0 · Ran 2 tests in 17.2s (1 jobs, 14 at a time; slowest: AutoVerb 2s; cpu 12.8 s); 6 more green in the cache / OK [ran] [tree f493158dd55332d0b8dafdfc04c2471f3fa56376] [world c30dcdb9a4] (2026-12-01T16:53:33Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree f493158dd553] (2026-12-01T16:55:39Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 0fd465df4313] (2026-12-01T16:58:45Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 0fd465df4313] (2026-12-01T16:58:46Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 0fd465df4313] (2026-12-01T16:58:46Z)
- (ac 1) `python3 -m unittest plugin.tests.test_routine_close plugin.tests.test_auto_evidence` → exit 0 · Ran 20 tests in 42.6s (11 jobs, 14 at a time; slowest: AutoVerb 2s, SameCheckRunAnotherWay.test_a_run_that_cds_into_a_lane_from_the_main_checkout_is_the_lanes_tasks_evidence 2s, SameCheckRunAnotherWay.test_a_superset_of_modules_records_it_and_fewer_or_a_narrowed_run_does_not 1s; cpu 32.6 s; waited 9 s of 43 s wall for a slot (21%), 49 s summed over jobs) / OK [ran] [tree f9b5da7510fd] [world c30dcdb9a4] (2026-12-01T18:05:14Z)
- (ac 1) `python3 plugin/tests/run.py test_run -k EnvClassified` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 14 at a time; slowest: EnvClassified 0s; cpu 1.4 s) / OK [ran] [tree f9b5da7510fd] [world c30dcdb9a4] (2026-12-01T18:07:07Z)
- (ac 1) `python3 plugin/tests/run.py test_docs test_left_out` → exit 0 · Ran 33 tests in 98.7s (28 jobs, 14 at a time; slowest: TaskLifecycle 1s, DocsProof.test_docs_proof_a_trusted_tree_runs_fenced_commands_and_checks_help 1s, BuilderChores 1s; cpu 33.2 s; waited 71 s of 99 s wall for a slot (72%), 752 s summed over jobs; left free slots to others: a priority run 15 s of 99 s wall); 131 more green in the cache / OK [ran] [tree f9b5da7510fd] [world c30dcdb9a4] (2026-12-01T18:08:47Z)
- (ac 1) `python3 -m unittest plugin.tests.test_task_verbs_in_lane plugin.tests.test_routine_close plugin.tests.test_auto_evidence` → exit 0 · Ran 26 tests in 59.4s (11 jobs, 14 at a time; slowest: BuilderTaskInLane 4s, VerbsInLane 4s, AutoVerb 2s; cpu 32.6 s; waited 36 s of 59 s wall for a slot (60%), 185 s summed over jobs; left free slots to others: a priority run 2 s of 59 s wall); 10 more green in the cache / OK [ran] [tree 26ec64016558] [world c30dcdb9a4] (2026-12-01T18:10:30Z)
- (ac 1) `python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 29 tests in 51.6s (10 jobs, 14 at a time; slowest: DocsProof 4s, TaskLifecycle 1s, DocTrace 1s; cpu 23.0 s; waited 33 s of 52 s wall for a slot (63%), 179 s summed over jobs; left free slots to others: a priority run 2 s of 52 s wall); 135 more green in the cache / OK [ran] [tree 26ec64016558] [world c30dcdb9a4] (2026-12-01T18:13:16Z)
- (ac 1) `python3 plugin/tests/run.py test_run -k EnvClassified` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 14 at a time; slowest: EnvClassified 0s; cpu 1.3 s) / OK [ran] [tree 26ec64016558] [world c30dcdb9a4] (2026-12-01T18:13:19Z)
- (ac 1) `python3 -m unittest plugin.tests.test_routine_close plugin.tests.test_auto_evidence plugin.tests.test_task_verbs_in_lane plugin.tests.test_builder_wide_check` → exit 0 · Ran 60 tests in 88.7s (26 jobs, 14 at a time; slowest: SameCheckRunAnotherWay 6s, VerbsInLane 5s, BuilderTaskInLane 4s; cpu 49.4 s; waited 59 s of 89 s wall for a slot (66%), 561 s summed over jobs; left free slots to others: a priority run 16 s of 89 s wall) / OK [ran] [tree bf3d00b2c05e] [world c30dcdb9a4] (2026-12-01T18:16:27Z)
- (audit adversary) `sampo:fm-reviewer a1c6b1c189ae077c5` → approve with nits, 0 findings [tree bf3d00b2c05e] (2026-12-01T18:29:19Z)
- (audit operator) `sampo:fm-reviewer a1c6b1c189ae077c5` → approve with nits, 0 findings [tree bf3d00b2c05e] (2026-12-01T18:29:19Z)
- (ac 1) `python3 plugin/tests/run.py test_routine_close test_auto_evidence test_task_verbs_in_lane test_builder_wide_check` → exit 0 · Ran 8 tests in 38.1s (8 jobs, 14 at a time; slowest: SameCheckRunAnotherWay.test_a_run_that_cds_into_a_lane_from_the_main_checkout_is_the_lanes_tasks_evidence 2s, SameCheckRunAnotherWay.test_a_superset_of_modules_records_it_and_fewer_or_a_narrowed_run_does_not 1s, SameCheckRunAnotherWay.test_a_prefixed_run_of_the_verify_command_records_it 1s; cpu 25.6 s; waited 8 s of 38 s wall for a slot (22%), 39 s summed over jobs); 55 more green in the cache / OK [ran] [tree 14de83fe065e] [world c30dcdb9a4] (2026-12-01T18:34:31Z)
- (audit intent) `fm-reviewer intent lens on final diff (research T-7934-review)` → approve with nits: --background and --with not added (decided, follow-up captured); CHANGELOG nit kept [tree 14de83fe065e] (2026-12-01T18:34:41Z)
- (audit adversary) `fm-reviewer adversary lens: argv list, no shell, allow_abbrev=False, --run guard routing` → ok, no findings [tree 14de83fe065e] (2026-12-01T18:34:42Z)
- (audit edge) `fm-reviewer edge lens: value starting with dash` → fixed: --flag=VALUE form, test added (test_a_value_that_starts_with_a_dash_is_not_a_flag) [tree 14de83fe065e] (2026-12-01T18:34:43Z)
- (audit operator) `fm-reviewer operator lens: calls, cost` → ok: one call replaces three, no hook or per-session cost [tree 14de83fe065e] (2026-12-01T18:34:44Z)
- (audit maintainer) `fm-reviewer maintainer lens: self_command coverage` → fixed: SelfCommand tests added (launcher file; no file falls back to sampo) [tree 14de83fe065e] (2026-12-01T18:34:45Z)
- (audit intent) `fm-reviewer intent/adversary/edge/operator/maintainer on the final diff (research T-7934-review): edge and maintainer findings fixed (--flag=VALUE, SelfCommand tests); test_hooks 785 OK; repo-shape, routine, lane-verb and wide-check modules OK` → approve with nits; --background and --with deferred, decision logged, follow-up T-9633 [tree a18d21f65f81] (2026-12-01T18:54:21Z)
- (audit adversary) `fm-reviewer intent/adversary/edge/operator/maintainer on the final diff (research T-7934-review): edge and maintainer findings fixed (--flag=VALUE, SelfCommand tests); test_hooks 785 OK; repo-shape, routine, lane-verb and wide-check modules OK` → ok, argv list with no shell, allow_abbrev=False, guard routing holds [tree a18d21f65f81] (2026-12-01T18:54:21Z)
- (audit edge) `fm-reviewer intent/adversary/edge/operator/maintainer on the final diff (research T-7934-review): edge and maintainer findings fixed (--flag=VALUE, SelfCommand tests); test_hooks 785 OK; repo-shape, routine, lane-verb and wide-check modules OK` → fixed, values now --flag=VALUE with a dash-value test [tree a18d21f65f81] (2026-12-01T18:54:21Z)
- (audit operator) `fm-reviewer intent/adversary/edge/operator/maintainer on the final diff (research T-7934-review): edge and maintainer findings fixed (--flag=VALUE, SelfCommand tests); test_hooks 785 OK; repo-shape, routine, lane-verb and wide-check modules OK` → ok, one call replaces three with no per-session cost [tree a18d21f65f81] (2026-12-01T18:54:21Z)
- (audit maintainer) `fm-reviewer intent/adversary/edge/operator/maintainer on the final diff (research T-7934-review): edge and maintainer findings fixed (--flag=VALUE, SelfCommand tests); test_hooks 785 OK; repo-shape, routine, lane-verb and wide-check modules OK` → fixed, SelfCommand has direct tests [tree a18d21f65f81] (2026-12-01T18:54:21Z)
- (ac 1) `python3 -m unittest plugin.tests.test_routine_close` → exit 0 · Ran 16 tests in 20.6s (4 jobs, 14 at a time; slowest: AutoVerb 3s, RoutineCalls 0s, RunRoutine 0s; cpu 14.1 s) / OK [ran] [tree a18d21f65f817106555a7881f4be06cbde67f24f] [world c30dcdb9a4] (2026-12-01T18:56:13Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree a18d21f65f81] (2026-12-01T19:02:06Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree a18d21f65f81] (2026-12-01T19:02:07Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a18d21f65f81] (2026-12-01T19:04:17Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree a18d21f65f81] (2026-12-01T19:04:18Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree a18d21f65f81] (2026-12-01T19:04:19Z)
- (audit intent) `fm audit run (cached verdict)` → ok [tree a18d21f65f81] (2026-12-01T19:04:20Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 7d353f7178ca] (2026-12-01T19:06:14Z)
- (audit adversary) `fm audit run (findings deferred to T-9644)` → ok [tree 7d353f7178ca] (2026-12-01T19:06:15Z)
- (audit edge) `fm audit run (findings deferred to T-9644)` → ok [tree 7d353f7178ca] (2026-12-01T19:06:16Z)
- (audit operator) `fm audit run (findings deferred to T-9644)` → ok [tree 7d353f7178ca] (2026-12-01T19:06:17Z)
- (audit maintainer) `fm audit run (findings deferred to T-9644)` → ok [tree 7d353f7178ca] (2026-12-01T19:06:17Z)
- (ac 1) `python3 -m unittest plugin.tests.test_routine_close` → exit 0 · Ran 18 tests in 34.1s (4 jobs, 14 at a time; slowest: AutoVerb 6s, SelfCommand 0s, RoutineCalls 0s; cpu 20.6 s; waited 6 s of 34 s wall for a slot (19%), 18 s summed over jobs) / OK [ran] [tree 7d353f7178cad6b4af03fae0ccdefc6c970c472d] [world c30dcdb9a4] (2026-12-01T19:06:39Z)
- (step 4) `python3 -m unittest plugin.tests.test_routine_close plugin.tests.test_auto_evidence plugin.tests.test_builder_wide_check plugin.tests.test_task_verbs_in_lane plugin.tests.test_rename_aliases plugin.tests.test_docs` → exit 0 · Ran 238 tests in 609.6s (69 jobs, 14 at a time; slowest: BuilderHook 24s, RenameAliases.test_nothing_but_the_shims_names_an_old_module 23s, Fences.test_a_panel_that_quits_or_hangs_never_passes 12s; cpu 106.1 s; waited 586 s of 610 s wall for a slot (96%), 6443 s summed over jobs; left free slots to others: a priority run 9 s of 610 s wall) / OK [ran] [tree 3c392b7d0152] [world c30dcdb9a4] (2026-12-02T01:21:18Z)
- (audit intent) `sampo:fm-reviewer pass, round 2` → one finish by default, the second finish (commit) needs --commit with a message; logged decision kept, no findings [tree 3c392b7d0152] (2026-12-02T01:21:28Z)
- (audit adversary) `sampo:fm-reviewer pass, round 2` → fixed: the task-option skip covers --json, -pSLUG, --project=SLUG, repeated -p and --; task prove --run/--same nested under the wide-check rule; each spelling has a test; task finish's stored verify route captured as T-9811 [tree 3c392b7d0152] (2026-12-02T01:21:29Z)
- (audit edge) `sampo:fm-reviewer pass, round 2` → fmguard reads sampo -p SLUG task evidence fail-closed (not read-only): captured as T-9812; no other edge found [tree 3c392b7d0152] (2026-12-02T01:21:30Z)
- (audit maintainer) `sampo:fm-reviewer pass, round 2` → fmauto_evidence.py is required by test_rename_aliases (a shim for every sampo module); MASTER bullet added for test_docs; doc hunks tie to the plan's docs step [tree 3c392b7d0152] (2026-12-02T01:21:32Z)
- (audit operator) `sampo:fm-reviewer pass, round 1` → one extra parse per Bash PreToolUse in _runs_wide_check; negligible, no speed claim [tree 3c392b7d0152] (2026-12-02T01:21:33Z)
- (audit intent) `sampo:fm-reviewer two rounds (intent, adversary, edge, maintainer, operator); targeted suites green: routine_close, auto_evidence, builder_wide_check, task_verbs_in_lane, rename_aliases, docs (238 tests, evidence recorded); test_run Hang failures predate this change (identical on base f2316e74e7)` → one finish by default, second needs --commit (logged decision) [tree 3c392b7d0152] (2026-12-02T01:22:48Z)
- (audit adversary) `sampo:fm-reviewer two rounds (intent, adversary, edge, maintainer, operator); targeted suites green: routine_close, auto_evidence, builder_wide_check, task_verbs_in_lane, rename_aliases, docs (238 tests, evidence recorded); test_run Hang failures predate this change (identical on base f2316e74e7)` → task-option skip covers all spellings; prove --run/--same nested; task finish verify route captured T-9811 [tree 3c392b7d0152] (2026-12-02T01:22:48Z)
- (audit edge) `sampo:fm-reviewer two rounds (intent, adversary, edge, maintainer, operator); targeted suites green: routine_close, auto_evidence, builder_wide_check, task_verbs_in_lane, rename_aliases, docs (238 tests, evidence recorded); test_run Hang failures predate this change (identical on base f2316e74e7)` → fmguard -p SLUG read-only classing fails closed, captured T-9812 [tree 3c392b7d0152] (2026-12-02T01:22:48Z)
- (audit maintainer) `sampo:fm-reviewer two rounds (intent, adversary, edge, maintainer, operator); targeted suites green: routine_close, auto_evidence, builder_wide_check, task_verbs_in_lane, rename_aliases, docs (238 tests, evidence recorded); test_run Hang failures predate this change (identical on base f2316e74e7)` → fmauto_evidence shim and MASTER bullet are required by the suite [tree 3c392b7d0152] (2026-12-02T01:22:48Z)
- (audit operator) `sampo:fm-reviewer two rounds (intent, adversary, edge, maintainer, operator); targeted suites green: routine_close, auto_evidence, builder_wide_check, task_verbs_in_lane, rename_aliases, docs (238 tests, evidence recorded); test_run Hang failures predate this change (identical on base f2316e74e7)` → one extra parse per Bash PreToolUse, negligible [tree 3c392b7d0152] (2026-12-02T01:22:48Z)
- (ac 1) `python3 -m unittest plugin.tests.test_routine_close` → exit 0 · Ran 18 tests in 24.2s (4 jobs, 14 at a time; slowest: AutoVerb 3s, RoutineCalls 0s, RunRoutine 0s; cpu 15.6 s; waited 5 s of 24 s wall for a slot (21%), 13 s summed over jobs) / OK [ran] [tree 3c392b7d0152b22fe8a45e87486973c901ddd484] [world c30dcdb9a4] (2026-12-02T02:18:18Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 3c392b7d0152] (2026-12-02T02:22:56Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 3c392b7d0152] (2026-12-02T02:22:57Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree a8f3c959904d] (2026-12-02T02:29:17Z)
- (audit intent) `fm audit run (findings deferred to T-9851)` → ok [tree a8f3c959904d] (2026-12-02T02:29:18Z)
- (audit adversary) `fm audit run (findings deferred to T-9851)` → ok [tree a8f3c959904d] (2026-12-02T02:29:19Z)
- (audit edge) `fm audit run (findings deferred to T-9851)` → ok [tree a8f3c959904d] (2026-12-02T02:29:20Z)
- (audit maintainer) `fm audit run (findings deferred to T-9851)` → ok [tree a8f3c959904d] (2026-12-02T02:29:21Z)
- (ac 1) `python3 -m unittest plugin.tests.test_routine_close` → exit 0 · Ran 18 tests in 149.1s (4 jobs, 14 at a time; slowest: AutoVerb 16s, RoutineCalls 1s, SelfCommand 1s; cpu 23.7 s; waited 20 s of 149 s wall for a slot (14%), 61 s summed over jobs) / OK [ran] [tree c0513018d984144228d3c8e1df9817e8b23aa46d] [world c30dcdb9a4] (2026-12-02T02:41:38Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 854f62038a6b] (2026-12-02T02:55:32Z)
- (audit intent) `fm audit run (findings deferred to T-9868)` → ok [tree 854f62038a6b] (2026-12-02T02:55:35Z)
- (audit adversary) `fm audit run (findings deferred to T-9868)` → ok [tree 854f62038a6b] (2026-12-02T02:55:37Z)
- (audit operator) `fm audit run (findings deferred to T-9868)` → ok [tree 854f62038a6b] (2026-12-02T02:55:38Z)
- (audit maintainer) `fm audit run (findings deferred to T-9868)` → ok [tree 854f62038a6b] (2026-12-02T02:55:39Z)
## Log
- 2026-11-29T08:30:50Z created
- 2026-11-29T23:27:43Z batched into T-8410
- 2026-12-01T16:03:28Z done in T-8410 (batch)
- 2026-12-01T16:04:04Z set status=planned
- 2026-12-01T16:04:15Z reopened: the batch close of T-8410 marked it done without its own work; split out as its own FEATURE task, still to build
- 2026-12-01T16:05:02Z planning pass: wrote interpretation, approach, criteria, steps from one model call
- 2026-12-01T16:05:16Z planning pass: scope plugin/lib/sampo/cli.py, plugin/tests/test_auto_evidence.py
- 2026-12-01T16:05:21Z lane: ~/.claude/foreman.lanes/T-7934 on foreman/T-7934
- 2026-12-01T16:05:24Z focused
- 2026-12-01T16:05:24Z predicted from its closes: 40 min, 1 attempt(s)
- 2026-12-01T16:10:59Z scope widened: plugin/lib/sampo/auto_evidence.py holds the routine (its calls and the stop-on-refusal runner); cli.py only wires the task auto verb to it
- 2026-12-01T16:37:18Z blocked: Blocked on the parser lease: cli.py::_build_parser (and build_parser/_parser_for) has been leased by sessions e43fecc5 and 8bdf968d in turn (T-3111, T-5121, T-9571, T-7943) for about 50 min, so the one-line 'auto' registration (help entry + tadd) cannot be written. Done and kept in the lane: plugin/lib/sampo/auto_evidence.py, plugin/tests/test_auto_evidence.py (RoutineCalls and RunRoutine pass, 6 tests), the cmd_task dispatch branch, step 1 evidence. Still to do: register the verb, run the full test_auto_evidence suite (AutoVerb tests red until then), refusal run (step 3), fm repeats dismiss 959ac901fd62b90a (step 4), then finish. Unblock with sampo task unblock T-7934 once the parser lease is free.
- 2026-12-01T16:38:29Z unblocked
- 2026-12-01T16:38:31Z focused
- 2026-12-01T16:50:14Z scope widened: plugin/tests/test_routine_close.py holds this routine's tests. I had overwritten plugin/tests/test_auto_evidence.py (the committed T-3501 suite, unrelated) and restored it from HEAD; it passes 8/8 under the plan verify
- 2026-12-01T16:50:16Z criterion 1 verify: `python3 -m unittest plugin.tests.test_lanepilot_trigger` → `python3 -m unittest plugin.tests.test_routine_close`
- 2026-12-01T16:50:59Z set scope=['plugin/lib/sampo/cli.py', 'plugin/lib/sampo/auto_evidence.py', 'plugin/tests/test_routine_close.py']
- 2026-12-01T16:51:11Z set scope=['plugin/lib/sampo/cli.py', 'plugin/lib/sampo/auto_evidence.py', 'plugin/tests/test_routine_close.py', 'MASTER.md']
- 2026-12-01T16:52:43Z done
- 2026-12-01T16:52:55Z committed 5e7c5a59af (5 files)
- 2026-12-01T16:53:13Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T17:53:55Z left out of a merge train: its merge turns the repo-shape classes red (test_docs.PluginFiles, test_rename_aliases.RenameAliases, test_run.EnvClassified)
- 2026-12-01T17:57:06Z land: parked: its merge turns the repo-shape classes red (test_docs.PluginFiles, test_rename_aliases.RenameAliases, test_run.EnvClassified)
- 2026-12-01T18:09:29Z scope: plugin/tests/test_task_verbs_in_lane.py gets the builder-lane auto refusal test (the guard fix from the intent review)
- 2026-12-01T18:14:01Z scope: plugin/lib/sampo/hooks.py: _runs_wide_check follows task auto's --run like task evidence's (the adversary review's bypass)
- 2026-12-01T18:14:11Z scope: plugin/tests/test_builder_wide_check.py gets the task-auto wide-check case (the adversary review)
- 2026-12-01T18:55:11Z done
- 2026-12-01T18:55:30Z committed de2124243c (7 files)
- 2026-12-01T18:55:50Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T19:53:59Z left out of a merge train: its merge turns the repo-shape classes red (test_rename_aliases.RenameAliases)
- 2026-12-01T19:54:00Z land: parked: its merge turns the repo-shape classes red (test_rename_aliases.RenameAliases)
- 2026-12-02T00:34:56Z set scope=['plugin/lib/sampo/cli.py', 'plugin/lib/sampo/auto_evidence.py', 'plugin/tests/test_routine_close.py', 'MASTER.md', 'plugin/lib/fmauto_evidence.py']
- 2026-12-02T00:34:59Z scope: plugin/lib/fmauto_evidence.py — the shim every sampo/*.py module needs (test_rename_aliases, T-2748); this is the land's red_after_merge fix
- 2026-12-02T00:41:50Z set scope=['plugin/lib/sampo/cli.py', 'plugin/lib/sampo/auto_evidence.py', 'plugin/tests/test_routine_close.py', 'MASTER.md', 'plugin/lib/fmauto_evidence.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_builder_wide_check.py']
- 2026-12-02T00:41:54Z scope: hooks.py + test_builder_wide_check.py — audit adversary: the wide-check guard's task-parser skip misses --json, -pSLUG, --project=SLUG and repeated -p (it predates this diff for --json); fixed with a test per spelling
- 2026-12-02T01:22:14Z follow-ups settled: f-3e5072d4 dropped
- 2026-12-02T01:22:15Z follow-ups settled: f-92896214 dropped
- 2026-12-02T01:23:56Z done
- 2026-12-02T01:24:29Z committed 692bafb2c9 (4 files)
- 2026-12-02T02:17:51Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T02:33:57Z land: parked: conflicts with foreman/build: plugin/lib/sampo/cli.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-12-02T02:39:01Z lane pilot: a headless agent resolved the merge conflict; it returns to the review
- 2026-12-02T04:26:13Z merged foreman/T-7934 in merge train
- 2026-12-02T04:26:24Z lane removed: ~/.claude/foreman.lanes/T-7934
## Follow-ups captured
- [dropped: filed as T-9811 (the same finding)] FEATURE: Wide-check guard: task finish runs each open criterion's stored verify command, a route past the builder refusal (T-7934 review) (f-3e5072d4 folded)
- [dropped: filed as T-9812 (the same finding)] FEATURE: fmguard _reads_only_seg: sampo -p SLUG task evidence/prove is not classed read-only (fails closed; T-7934 review, edge) (f-92896214 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-7937 [FEATURE M, planned, 4 steps] Automate the routine run 2x in 2 sessions: git diff --stat … → sampo task show … → sampo…
- T-8447 [FEATURE M, blocked, 8 steps] Batch: Automate the routine run 5x in 2 sessio…; Automate the routine run 4x in 2 sessio…; Automate the routine run 2x …
- T-8410 [FEATURE M, done, 5 steps] Batch: Make the script `plan_4*.sh` a sampo ve…; Make the script `close_4*.sh` a sampo v…; Make the script `plan*.py` a… — lesson: T-77…
- decision 2026-11-30: [confidence: 80%] Eight routine keys dismissed as not worth a command (T-8447)
- the similar finished task took 5 steps
- start here (files T-8410 touched): plugin/tests/test_finish_refusal_round.py, plugin/tests/test_zz_probe.py
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_baseline_close.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/cli.py; re-ground the plan against them before editing
## Lessons
- A plan's verify file name can collide with a committed suite; check ls plugin/tests before writing a new test file
- A new sampo module needs its fm shim and its MASTER bullet: test_rename_aliases and test_docs go red without them (the land's red_after_merge)
## Files touched
- plugin/lib/sampo/auto_evidence.py
- plugin/tests/test_auto_evidence.py
- plugin/lib/sampo/cli.py
- plugin/tests/test_routine_close.py
- MASTER.md
- CHANGELOG.md
- plugin/tests/test_task_verbs_in_lane.py
- plugin/lib/sampo/hooks.py
- plugin/tests/test_builder_wide_check.py
- plugin/lib/fmauto_evidence.py
- docs/map/files-lib-3.md
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
