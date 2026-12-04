---
id: T-9171
type: FIX
tier: M
status: active
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-12-01T00:34:53Z
updated: 2026-12-03T19:41:24Z
asked: derived
builder_model: haiku
lane_branch: worktree-wf_9d2a4fda-4f5-87
base: edfdf46c8314fb0fd09d10b4fb57d0263822e213
base_tree: e7c9c1531afd618580bcf1a82cb45749b7ac1752
predict_minutes: 57
predict_attempts: 1
plan0_at: 2026-12-03T18:45:36Z
plan0_scope: []
builder: 2026-12-03T18:53:20Z
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
lane: ~/.claude/foreman/.claude/worktrees/wf_9d2a4fda-4f5-87
lane_started: 2026-12-03T18:53:52Z
reviewed_tip: fba97a134792663c1bce1478c37acf4d5aa915f8
ptier: normal
ptier_why: claimed M; 6 files; no linked test for plugin/lib/sampo/eco.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py
accepted_tip: fba97a134792663c1bce1478c37acf4d5aa915f8
accepted_at: 1796326884.0
---
# FIX: eco.capture_once returns a closed FIX with the same trunk-red key (include_archive…
## Raw request
> FIX: eco.capture_once returns a closed FIX with the same trunk-red key (include_archive on a key match) and drops urgent=True for an open same-key brief, so the urgent red-fix (lanes.py ~9998) can be silently skipped. Reviewed at HEAD; not from this round.
## Interpretation
Reading 1 (chosen): eco.trunk_red_file (the trunk-red filer: capture_once with key=, which searches the archive and matches a CLOSED brief holding the key) hands back a closed FIX with new False when a red returns after an earlier FIX with the same class-set key closed, so no new red-fix is filed and nothing is made urgent; and its callers set urgent only on new (train._trunk_red_capture) or on whatever came back (lanes semantic path), so an open same-key brief filed earlier by pm_inherited at normal priority is never raised to urgent when train.py files the same key (lanes.py line numbers in the capture have drifted; the sites are lanes._pm_trunk_red, lanes semantic filer and train._trunk_red_capture). Reading 2 (ruled out): change capture_once's default for every caller (open_only everywhere) because other keyed callers (throughput watchdog, steer-recur, CI-red, lane-stuck dedupe, foresight) rely on a closed same-key brief meaning asked once today or already pass open_only themselves; a global flip would refile each of them.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A trunk-red capture whose same-key FIX is already closed files a new planned FIX (new is True, a different id, status planned) — verify with `python3 plugin/tests/run.py test_trunk_red_capture -k test_a_closed_capture_with_the_same_key_files_a_new_one`
- [ ] train._trunk_red_capture raises an open same-key trunk-red FIX filed at normal priority to urgent, and leaves a closed one alone — verify with `python3 plugin/tests/run.py test_train -k test_an_open_same_key_trunk_red_fix_is_made_urgent`
- [ ] The existing trunk-red capture and post-merge tests stay green — verify with `python3 plugin/tests/run.py test_trunk_red_capture && python3 plugin/tests/run.py test_postmerge`
## Non-goals
## Approach (options → choice → why)
Option 1: trunk_red_file passes open_only=True to capture_once so a closed same-key FIX files a new planned one, and train._trunk_red_capture raises priority to urgent whenever the returned brief is open and not urgent (not only when new). likely outcome: a returning red gets a fresh planned FIX and an open normal-priority one is hoisted; small diff in eco.py and train.py with two tests. Option 2: use-what-exists: capture_once already has open_only (used by serve.py lane-stuck and lanepilot); reuse it as is, and reuse the watchdog pattern of hoisting priority on an existing open brief via cli.mutate. likely outcome: this is Option 1 with no new parameter; chosen as its core. Option 3: do-less: only flip open_only and leave urgent as is. fails if: an open same-key brief filed at normal priority by the post-merge inherited path stays queued behind urgent work while train.py believes it filed an express FIX. Option 4: give capture_once an urgent= parameter that sets priority on a join and on a new file. fails if: it widens a shared signature used by 20+ callers and the join path then edits a brief under capture_once's lock for callers that never asked. Choice 2 (75%): reuse open_only plus the watchdog-style hoist in trunk_red_file's callers; it is the smallest change that closes both holes, with a risk that a red re-appearing seconds after its FIX closes files one extra FIX (the verify of a merge begun before the fix landed), accepted because a red that is still red must be seen.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/lib/sampo/cli.py, CHANGELOG.md, plugin/lib/sampo/core.py, plugin/tests/test_lane_train.py; past FIXes T-10000, T-10254, T-5906, T-5907, T-6332.
## Execution prompt
## Steps
1. [ ] Write the failing tests first: in plugin/tests/test_trunk_red_capture.py a closed same-key FIX then a repeat capture files a new planned one; in plugin/tests/test_train.py _trunk_red_capture on an open normal-priority same-key FIX sets priority urgent and on a closed one files a new urgent FIX
2. [x] In plugin/lib/sampo/eco.py make trunk_red_file call capture_once(..., open_only=True) and update its docstring; in plugin/lib/sampo/train.py _trunk_red_capture hoist an open, not-urgent returned brief to urgent whether or not it is new (keep the trunk_red_shape event)
3. [ ] Check lanes._pm_trunk_red and the semantic filer in plugin/lib/sampo/lanes.py: they now get an open brief or a new one; confirm the urgent mutate there never lands on a closed task, and add a test if it could  <- CURRENT
4. [ ] Run the three criteria and python3 plugin/tests/run.py test_lane_train test_ship; fix what the change turns red
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_trunk_red_capture -k test_a_closed_capture_with_the_same_key_files_a_new_one` → ✗ exit 1 · run.py: no test matches test_trunk_red_capture with -k test_a_closed_capture_with_the_same_key_files_a_new_one [ran] [world c30dcdb9a4] (2026-12-03T18:29:57Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k test_an_open_same_key_trunk_red_fix_is_made_urgent` → ✗ exit 1 · run.py: no test matches test_train with -k test_an_open_same_key_trunk_red_fix_is_made_urgent [ran] [world c30dcdb9a4] (2026-12-03T18:29:57Z)
- (ac 3) `python3 plugin/tests/run.py test_trunk_red_capture && python3 plugin/tests/run.py test_postmerge` → ✗ exit 1 · Ran 31 tests in 55.1s (16 jobs, 16 at a time; slowest: PmShapeFirst 5s, PmRevertOffTree 1s, PmShipCovers.test_ship_covers_release_covers_only_the_tree_it_ran_on_with_the_projects_own_suite 1s; cpu 25.3 s; waited 31 s of 55 s wall for a slot (57%), 276 s summed over jobs; left free slots to others: a priority run 12 s of 55 s wall); 38 more green in the cache / FAILED (1 classes: test_postmerge.PmShapeFirst) [ran] [world c30dcdb9a4] (2026-12-03T18:29:57Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_9d2a4fda-4f5-79 && nice -n 15 python3 plugin/tests/run.py test_trunk_red_capture -k test_a_closed_capture_with_the_same_key_files_a_new_one 2>&1 | tail -15` → ✗ exit 1 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: TrunkRedCapture 0s; cpu 1.4 s) / FAILED (1 classes: test_trunk_red_capture.TrunkRedCapture) [ran] [tree d71ef10650ba] [world c30dcdb9a4] (2026-12-03T18:48:34Z)
- (ac 2) `cd ~/.claude/foreman/.claude/worktrees/wf_9d2a4fda-4f5-79 && nice -n 15 python3 plugin/tests/run.py test_train -k test_an_open_same_key_trunk_red_fix_is_made_urgent 2>&1 | tail -15` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: TrunkRedUrgent 0s; cpu 1.4 s) / OK [ran] [tree d71ef10650ba] [world c30dcdb9a4] (2026-12-03T18:48:37Z)
- (step 2) `cd ~/.claude/foreman/.claude/worktrees/wf_9d2a4fda-4f5-79 && nice -n 15 python3 plugin/tests/run.py test_train -k test_an_open_same_key_trunk_red_fix_is_made_urgent 2>&1 | tail -15` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: TrunkRedUrgent 0s; cpu 1.4 s) / OK [ran] [tree d71ef10650ba] [world c30dcdb9a4] (2026-12-03T18:48:37Z)
- (ac 1) `python3 plugin/tests/run.py test_trunk_red_capture -k test_a_closed_capture_with_the_same_key_files_a_new_one` → ✗ exit 1 · run.py: no test matches test_trunk_red_capture with -k test_a_closed_capture_with_the_same_key_files_a_new_one [ran] [world c30dcdb9a4] (2026-12-03T18:53:09Z)
- (ac 2) `python3 plugin/tests/run.py test_train -k test_an_open_same_key_trunk_red_fix_is_made_urgent` → ✗ exit 1 · run.py: no test matches test_train with -k test_an_open_same_key_trunk_red_fix_is_made_urgent [ran] [world c30dcdb9a4] (2026-12-03T18:53:09Z)
- (ac 3) `python3 plugin/tests/run.py test_trunk_red_capture && python3 plugin/tests/run.py test_postmerge` → ✗ exit 1 · Ran 69 tests in 82.2s (20 jobs, 16 at a time; slowest: PmShipCovers 5s, PmShapeFirst 4s, PmOneRunner 3s; cpu 32.0 s; waited 67 s of 82 s wall for a slot (81%), 744 s summed over jobs; left free slots to others: a priority run 7 s of 82 s wall) / FAILED (1 classes: test_postmerge.PmShapeFirst) [ran] [world c30dcdb9a4] (2026-12-03T18:53:09Z)
- `python3 plugin/tests/run.py test_trunk_red_capture -k test_a_closed_capture_with_the_same_key_files_a_new_one` → ✗ exit 1 · Ran 1 tests in 6.8s (1 jobs, 16 at a time; slowest: TrunkRedCapture 0s; cpu 6.4 s) / FAILED (1 classes: test_trunk_red_capture.TrunkRedCapture) (start tree + this task's tests) [ran] [tree f61930095ea6] [world c30dcdb9a4] (2026-12-03T19:41:09Z)
- `python3 plugin/tests/run.py test_trunk_red_capture -k test_a_closed_capture_with_the_same_key_files_a_new_one` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: TrunkRedCapture 0s; cpu 1.3 s) / OK [ran] [tree f61930095ea6] [world c30dcdb9a4] (2026-12-03T19:41:09Z)
- (audit intent) `builder self-review at tip fba97a1347; lead check: trunk merged (already up to date), criteria re-run in the lane` → ac1 and ac2 tests pass; test_trunk_red_capture 7 OK; test_postmerge 70 ran, only PmShapeFirst 4 timed-out-rerun failures, identical 4 on trunk foreman/build (pre-existing); red-green proved; diff matches the brief [tree f61930095ea6] (2026-12-03T19:41:15Z)
- (audit adversary) `builder self-review at tip fba97a1347; lead check: diff read as adversary` → read eco.py/train.py/lanes.py hunks: no guard, exec, secret or consent code touched; closed-task urgent mutate now refused in _pm_semantic; no secfindings section for T-9171 [tree f61930095ea6] (2026-12-03T19:41:15Z)
- (audit edge) `builder self-review at tip fba97a1347; lead check: criteria re-run in the lane` → edge: closed same-key FIX files a new planned one; open normal-priority hoisted, closed left alone; muted trigger returning a closed FIX returns False (new test, class green) [tree f61930095ea6] (2026-12-03T19:41:16Z)
## Log
- 2026-12-01T00:34:53Z created
- 2026-12-03T18:30:08Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9171.builder.md
- 2026-12-03T18:45:36Z focused
- 2026-12-03T18:45:36Z predicted from its closes: 57 min, 1 attempt(s)
- 2026-12-03T18:45:49Z focused
- 2026-12-03T18:51:24Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_9d2a4fda-4f5-79 (branch worktree-wf_9d2a4fda-4f5-79 kept: not merged)
- 2026-12-03T18:53:20Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9171.builder.md
- 2026-12-03T18:53:38Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_9d2a4fda-4f5-87: its start point is now this checkout's (was edfdf46c8); work done in the other is not in this diff
- 2026-12-03T18:53:38Z focused
- 2026-12-03T18:53:48Z focused
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7746 [FIX M, active, 3 steps] capture_once's key dedup never matches when the key is not a line of the text: the…
- T-8299 [PERFORMANCE M, done, 7 steps] Batch: PERF: a lane's audits are voided by a m…; Hidden automations: every chore Sampo d…; A task closed inside its lan… — lesson: …
- T-8419 [FIX M, done, 3 steps] Batch: Lanes past RECOVERIES_MAX or blocked ge…; train.EXCEPTION_TRIES dead-ends a lane …; A verify command that matche… — lesson: Full tes…
- decision 2026-12-02: T-8171: a closed flake task refiles when the flake recurs (capture_once open_only=True)
- similar finished tasks took 3–7 steps
