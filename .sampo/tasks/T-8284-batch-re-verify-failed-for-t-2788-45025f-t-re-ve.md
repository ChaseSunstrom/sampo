---
id: T-8284
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/reverify.py]
depends_on: [T-2788, T-2886, T-3285, T-4096, T-4100, T-5236, T-5594]
source: discovered
created: 2026-11-29T23:25:13Z
updated: 2026-12-03T06:31:49Z
asked: derived
batch: [T-4557, T-6913, T-6914, T-6915, T-6916, T-7644, T-7645, T-7646]
planned_by: run-plan
plan_verify: [python3 plugin/tests/run.py test_lane_train -k shape_run]
lane_branch: foreman/T-8284
base: 02125930595c0c2fbbcc3c3df9fa04e8702f43f7
base_tree: 3637de06aeb9b112ae389784a80ef2c2268dcd34
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-30T03:19:21Z
plan0_scope: [plugin/lib/sampo/reverify.py]
builder_model: haiku
run_kept: ~/.claude/foreman.lanes/T-8284
paused_tree: 126514035e0262482f2b9c4d6d9e2001ea6be140
parked_tip: 02125930595c0c2fbbcc3c3df9fa04e8702f43f7
parked_for: T-9773
builder: 2026-12-03T06:31:49Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# Batch: Re-verify failed for T-2788 (45025f): t…; Re-verify failed for T-5594 (14c641): p…; Re-verify failed for T-3285 …
## Raw request
> T-4557: Re-verify failed for T-2788 (45025f): test -f… (now ✗ exit 1 · (no output); queued by 84f5bb306… The Foreman Code page names --no-review and the review it skips (T-4388))
> T-6913: Re-verify failed for T-5594 (14c641): python3 plugin/tests/run.py test_builder -k… (now ✗ exit 1 · run.py: no test matches test_builder with -k test_the_launch_prompt_opens_with_read_and_lane_start; queued by 21e26de94… A lane whose auto start was refused still runs its own task's plan verbs (task set, ac, step, show, block), a plain com…)
> T-6914: Re-verify failed for T-3285 (1a7a02): python3 plugin/tests/run.py test_lanes (now ✗ exit 1 · Ran 169 tests in 21.6s (131 jobs, 16 at a time; slowest: Land 5s, LaneSay 3s, LoadGates 2s; cpu 88.3 s; waited 5 s of 22 s wall for a slot (24%), 5 s summed over jobs); 555 more green in the cache / FAILED (4 classes: test_lanes…; queued by 1980a1ced… Fix review findings, round 1 (T-5241))
> T-6915: Re-verify failed for T-5236 (f19a30): python3 plugin/tests/run.py test_wired_verbs… (now ✗ exit 1 · run.py: no test matches test_wired_verbs; queued by f4ff0a5d5… Throughput watchdog: each 30 min an outcome (builder-done to on trunk, median and p90 hours, lanes landed an hour) and …)
> T-6916: Re-verify failed for T-5236 (861e35): python3 plugin/tests/run.py test_wired_verbs (now ✗ exit 1 · run.py: no test matches test_wired_verbs; queued by f4ff0a5d5… Throughput watchdog: each 30 min an outcome (builder-done to on trunk, median and p90 hours, lanes landed an hour) and …)
> T-7644: Re-verify failed for T-2886 (6de57f): FOREMAN_NO_TEST_CACHE=1 timeout 900 python3… (now ✗ exit 1 · Ran 329 tests in 29.9s (104 jobs, 16 at a time; slowest: ParallelEndpoints.test_grow_still_refuses_a_store_another_funnel_holds_at_the_start 5s, Night.test_a_night_records_the_tasks_the_queue_closed_and_the_digest_says_so 5s, Ni…; queued by 796a46777… Ward head fix round: sensitive projects never exported by exam, headless never asked, redact_local at inference, failur…)
> T-7645: Re-verify failed for T-4100 (9b822f): FOREMAN_STATE=$(mktemp -d) python3… (now ✗ exit 1 · Ran 15 tests in 17.4s (15 jobs, 16 at a time; slowest: Unreadable.test_a_new_reader_of_the_list_must_be_classified 8s, Unreadable.test_every_damage_mode_is_refused_by_the_cli_and_the_file_is_kept 0s, Unreadable.test_local_reader…; queued by a8ccc08bd… Ward head review fixes: classify wardhead as a strict list reader, capture every family's misses with short titles, enf…)
> T-7646: Re-verify failed for T-4096 (5a561f): python3 plugin/tests/run.py test_private_terms (now ✗ exit 1 · Ran 15 tests in 16.5s (15 jobs, 16 at a time; slowest: Unreadable.test_a_new_reader_of_the_list_must_be_classified 8s, Unreadable.test_private_add_and_rm_never_overwrite_a_damaged_list_and_list_says_so 0s, Unreadable.test_a_term…; queued by a8ccc08bd… Ward head review fixes: classify wardhead as a strict list reader, capture every family's misses with short titles, enf…)
## Interpretation
Reading 1: do T-4557, T-6913, T-6914, T-6915, T-6916, T-7644, T-7645, T-7646 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8284. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-4557: Re-verify failed for T-2788 (45025f): test -f… works — verify with `python3 plugin/tests/run.py test_site -k CodePageCoversFmCode`
- [ ] T-6913: Re-verify failed for T-5594 (14c641): python3 plugin/tests/run.py test_builder -k… works — verify with `python3 plugin/tests/run.py test_builder -k test_the_launch_prompt_opens_with_read_and_lane_start`
- [ ] T-6914: Re-verify failed for T-3285 (1a7a02): python3 plugin/tests/run.py test_lanes works — verify with `python3 plugin/tests/run.py test_lanes`
- [ ] T-6915: Re-verify failed for T-5236 (f19a30): python3 plugin/tests/run.py test_wired_verbs… works — verify with `python3 plugin/tests/run.py test_wired_verbs`
- [ ] T-6916: Re-verify failed for T-5236 (861e35): python3 plugin/tests/run.py test_wired_verbs works — verify with `python3 plugin/tests/run.py test_wired_verbs`
- [ ] T-7644: Re-verify failed for T-2886 (6de57f): FOREMAN_NO_TEST_CACHE=1 timeout 900 python3… works — verify with `FOREMAN_NO_TEST_CACHE=1 timeout 900 python3 plugin/tests/run.py test_ward`
- [ ] T-7645: Re-verify failed for T-4100 (9b822f): FOREMAN_STATE=$(mktemp -d) python3… works — verify with `FOREMAN_STATE=$(mktemp -d) python3 plugin/tests/run.py test_ward -k Unreadable`
- [ ] T-7646: Re-verify failed for T-4096 (5a561f): python3 plugin/tests/run.py test_private_terms works — verify with `python3 plugin/tests/run.py test_private_terms`
## Non-goals
## Approach (options → choice → why)
1. use what exists: fix each red by its own cause, using the exact commands in the queue: test_builder -k test_the_launch_prompt_opens_with_read_and_lane_start, test_private_terms and the test_lanes classes; fails if: causes are shared, so fixing one hides another. 2. do less: fix only the commands the queue names and rerun; likely outcome: about half stay red because their causes are in other modules. 3. re-verify from the full log: read each truncated command in full before writing its criterion; fails if: the log truncates the module name too. Choice 1 (60%): the queue gives exact commands for most members. T-7644 and T-7645 are truncated, so test_ward is inferred from the output and must be confirmed from the log before the run.
## Risks and rollback
Blast radius (sampo graph blast): unknown, no co-change history for plugin/lib/sampo/reverify.py.
## Execution prompt
## Steps
1. [x] T-4557: Re-verify failed for T-2788 (45025f): test -f…
2. [x] T-6913: Re-verify failed for T-5594 (14c641): python3 plugin/tests/run.py test_builder -k…
3. [ ] T-6914: Re-verify failed for T-3285 (1a7a02): python3 plugin/tests/run.py test_lanes  <- CURRENT
4. [x] T-6915: Re-verify failed for T-5236 (f19a30): python3 plugin/tests/run.py test_wired_verbs…
5. [x] T-6916: Re-verify failed for T-5236 (861e35): python3 plugin/tests/run.py test_wired_verbs
6. [x] T-7644: Re-verify failed for T-2886 (6de57f): FOREMAN_NO_TEST_CACHE=1 timeout 900 python3…
7. [x] T-7645: Re-verify failed for T-4100 (9b822f): FOREMAN_STATE=$(mktemp -d) python3…
8. [x] T-7646: Re-verify failed for T-4096 (5a561f): python3 plugin/tests/run.py test_private_terms
## Resume here
## Docs impact
## Verification evidence
- (ac 8) `timeout 600 python3 plugin/tests/run.py test_private_terms 2>&1 | tail -40` → exit 0 · Ran 21 tests in 31.6s (17 jobs, 16 at a time; slowest: Unreadable.test_a_new_reader_of_the_list_must_be_classified 12s, PrivateTerms 1s, Unreadable.test_every_damage_mode_is_refused_by_the_cli_and_the_file_is_kept 1s; cpu 33.7 s; waited 6 s of 32 s wall for a slot (18%), 47 s summed over jobs) / OK [ran] [tree 3637de06aeb9] [world c30dcdb9a4] (2026-11-30T03:22:19Z)
- (step 1) `timeout 600 python3 plugin/tests/run.py test_private_terms 2>&1 | tail -40` → exit 0 · Ran 21 tests in 31.6s (17 jobs, 16 at a time; slowest: Unreadable.test_a_new_reader_of_the_list_must_be_classified 12s, PrivateTerms 1s, Unreadable.test_every_damage_mode_is_refused_by_the_cli_and_the_file_is_kept 1s; cpu 33.7 s; waited 6 s of 32 s wall for a slot (18%), 47 s summed over jobs) / OK [ran] [tree 3637de06aeb9] [world c30dcdb9a4] (2026-11-30T03:22:19Z)
- (step 1) `test -f /tmp/claude-1000/-home-~--claude-foreman/46d2c60e-5e7f-5a7c-8611-d13c130ac8c2/scratchpad/directions-v2/12-forge-illustrated/_review/final.md` → ✗ exit 1 · (no output) [ran] [tree 126514035e02] [world c30dcdb9a4] (2026-11-30T03:26:39Z)
- (step 2) `python3 plugin/tests/run.py test_builder -k test_the_launch_prompt_reads_the_brief_and_names_no_start` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: Brief 0s; cpu 1.5 s) / OK [ran] [tree 126514035e02] [world c30dcdb9a4] (2026-11-30T03:26:42Z)
- (step 4) `python3 plugin/tests/run.py test_wired -k WiredVerb` → exit 0 · Ran 3 tests in 37.8s (3 jobs, 16 at a time; slowest: WiredVerb.test_an_unknown_module_is_an_error_not_an_empty_list 28s, WiredVerb.test_plain_output_one_row_per_line 13s, WiredVerb.test_verb_runs_on_the_real_tree_and_every_row_is_a_real_definition 13s; cpu 48.9 s; waited 13 s of 38 s wall for a slot (34%), 30 s summed over jobs) / OK [ran] [tree 126514035e02] [world c30dcdb9a4] (2026-11-30T03:27:23Z)
- (step 5) `python3 plugin/tests/run.py test_wired -k WiredVerb` → exit 0 · Ran 3 tests in 28.3s (3 jobs, 16 at a time; slowest: WiredVerb.test_an_unknown_module_is_an_error_not_an_empty_list 26s, WiredVerb.test_plain_output_one_row_per_line 15s, WiredVerb.test_verb_runs_on_the_real_tree_and_every_row_is_a_real_definition 14s; cpu 44.6 s) / OK [ran] [tree 126514035e02] [world c30dcdb9a4] (2026-11-30T03:27:53Z)
- (step 6) `FOREMAN_NO_TEST_CACHE=1 timeout 900 python3 plugin/tests/run.py test_ward` → exit 0 · Ran 63 tests in 115.9s (9 jobs, 16 at a time; slowest: Hook 3s, Run 3s, Export 1s; cpu 5.9 s; waited 114 s of 116 s wall for a slot (98%), 239 s summed over jobs) / OK [ran] [tree 126514035e02] [world c30dcdb9a4] (2026-11-30T03:29:50Z)
- (step 7) `python3 plugin/tests/run.py test_private_terms -k Unreadable` → exit 0 · Ran 15 tests in 16.7s (15 jobs, 16 at a time; slowest: Unreadable.test_a_new_reader_of_the_list_must_be_classified 12s, Unreadable.test_every_damage_mode_is_refused_by_the_cli_and_the_file_is_kept 0s, Unreadable.test_private_add_and_rm_never_overwrite_a_damaged_list_and_list_says_so 0s; cpu 14.9 s; waited 15 s of 17 s wall for a slot (88%), 109 s summed over jobs) / OK [ran] [tree 126514035e02] [world c30dcdb9a4] (2026-11-30T03:30:09Z)
- (step 8) `python3 plugin/tests/run.py test_private_terms` → exit 0 · Ran 0 tests in 14.6s (1 jobs, 16 at a time; slowest: ; cpu 12.6 s); 20 more green in the cache; joined 1 class from a run beside this one (test_private_terms.TrackedTree: 1 of this run's tests) / OK [ran] [tree 126514035e02] [world c30dcdb9a4] (2026-11-30T03:30:29Z)
- (step 8) `python3 plugin/tests/run.py test_private_terms` → exit 0 · Ran 1 tests in 29.0s (1 jobs, 16 at a time; slowest: TrackedTree 0s; cpu 19.2 s); 20 more green in the cache / OK [ran] [tree 126514035e02] [world c30dcdb9a4] (2026-11-30T03:30:39Z)
- (step 3) `python3 plugin/tests/run.py test_lanes` → ✗ exit 1 · Ran 6 tests in 89.2s (6 jobs, 16 at a time; slowest: Land 24s, BriefOversizeRefused 1s, LaneList 1s; cpu 39.2 s; waited 45 s of 89 s wall for a slot (50%), 117 s summed over jobs); 965 more green in the cache / FAILED (1 classes: test_lanes.BriefOversizeRefused) [ran] [tree 126514035e02] [world c30dcdb9a4] (2026-11-30T03:35:33Z)
- (step 1) `python3 plugin/tests/run.py test_site -k CodePageCoversFmCode` → exit 0 · Ran 1 tests in 5.6s (1 jobs, 16 at a time; slowest: CodePageCoversFmCode 0s; cpu 1.7 s) / OK [ran] [tree 126514035e02] [world c30dcdb9a4] (2026-11-30T21:24:59Z)
## Log
- 2026-11-29T23:25:13Z created
- 2026-11-30T02:54:04Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T02:54:24Z planning pass: scope plugin/lib/sampo/reverify.py
- 2026-11-30T03:19:19Z lane: ~/.claude/foreman.lanes/T-8284 on foreman/T-8284
- 2026-11-30T03:19:21Z focused
- 2026-11-30T03:19:21Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-30T03:34:12Z blocked: Batch of 8 re-verifies: 7 green (T-4557 ✗: its check is a /tmp scratch file gone after reboot; T-6913/T-6915/T-6916/T-7644/T-7645/T-7646 green at stale names, see evidence). Blocked on test_lanes: BriefOversizeRefused is red (stale brief survives an oversize refusal, T-8158 review); its fix is the active T-8486 (focused 01:05, not on trunk), so this lane does not duplicate it. Fixed here: LaneRecovery full-autonomy test now writes the builder brief a real lane has (T-8158 exists-check). Resume after T-8486 lands: rerun test_lanes, then the batch.
- 2026-11-30T04:00:38Z reopened: its dependencies are closed
- 2026-11-30T21:22:19Z focused
- 2026-11-30T21:24:48Z criterion 1 verify: `python3 plugin/tests/run.py test_foreman_page -k no_review` → `python3 plugin/tests/run.py test_site -k CodePageCoversFmCode`
- 2026-11-30T21:36:44Z blocked: Blocked on step 3 (test_lanes): BriefOversizeRefused is red (a stale brief survives an oversize refusal). Its fix is T-8486, still uncommitted in its lane and not on main, so this lane does not duplicate it. Steps 1, 2 and 4-8 are green: step 1's check is now test_site -k CodePageCoversFmCode (the old test -f was a /tmp file gone after reboot). The lane's uncommitted test_lanes.py change (a brief fixture in LaneRecovery) passes. Re-run the batch once T-8486 is on main. (revisit when plugin/tests/test_lanes.py changes @63eebc92762f)
- 2026-12-03T06:27:40Z lane removed: ~/.claude/foreman.lanes/T-8284 (branch foreman/T-8284 kept: not merged)
- 2026-12-03T06:28:49Z unblocked
- 2026-12-03T06:31:49Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8284.builder.md
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6804 [FIX M, done, 8 steps] Batch: Re-verify failed for T-3333 (a6202a): p…; Re-verify failed for T-3929 (7e0bbb): p…; Re-verify failed for T-3929 … — lesson: Land tes…
- T-6740 [PERFORMANCE M, blocked, 6 steps] Batch: PERF: what still makes one edit rerun h…; PERF: the suite's slowest classes hold …; A lease on cli._build_parser…
- T-8276 [FIX M, done, 8 steps] Batch: Sampo task step ID list adds a step nam…; Sampo lane rm ignores --dry: 'sampo lan…; T-6925 is status done while … — lesson: a cherry…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- similar finished tasks took 8–8 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
