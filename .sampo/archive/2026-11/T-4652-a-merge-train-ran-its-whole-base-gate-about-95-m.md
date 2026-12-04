---
id: T-4652
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-14T15:09:38Z
updated: 2026-11-14T18:11:31Z
builder_model: haiku
base: 8337079897eabca5efd6cde8780df9728e24b11e
base_tree: 6e84c416fbd3602cc4ab6c9e99100a80133a3390
predict_minutes: 36
predict_attempts: 1
plan0_at: 2026-11-14T15:11:16Z
plan0_scope: []
builder_returned: 2026-11-14T15:36:07Z
lane_stop: merged 2026-11-14T17:33:47Z
verified: strong
unproven: [docs]
lane_verified: 351dc1b649a8ed7a08accbb164538f17d01804d2
---
# A merge train ran its whole base gate (about 95 minutes on 2026-11-14, five lanes) and…
## Raw request
> A merge train ran its whole base gate (about 95 minutes on 2026-11-14, five lanes) and only then refused: 'the base is red … fm doctor … FAIL disk 2 GB free'. The disk check is a machine condition, known in a second and nothing to do with the base commit: the train should run the cheap machine checks (doctor's disk level first) before any test, refuse at once naming what Sampo can free, and never call the base red for them
## Interpretation
Reading 1 (chosen): on 2026-11-14 'sampo lane merge' of five lanes ran its merges and the whole gate set for about 95 minutes and then refused: 'the base 833707989 of foreman/build is red; fix it before a train can blame a lane: red on the base (no lane dropped for it): fm doctor … FAIL disk 2 GB free (0%)'. The disk level (lanes.disk_level, doctor's disk check, T-4543) is a condition of the machine: known in under a second, the same before and after the tests, and nothing a commit can fix. Wanted: before a train (sampo lane merge / train / land) merges or tests anything it reads the machine conditions that would fail its gates whatever the code is (today: the disk level at 'fail'), and refuses at once with the doctor's own line (what is free, what Sampo could free and with which verb); and when a gate fails only on such a machine condition the refusal says the machine, never 'the base is red'. Reading 2 (ruled out): let the train free disk itself; removing lanes during a train is a destructive side effect nobody asked for. Reading 3 (ruled out): drop doctor from the gates under a train; the other doctor checks are code checks and stay.
## Assumptions (confidence)
## Acceptance criteria
- [x] with the disk at doctor's fail level a train refuses before any merge or test command runs, naming the free space and the freeing verb; at warn or ok it runs as before; a gate failing only on the disk line is called a machine condition, never a red base — verify with `python3 plugin/tests/run.py test_train_machine_first`
## Non-goals
The train frees nothing itself; doctor's thresholds are unchanged; no gate is removed; the load gate is untouched.
## Approach (options → choice → why)
1) use what exists: lanes.disk_level and the text doctor's disk check builds (doctor.py near line 2076), train.py's entry where the batch is planned before any merge, base_red and _why_red. One function in train.py (machine_stop or similar) returning the refusal line or '', called first in the train's entry and in sampo lane land; base_red's wording branches when every failing gate line is a machine condition. Measure: tests in plugin/tests/test_train_machine_first.py with a fake disk usage (the function takes the usage reader as a parameter or the test patches shutil.disk_usage): at 'fail' the train refuses before any git merge or test command runs (assert no gate command ran, and the refusal holds the free-space figure and the freeing verb); at 'warn' and 'ok' the train goes on as today; a gate row whose only failure is the doctor disk line is reported as a machine condition, not a red base. Likely outcome: the refusal comes in a second, not after the gate; fails if: the disk fills during the train (then the late wording still names the machine, the second half of the change). 2) a general pre-gate hook list any module can add to. Likely outcome: other machine checks join later; fails if: one condition does not justify a registry (speculative). 3) do less: only reword the late refusal. Likely outcome: the right cause is named; fails if: the 95 minutes are still spent. Choice 1 (85%).
## Risks and rollback
Risk: a wrong early refusal stops a train that would have passed; it fires only at the level doctor already fails on. Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] failing tests in plugin/tests/test_train_machine_first.py; the early machine check in the train's entry and the late wording; test_lane_train green; map note in the map file that describes train.py
## Resume here
<!-- auto -->
- 2026-11-14T15:14:36Z step 1/1: failing tests in plugin/tests/test_train_machine_first.py; the early machine check in the train's entry and the late wording; test_lane_train green; map note in the map file that describes train.py
- git: worktree-agent-a05c41fe2d5a019e8; 0 uncommitted
## Docs impact
docs/map/files-lib-4.md (the `machine_stop` line)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_train_machine_first` → ✗ exit 1 · Ran 5 tests in 5.9s (2 jobs, 8 at a time; slowest: MachineFirst 2s, MachineLine 0s; cpu 5.0 s) / FAILED (2 classes: test_train_machine_first.MachineFirst, test_train_machine_first.MachineLine) [ran] [tree ef68a1e0c41b] [world c30dcdb9a4] (2026-11-14T15:17:14Z)
- (step 1) `python3 plugin/tests/run.py test_train_machine_first` → ✗ exit 1 · Ran 5 tests in 15.1s (2 jobs, 8 at a time; slowest: MachineFirst 5s, MachineLine 0s; cpu 5.6 s) / FAILED (1 classes: test_train_machine_first.MachineFirst) [ran] [tree cdbb1c87dd69] [world c30dcdb9a4] (2026-11-14T15:18:03Z)
- (step 1) `python3 plugin/tests/run.py test_train_machine_first` → exit 0 · Ran 5 tests in 6.9s (2 jobs, 8 at a time; slowest: MachineFirst 2s, MachineLine 0s; cpu 5.8 s) / OK [ran] [tree a6a7f7d1b001] [world c30dcdb9a4] (2026-11-14T15:18:16Z)
- (step 1) `python3 plugin/tests/run.py test_lane_train` → exit 0 · Ran 47 tests in 19.7s (44 jobs, 8 at a time; slowest: Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 12s, AffectedGate.test_two_independent_culprits_go_from_one_red_run 5s, AffectedGate.test_an_ambiguous_red_bisects_with_probes_of_only_the_failing_class 4s; cpu 57.4 s) / OK [ran] [tree a6a7f7d1b001] [world c30dcdb9a4] (2026-11-14T15:18:38Z)
- (step 1) `python3 plugin/tests/run.py test_disk_pressure test_train_trunk_moved test_land_refused_active test_train_flaky` → exit 0 · Ran 49 tests in 39.0s (26 jobs, 8 at a time; slowest: TrunkMoves 32s, Flaky_.test_flaky_classes_past_the_cap_stop_the_train_and_drop_no_lane 5s, Flaky_.test_a_lane_that_really_breaks_a_class_is_still_dropped_beside_a_flaky_one 4s; cpu 30.8 s); 22 more green in the cache / OK [ran] [tree a6a7f7d1b001] [world c30dcdb9a4] (2026-11-14T15:19:20Z)
- (step 1) `python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv` → exit 0 · Ran 288 tests in 971.9s (137 jobs, 8 at a time; slowest: PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 17s, Fences.test_a_panel_that_quits_or_hangs_never_passes 16s, Outward.test_schedulers_and_guarded_tools_defer 13s; cpu 141.6 s; waited 923 s of 972 s wall for a slot (95%), 6352 s summed over jobs); 280 more green in the cache / OK [ran] [tree 9468c9d66bbe] [world c30dcdb9a4] (2026-11-14T15:35:46Z)
- (audit self) `lane diff read from the main checkout: train.machine_stop runs first in train() and land() and refuses at lanes.disk_level 'fail' with doctor.check_disk's own line; a gate red only on doctor's disk line raises a machine refusal (no base called red, no lane dropped); every other failing line keeps the old path` → pass: proved red to green (test_train_machine_first, 5 tests); test_lane_train 47 OK in the lane [tree 6e84c416fbd3] (2026-11-14T16:12:55Z)
- (audit intent) `asked: refuse before any merge or test with the free space and the freeing verb, run as before at warn or ok, and never call a disk-only failure a red base; the incident (two trains of 2026-11-14 refused after their gates) is the case tested` → pass [tree 6e84c416fbd3] (2026-11-14T16:12:55Z)
- (audit edge) `an unreadable disk lets the train run; the late path matches doctor's line by pattern (a format change falls back to the old wording, captured as T-4658 with land --merged's missing check); check_disk may spend up to 10 s sizing what could be freed` → pass with those limits captured [tree 6e84c416fbd3] (2026-11-14T16:12:56Z)
- (ac 1) `python3 plugin/tests/run.py test_train_machine_first` → exit 0 · Ran 0 tests in 1.9s (0 jobs, 8 at a time; slowest: ; cpu 1.6 s); 5 more green in the cache / OK [ran] [tree d97582124c3d] [world c30dcdb9a4] (2026-11-14T17:33:57Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 708d458a1)` → as recorded before the merge, after lane tip 708d458a1 [tree d97582124c3d] (2026-11-14T17:33:57Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 708d458a1)` → as recorded before the merge, after lane tip 708d458a1 [tree d97582124c3d] (2026-11-14T17:33:57Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 708d458a1)` → as recorded before the merge, after lane tip 708d458a1 [tree d97582124c3d] (2026-11-14T17:33:57Z)
## Log
- 2026-11-14T15:09:38Z created
- 2026-11-14T15:10:55Z planned: it has criteria and steps
- 2026-11-14T15:10:56Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4652.builder.md
- 2026-11-14T15:11:16Z focused
- 2026-11-14T15:11:16Z predicted from its closes: 36 min, 1 attempt(s)
- 2026-11-14T15:36:08Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-14T17:33:47Z merged worktree-agent-a05c41fe2d5a019e8 in merge train
- 2026-11-14T17:34:11Z done
- 2026-11-14T17:34:21Z committed fc5b29863 (1 file)
- 2026-11-14T17:34:27Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a05c41fe2d5a019e8
- 2026-11-14T18:11:31Z verified: the full suite is green on 35dda7d2e, which contains 351dc1b64
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4289 [FIX M, done, 4 steps] FIX: a merge train drops lane after lane for one test that is red without any of them.… — lesson: A 'passes alone' check on a cached run ca…
- T-3757 [FIX M, done, 4 steps] Performance stays fixed: a CPU regression gate on every merge. The user asked why CPU is… — lesson: A fix that cuts a cost stays fixed only…
- T-4349 [FEATURE M, planned, 4 steps] FEATURE: sampo lane sync ID [--onto BRANCH]: a finished lane that conflicts with main…
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
- similar past tasks were M: consider --tier M
## Close fields
CHANGELOG: A merge train refuses a full disk before any merge or test, and a gate red only on its disk line is reported as the machine, not the base (T-4652).
TITLE: A merge train refuses a full disk before any merge or test, and a gate red only on the disk line is the machine, not the base (T-4652)
LESSON: A check whose result depends only on the machine must run before the work it would fail, and its failure must not be read as a code failure.
NUMBERS: none: the refusal is in-process and was not timed against the 95-minute incident run.
DOCS: docs/map/files-lib-4.md (the `machine_stop` line)
## Measurements
none: the refusal is in-process and was not timed against the 95-minute incident run.
## Lessons
- A check whose result depends only on the machine must run before the work it would fail, and its failure must not be read as a code failure.
## Plan gaps
- failed first: step 1 failing tests in plugin/tests/test_train_machine_first.py; the early machine check in the train's e…
## Files touched
- plugin/tests/test_train_machine_first.py
- plugin/lib/sampo/train.py
- docs/map/files-lib-4.md
