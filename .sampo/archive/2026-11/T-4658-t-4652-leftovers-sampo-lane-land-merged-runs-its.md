---
id: T-4658
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-14T15:39:34Z
updated: 2026-11-15T08:47:24Z
builder_model: haiku
base: bee9e85f6ca689783f58fbf56513052eccf12ce9
base_tree: aefb130dc797611bb604439b43b90526ac9b023a
predict_minutes: 34
predict_attempts: 1
plan0_at: 2026-11-14T18:32:15Z
plan0_scope: []
builder_returned: 2026-11-15T00:36:08Z
lane_stop: merged 2026-11-15T03:29:20Z
lane_verified: 0ce598a17e117d1dd63ab9b78e2fdc29b2e9766a
verified: strong
unproven: [docs]
---
# T-4652 leftovers: sampo lane land --merged runs its gate with no machine check first;…
## Raw request
> T-4652 leftovers: sampo lane land --merged runs its gate with no machine check first; doctor.check_disk sizes what could be freed for up to 10 s on every fail-level refusal (a cheaper count would do for a refusal); the late path matches doctor's 'FAIL  disk' line by pattern, with nothing tying the pattern to doctor's real output (a shared constant would)
## Interpretation
Reading 1 (chosen): three leftovers of T-4652 (landed today: train.machine_stop, _machine_only, _machine_refusal refuse a train on a full disk before any merge or test; read them in plugin/lib/sampo/train.py first). (a) 'sampo lane land --merged' still runs its gate with no machine check first: call the same machine_stop before its gate. (b) doctor.check_disk sizes what could be freed for up to 10 s on every fail-level refusal: a refusal needs only the free figure, so the sizing is skipped (or bounded to 1 s) when the caller only wants the verdict; the full 'could free' line stays for sampo doctor itself. (c) the late path matches doctor's 'FAIL  disk' line by a pattern nothing ties to doctor's real output: one shared constant or function builds the line and the matcher uses it, with a test that fails if they drift. Reading 2 (ruled out): fold all machine checks into doctor only; the train needs its verdict before the 95-minute gate, which T-4652 already built.
## Assumptions (confidence)
## Acceptance criteria
- [x] land --merged refuses a failing machine before any gate, the refusal's disk check skips the slow sizing, and the late matcher is tied to doctor's own line — verify with `python3 plugin/tests/run.py test_train_machine_first test_disk_pressure`
## Non-goals
No change to the 5 GB fail level or to what tidy frees; the rules file is not touched.
## Approach (options → choice → why)
1) use what exists: train.machine_stop and its test module test_train_machine_first, doctor.check_disk and test_disk_pressure, lanes' land --merged path. Measure: a failing test per leftover first: land --merged with a fake full disk refuses before any gate command runs; check_disk in verdict mode returns under 1 s with a slow sizer stubbed; the matcher test built from doctor's own line. Likely outcome: about 40 lines over three files; fails if: land --merged shares no code path with the train's start (then call machine_stop at its top and say so). 2) only (a). Likely outcome: the costly case fixed; fails if: the drift in (c) breaks the late path silently. 3) do less: tests only as pins. Likely outcome: documents the gaps; fails if: they stay. Choice 1 (85%).
## Risks and rollback
Risk: land --merged refuses where it ran before (only on a machine doctor already fails). Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] three failing tests; the three changes; test_train_machine_first, test_disk_pressure and the lane landing module green; map note if a function is added
## Resume here
<!-- auto -->
- 2026-11-14T18:37:11Z steps 1/1 done
- git: worktree-agent-a2390713976ee7a45; 4 uncommitted: plugin/lib/sampo/doctor.py, plugin/lib/sampo/train.py, plugin/tests/test_disk_pressure.py, plugin/tests/test_train_machine_first.py
- touched since last checkpoint: plugin/tests/test_disk_pressure.py, plugin/lib/sampo/doctor.py, plugin/lib/sampo/train.py, plugin/tests/test_train_machine_first.py
## Docs impact
docs/map/files-lib-4.md (machine_stop and check_disk lines).
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_train_machine_first` → ✗ exit 1 · Ran 9 tests in 8.5s (4 jobs, 8 at a time; slowest: MachineFirst 2s, MachineStopVerdict 2s, SweepFirst 1s; cpu 9.1 s) / FAILED (3 classes: test_train_machine_first.MachineStopVerdict, test_train_machine_first.SweepFirst, test_train_machine_first.MachineLine) [ran] [tree 3aa1a1a5b808] [world c30dcdb9a4] (2026-11-14T18:34:13Z)
- (step 1) `python3 plugin/tests/run.py test_train_machine_first test_disk_pressure` → ✗ exit 1 · Ran 50 tests in 7.4s (11 jobs, 8 at a time; slowest: MachineFirst 3s, TidyLists 2s, FinishedLanes 2s; cpu 11.5 s) / FAILED (1 classes: test_train_machine_first.MachineLine) [ran] [tree 124f141338ce] [world c30dcdb9a4] (2026-11-14T18:35:33Z)
- (ac 1) `python3 plugin/tests/run.py test_train_machine_first test_disk_pressure` → ✗ exit 1 · Ran 15 tests in 9.9s (5 jobs, 8 at a time; slowest: MachineFirst 3s, NoRealDisk 1s, SweepFirst 1s; cpu 7.4 s); 35 more green in the cache / FAILED (1 classes: test_train_machine_first.MachineFirst) [ran] [tree 392f1b6f81c4] [world c30dcdb9a4] (2026-11-14T18:35:48Z)
- (ac 1) `python3 plugin/tests/run.py test_train_machine_first test_disk_pressure` → exit 0 · Ran 11 tests in 41.5s (3 jobs, 8 at a time; slowest: MachineFirst 5s, NoRealDisk 1s, SweepFirst 1s; cpu 8.3 s; waited 32 s of 42 s wall for a slot (77%), 89 s summed over jobs); 39 more green in the cache / OK [ran] [tree 891c28314221] [world c30dcdb9a4] (2026-11-14T18:36:35Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_train_machine_first test_disk_pressure` → exit 0 · Ran 50 tests in 2.9s (11 jobs, 8 at a time; slowest: MachineFirst 2s, TidyLists 2s, ApplySafety 1s; cpu 6.8 s) / OK [ran] [tree 891c28314221] [world c30dcdb9a4] (2026-11-14T18:36:42Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_land_merged test_land_empty_lane test_close_fields_tail test_lane_land` → exit 0 · Ran 78 tests in 25.3s (61 jobs, 8 at a time; slowest: Land.test_ships_after_each_train 13s, Land.test_urgent_lanes_land_first_then_performance_then_the_users_asks_then_the_rest 10s, Restart.test_no_change_or_nothing_left_never_restarts_and_no_background_skips_the_exec 10s; cpu 93.1 s) / OK [ran] [tree 891c28314221] [world c30dcdb9a4] (2026-11-14T18:37:10Z)
- (step 1) `python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv` → exit 0 · Ran 272 tests in 50.2s (147 jobs, 8 at a time; slowest: PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 29s, Fences.test_a_panel_that_quits_or_hangs_never_passes 23s, Outward.test_schedulers_and_guarded_tools_defer 12s; cpu 148.9 s; waited 12 s of 50 s wall for a slot (25%), 22 s summed over jobs); 305 more green in the cache / OK [ran] [tree e458eb82c9ed] [world c30dcdb9a4] (2026-11-14T18:38:47Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_train_machine_first test_disk_pressure` → exit 0 · Ran 50 tests in 4.0s (11 jobs, 8 at a time; slowest: MachineFirst 3s, TidyLists 2s, FinishedLanes 2s; cpu 7.6 s) / OK [ran] [tree 80f99e86858c] [world c30dcdb9a4] (2026-11-14T18:39:02Z)
- (audit self) `train.py and doctor.py diff read from the main checkout: doctor.result_line renders every row and the train's two matchers are built from it; check_disk(verdict=True) returns free space and level with nothing sized; land --merged calls machine_stop before its gate when a merged lane waits` → pass: test_train_machine_first and test_disk_pressure 50 tests green uncached, three red first [tree 1b85d8da7087] (2026-11-14T18:42:07Z)
- (audit intent) `asked: the three leftovers of T-4652` → pass: all three [tree 1b85d8da7087] (2026-11-14T18:42:07Z)
- (audit edge) `a full disk with only empty lanes waiting (no check, their removal frees space), a full disk with a merged lane waiting (refused before the empty lanes are dropped: the refusal names sampo tidy)` → pass with that order noted [tree 1b85d8da7087] (2026-11-14T18:42:07Z)
- (step 2) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_disk_pressure test_doctor test_train_machine_first test_lane_train test_lane_bytecode test_tidy` → exit 0 · Ran 304 tests in 44.4s (131 jobs, 8 at a time; slowest: Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 10s, ViewsRepair 9s, StalePlans.test_an_untracked_scope_file_newer_than_the_plan_flags_a_replan_until_a_log_line_says_it_was_reread 9s; cpu 110.1 s; waited 41 s of 44 s wall for a slot (92%), 98 s summed over jobs) / OK [ran] [tree 6acf828ce7a8] [world c30dcdb9a4] (2026-11-15T00:34:40Z)
- (step 2) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv` → exit 0 · Ran 496 tests in 65.4s (212 jobs, 8 at a time; slowest: PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 37s, Fences.test_a_panel_that_quits_or_hangs_never_passes 33s, Outward.test_schedulers_and_guarded_tools_defer 11s; cpu 162.6 s; waited 61 s of 65 s wall for a slot (93%), 121 s summed over jobs) / OK [ran] [tree 6acf828ce7a8] [world c30dcdb9a4] (2026-11-15T00:35:48Z)
- (audit self) `merge of the trunk into the lane read from the builder's report: the one conflict in doctor.check_disk keeps the verdict early return and takes (freed, kept) from the trunk for both figures` → pass: test_disk_pressure test_doctor test_train_machine_first test_lane_train test_lane_bytecode test_tidy 304 tests and the shape modules 496 tests green in the lane after the merge [tree 1a4e46321ae8] (2026-11-15T00:36:16Z)
- `python3 plugin/tests/run.py test_train_machine_first test_disk_pressure` → ✗ exit 1 · Ran 52 tests in 15.4s (12 jobs, 8 at a time; slowest: MachineFirst 3s, TidyLists 2s, MachineStopVerdict 2s; cpu 16.1 s) / FAILED (4 classes: test_disk_pressure.DoctorNamesReclaimables, test_train_machine_first.SweepFirst, test_train_machine_first.MachineStopVerdict, test_train_machine_first.MachineLine) (start tree + this task's tests) [ran] [tree 8b7c5996a883] [world c30dcdb9a4] (2026-11-15T04:32:31Z)
- `python3 plugin/tests/run.py test_train_machine_first test_disk_pressure` → exit 0 · Ran 8 tests in 13.4s (1 jobs, 8 at a time; slowest: FinishedLanes 3s; cpu 7.6 s); 44 more green in the cache / OK [ran] [tree 8b7c5996a883] [world c30dcdb9a4] (2026-11-15T04:32:31Z)
- (ac 1) `python3 plugin/tests/run.py test_train_machine_first test_disk_pressure` → exit 0 · reused: the same command passed on this tree and world at 2026-11-15T04:32:31Z [ran] [tree 8b7c5996a883] [world c30dcdb9a4] (2026-11-15T04:32:39Z)
- (audit intent) `merged in train p after its lane merged the trunk (one conflict in doctor.check_disk, both sides kept); train.py and doctor.py diff read before the first train` → land --merged checks the machine before its gate, a disk refusal sizes nothing, the late matcher is built from doctor's own line [tree 8b7c5996a883] (2026-11-15T04:32:39Z)
- (audit edge) `merged in train p after its lane merged the trunk (one conflict in doctor.check_disk, both sides kept); train.py and doctor.py diff read before the first train` → a full disk with a merged lane waiting is refused before the empty lanes are dropped (noticed, captured) [tree 8b7c5996a883] (2026-11-15T04:32:39Z)
- (audit adversary) `merged in train p after its lane merged the trunk (one conflict in doctor.check_disk, both sides kept); train.py and doctor.py diff read before the first train` → the guard files in this lane's diff (fmguard.py and its two test modules) are the trunk's own commits brought in by the merge, unchanged by this task (git diff of the lane's own commits touches train.py, doctor.py, their tests and one docs line); nothing in this task changes what the guard allows [tree 8b7c5996a883] (2026-11-15T04:32:39Z)
- (audit self) `merged in train p after its lane merged the trunk (one conflict in doctor.check_disk, both sides kept); train.py and doctor.py diff read before the first train` → no findings [tree 8b7c5996a883] (2026-11-15T04:32:39Z)
## Log
- 2026-11-14T15:39:34Z created
- 2026-11-14T18:31:19Z planned: it has criteria and steps
- 2026-11-14T18:31:20Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4658.builder.md
- 2026-11-14T18:32:15Z focused
- 2026-11-14T18:32:15Z predicted from its closes: 34 min, 1 attempt(s)
- 2026-11-14T18:39:21Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-15T00:36:08Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-15T03:29:20Z merged worktree-agent-a2390713976ee7a45 in merge train
- 2026-11-15T03:29:26Z land: close refused: T-4658 not finished, nothing ran:; audit missing: adversary (security-sensitive: plugin/lib/fmguard.py, plugin/tests/test_guard_evasions.py, plugin/tests/test_guard_overrefusal.py); record it in this close: --lens "adversary: <what you tried and what held>"; its lane is kept @ 2ede90a22227 c66de9bf9 7c834cd56fa9
- 2026-11-15T04:15:38Z verified: the full suite is green on 5e0699c45, which contains 0ce598a17
- 2026-11-15T04:32:53Z done
- 2026-11-15T08:47:24Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a2390713976ee7a45
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4652 [FIX S, done, 1 steps] A merge train ran its whole base gate (about 95 minutes on 2026-11-14, five lanes) and… — lesson: A check whose result depends only on the …
- T-4596 [FIX M, done, 2 steps] FIX: 55 lanes hold tasks still 'active' though their work is on the trunk: a hand train… — lesson: A step that lands work must close its ta…
- T-4252 [FIX M, done, 3 steps] A lane a train drops (its merge turns the gate red, or bisection blames it) says nothing… — lesson: A progress line belongs where the event…
- decision 2026-11-14: Disk at 100% (1.5 GB free) stopped the merge train: freed 4 GB with sampo tidy --apply, sampo lane rm on 10 clean lanes already on the trunk, and gi…
## Close fields
CHANGELOG: Land --merged checks the machine before its gate, a disk refusal sizes nothing, and the late matcher reads doctor's own line (T-4658).
TITLE: Land --merged checks the machine first; a refusal sizes nothing; the late matcher reads doctor's own line (T-4658)
LESSON: A matcher for another module's output must be built from that module's rendering function, never a copied pattern, so a drift fails a test.
NUMBERS: lanes.reclaimables calls per refusal: 1 → 0 (MachineStopVerdict, a 1.5 s sizer stub).
DOCS: docs/map/files-lib-4.md (machine_stop and check_disk lines).
## Measurements
lanes.reclaimables calls per refusal: 1 → 0 (MachineStopVerdict, a 1.5 s sizer stub).
## Why not caught
none: the drift between train's copied pattern and doctor's line had no test until this task's
## Lessons
- A matcher for another module's output must be built from that module's rendering function, never a copied pattern.
## Plan gaps
- failed first: step 1 three failing tests; the three changes; test_train_machine_first, test_disk_pressure and the lane l…
## Files touched
- plugin/tests/test_train_machine_first.py
- plugin/tests/test_disk_pressure.py
- plugin/lib/sampo/doctor.py
- plugin/lib/sampo/train.py
- docs/map/files-lib-4.md
- CHANGELOG.md
- MASTER.md
- docs/map/files-lib-1.md
- docs/map/ops-1.md
- docs/map/ops-2.md
- plugin/lib/fmahead.py
- plugin/lib/fmguard.py
- plugin/lib/sampo/ahead.py
- plugin/lib/sampo/budget.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/concerns.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/drill.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/live.py
- plugin/lib/sampo/moonscale.py
- plugin/lib/sampo/smallcards.py
- plugin/lib/sampo/steer.py
- plugin/lib/sampo/tidy.py
- plugin/native/crates/sampo-fast/src/main.rs
- plugin/skills/library/cards/claude-code/cc-lsp-plugins.md
- plugin/skills/library/cards/claude-code/cc-monitors.md
- plugin/skills/library/cards/testing/concurrency-tests.md
- plugin/tests/run.py
