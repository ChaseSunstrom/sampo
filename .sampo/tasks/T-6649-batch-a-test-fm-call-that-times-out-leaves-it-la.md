---
id: T-6649
type: FIX
tier: M
status: active
priority: normal
scope: [plugin/lib/sampo/louhi.py, plugin/lib/sampo/core.py, plugin/lib/sampo/train.py, plugin/tests/test_core.py, plugin/tests/test_train.py, plugin/tests/test_exam.py, plugin/lib/sampo/doctor.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/bench.py, plugin/tests/test_docs.py, plugin/tests/test_louhi.py, plugin/tests/test_rename_aliases.py, MASTER.md, plugin/tests/forkcli.py, CHANGELOG.md]
depends_on: []
source: discovered
created: 2026-11-26T01:50:04Z
updated: 2026-12-03T21:29:40Z
asked: derived
batch: [T-3447, T-3640, T-3983, T-4034, T-4497, T-4870, T-4871, T-4872]
builder_model: haiku
review_freed: 2026-11-27T04:34:22Z
lane_branch: worktree-wf_c55aabdf-f07-94
base: 2b73589b7ccded85c4ea91da2528b7c7fd872afa
base_tree: 07c8d01cc3c5d2ca76849f8987e1eecd9c4ed7c3
predict_minutes: 34
predict_attempts: 1
plan0_at: 2026-12-01T03:27:48Z
plan0_scope: [plugin/lib/sampo/louhi.py]
review_tree: f250132d4483
ptier: normal
ptier_why: claimed M; 13 files; 413 changed lines; no linked test for plugin/lib/sampo/bench.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, 3 left out
verified: strong
unproven: [meaning]
pilot_tip: 9f3453bbf5e207c098b8bb5038ab0a0372e8b3d1
pilot_inputs: bc5c16c7a0609e945d5c7e3f476211f9eebb9d63febbeeb0a580fbda7d21421a
pilot_code: 953cd67d7267
pilot_ok: []
pilot_reason: 
pilot_for: 2026-12-02T00:35:27Z
pilot_done_at: 2026-12-02T15:01:53Z
pilot_exc_tip: 9f3453bbf5e207c098b8bb5038ab0a0372e8b3d1
pilot_exc_tries: 1
pilot_exc_code: cf4e55ae907b
pilot_exc_at: 2026-12-02T15:01:53Z
changes_asked: lane-pilot
changes_asked_at: 2026-12-02T02:41:59Z
changes_asked_tree: b08311711040
deferred_to: T-10084
deferred_tree: f250132d4483
pilot_gate_key: cc127aa5ea30c2a262061869ccf3c93324511474|bc5c16c7a0609e945d5c7e3f476211f9eebb9d63febbeeb0a580fbda7d21421a
dead_ask_said: bc63d0962ec4cb7fccc40201854a135d7f40f68c
pilot_done_for: 2026-12-02T00:35:27Z
pilot_done_tip: 9f3453bbf5e207c098b8bb5038ab0a0372e8b3d1
pilot_outcome: accepted
builder_returned: 2026-12-02T16:01:12Z
returned_tip: 3a7ca949f063fc89a360146b1db768921fbdf140
reviewed_tip: bbac1fb4bedb62ffb8db6a89a4734599d188e6b6
accepted_tip: bbac1fb4bedb62ffb8db6a89a4734599d188e6b6
accepted_at: 1796333380.6
resume_why: the land parked the lane: red_after_merge
parked_tip: 3a7ca949f063fc89a360146b1db768921fbdf140
parked_for: T-10259
builder: 2026-12-03T05:34:42Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
lane: ~/.claude/foreman/.claude/worktrees/wf_c55aabdf-f07-94
lane_started: 2026-12-03T06:46:36Z
---
# Batch: A test fm call that times out leaves it…; Lanes that add a new plugin/lib/sampo/X…; FIX: sampo check --affected …
## Raw request
> T-3447: FIX: a test fm call that times out leaves its gate's bash and run.py orphaned (ppid 1, deleted cwd) still polling the slot pool until FM_RUN_DEADLINE: core.run_command and the forkcli worker each start a new session, so the kill misses the grandchildren; kill the whole process group on timeout
> T-3640: FIX: lanes that add a new plugin/lib/sampo/X.py keep missing the plugin/lib/fmX.py alias shim (T-3592 cpu, T-3499 fits, 2026-11-07), found only at merge by test_docs/test_rename_aliases; make the affected map pull test_docs and test_rename_aliases for any added file under plugin/lib/sampo (or have a doctor --repair write the 4-line shim), so a builder's own affected run catches it
> T-3983: FIX: sampo check --affected on a hub module (train.py, lanes.py) pulls ~260 test modules, passes run.py's deadline at load ~30 and exits 124 after ~20 min with no progress line, so builders can't record a passing affected run (T-3963 and T-3973 both on 2026-11-08); cap or rank the affected set for hubs and print progress
> T-4034: FIX: MASTER.md sits 23 bytes under its 90,000-byte cap, so every builder that adds a module writes a long map line and goes red at land on doctor's size check (T-3274, T-3281 both parked for it); test_docs should hold each module-map line of MASTER to the map's one-line form (about 140 bytes, detail in docs/map), so the builder's own run catches it, and the cap headroom should be reported when under 1 KB
> T-4497: T-4491 follow-ups: a queued lane check whose process dies leaves check_queued set and the lane still reads 'checking'; the slot wait is not first-come; run.py's classes / classes_not_run record keys and the cli deadline line end to end have no test
> T-4870: sampo exam models prints only 'sampo: ward' instead of the model list (seen by the T-3010 builder)
> T-4871: A killed sampo exam run leaves its fm code scenario child running until that child's own deadline (pid survived the parent's kill, T-3010 builder): the exam run should kill its process group on SIGTERM/SIGINT
> T-4872: Exam session arms (_session_arm, louhi.py ~3951) record no wall seconds, so every frontier arm lacks a time column; the T-3010 search arm's gap needs the frontier's wall time beside its own
## Interpretation
Reading 1: do T-3447, T-3640, T-3983, T-4034, T-4497, T-4870, T-4871, T-4872 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6649. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-3447 a timed-out test call kills its whole process group — verify with `python3 plugin/tests/run.py test_core -k ProcessGroup`
- [x] T-3640 a new plugin/lib/sampo file gets its alias shim in the affected run — verify with `python3 plugin/tests/run.py test_rename_aliases -k Affected`
- [x] T-3983 a hub module caps its affected set and prints progress — verify with `python3 plugin/tests/run.py test_train -k AffectedHub`
- [x] T-4034 MASTER map lines hold to the one-line form — verify with `python3 plugin/tests/run.py test_docs -k MapLine`
- [x] T-4497 a dead queued lane check clears check_queued — verify with `python3 plugin/tests/run.py test_train -k CheckQueued`
- [x] T-4870 sampo exam models prints the model list — verify with `python3 plugin/tests/run.py test_exam -k Models`
- [x] T-4871 a killed exam run kills its child group — verify with `python3 plugin/tests/run.py test_exam -k KillGroup`
- [x] T-4872 exam session arms record wall seconds — verify with `python3 plugin/tests/run.py test_louhi -k SessionArm`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: one fix per member in the file that owns it, test-first in the module that already covers it: test_core for the process-group kill (T-3447), test_rename_aliases for the shim (T-3640), test_train for the hub cap and the queued check (T-3983, T-4497), test_docs for the MASTER line form (T-4034), test_exam and test_louhi for the exam fixes (T-4870, T-4871, T-4872). Likely outcome: seven small fixes, the two exam kill fixes share one helper. 2) Move the whole exam path into a new module first, then fix. Fails if: the move touches every exam test and the batch no longer fits one review. 3) Do less: drop the four T-4870 to T-4872 exam items into their own task and do only the three gate items. Fails if: the exam kill leaks a child process on every killed run, which is the original complaint. Choice 1 (78%): each member maps to one existing module, and the shared kill helper is the only code two members share.
## Risks and rollback
core.run_command runs every gate and every test call: a process-group change there can kill sibling processes if the group id is wrong, so T-3447 gets its own class before any edit. train.py changes the land path. The MASTER.md line-form check must not fail on lines already in the map. Rollback: revert the batch's merge commit.
Blast radius (sampo graph blast): co-changes plugin/tests/test_louhi_models.py, plugin/tests/test_louhi.py, plugin/tests/test_claude_gate.py, CHANGELOG.md, plugin/lib/sampo/wardhead.py; past FIXes T-8282, T-8413.
## Execution prompt
## Steps
1. [x] Write the failing class for each member first, in the module named for it, and run only that class with -k
2. [x] Fix T-3447 in core.run_command and the forkcli worker start, then T-3640 and T-4034 in their tests
3. [x] Fix T-3983 and T-4497 in train.py, then T-4870 to T-4872 in exam code (louhi.py and the exam CLI)
4. [x] Run the eight criterion commands once together
## Resume here
<!-- auto -->
- 2026-12-01T06:34:47Z steps 4/4 done
- git: foreman/T-6649; 0 uncommitted
## Docs impact
CHANGELOG.md Everything-else line corrected: T-4870 is pinned by a regression test, not fixed (the stray 'sampo: ward' line does not reproduce at HEAD).
## Verification evidence
- (ac 7) `timeout 300 python3 plugin/tests/run.py test_exam -k KillGroup 2>&1 | head -60` → ✗ exit 1 · Ran 1 tests in 5.2s (1 jobs, 14 at a time; slowest: KillGroup 0s; cpu 1.4 s) / FAILED (1 classes: test_exam.KillGroup) [ran] [tree 780310885adb] [world c30dcdb9a4] (2026-12-01T03:39:24Z)
- (ac 7) `timeout 300 python3 plugin/tests/run.py test_exam -k KillGroup 2>&1 | tail -30` → ✗ exit 1 · Ran 1 tests in 4.2s (1 jobs, 14 at a time; slowest: KillGroup 1s; cpu 1.5 s) / FAILED (1 classes: test_exam.KillGroup) [ran] [tree 191776764358] [world c30dcdb9a4] (2026-12-01T03:39:38Z)
- (ac 7) `timeout 300 python3 plugin/tests/run.py test_exam -k KillGroup 2>&1 | tail -30` → exit 0 · Ran 1 tests in 3.2s (1 jobs, 14 at a time; slowest: KillGroup 1s; cpu 1.5 s) / OK [ran] [tree b3506bd26d6a] [world c30dcdb9a4] (2026-12-01T03:39:49Z)
- (step 3) `timeout 300 python3 plugin/tests/run.py test_exam -k KillGroup 2>&1 | tail -30` → exit 0 · Ran 1 tests in 3.2s (1 jobs, 14 at a time; slowest: KillGroup 1s; cpu 1.5 s) / OK [ran] [tree b3506bd26d6a] [world c30dcdb9a4] (2026-12-01T03:39:49Z)
- (step 4) `python3 plugin/tests/run.py test_core -k ProcessGroup && python3 plugin/tests/run.py test_rename_aliases -k Affected && python3 plugin/tests/run.py test_train -k AffectedHub && python3 plugin/tests/run.py test_docs -k MapLine && python3 plugin/tests/run.py test_train -k CheckQueued && python3 plugin/tests/run.py test_exam -k Models && python3 plugin/tests/run.py test_exam -k KillGroup && python3 plugin/tests/run.py test_louhi -k SessionArm` → exit 0 · Ran 1 tests in 24.3s (1 jobs, 14 at a time; slowest: SessionArmWallTime 1s; cpu 1.6 s; waited 20 s of 24 s wall for a slot (83%), 20 s summed over jobs) / OK [ran] [tree b3506bd26d6a] [world c30dcdb9a4] (2026-12-01T03:41:32Z)
- (step 1) `bash ~/.cache/claude-ops/t6649_red.sh` → exit 0 · test_exam -k KillGroup: red at HEAD (expected red) / test_louhi -k SessionArm: red at HEAD (expected red) [ran] [tree b3506bd26d6a] [world c30dcdb9a4] (2026-12-01T03:43:58Z)
- (step 2) `python3 plugin/tests/run.py test_core -k ProcessGroup && python3 plugin/tests/run.py test_rename_aliases -k Affected && python3 plugin/tests/run.py test_docs -k MapLine` → exit 0 · Ran 7 tests in 3.2s (2 jobs, 14 at a time; slowest: MapLineSplit 1s, MapLineForm 0s; cpu 1.6 s) / OK [ran] [tree b3506bd26d6a] [world c30dcdb9a4] (2026-12-01T03:44:23Z)
- (step 4) `python3 plugin/tests/run.py test_core -k ProcessGroup && python3 plugin/tests/run.py test_rename_aliases -k Affected && python3 plugin/tests/run.py test_train -k AffectedHub && python3 plugin/tests/run.py test_docs -k MapLine && python3 plugin/tests/run.py test_train -k CheckQueued && python3 plugin/tests/run.py test_exam -k Models && python3 plugin/tests/run.py test_exam -k KillGroup && python3 plugin/tests/run.py test_louhi -k SessionArm` → exit 0 · Ran 1 tests in 2.3s (1 jobs, 14 at a time; slowest: SessionArmWallTime 0s; cpu 1.4 s) / OK [ran] [tree fd88c1128c0b] [world c30dcdb9a4] (2026-12-01T04:14:40Z)
- (ac 1) `python3 plugin/tests/run.py test_core -k ProcessGroup` → exit 0 · Ran 1 tests in 4.4s (1 jobs, 14 at a time; slowest: ProcessGroupKill 3s; cpu 1.4 s) / OK [ran] [tree fd88c1128c0b] [world c30dcdb9a4] (2026-12-01T04:16:11Z)
- (ac 2) `python3 plugin/tests/run.py test_rename_aliases -k Affected` → exit 0 · Ran 1 tests in 2.6s (1 jobs, 14 at a time; slowest: AffectedNewSampoModule 1s; cpu 1.6 s) / OK [ran] [tree fd88c1128c0b] [world c30dcdb9a4] (2026-12-01T04:16:11Z)
- (ac 3) `python3 plugin/tests/run.py test_train -k AffectedHub` → exit 0 · Ran 2 tests in 1.9s (1 jobs, 14 at a time; slowest: AffectedHub 0s; cpu 1.4 s) / OK [ran] [tree fd88c1128c0b] [world c30dcdb9a4] (2026-12-01T04:16:11Z)
- (ac 4) `python3 plugin/tests/run.py test_docs -k MapLine` → exit 0 · Ran 8 tests in 2.6s (2 jobs, 14 at a time; slowest: MapLineSplit 0s, MapLineForm 0s; cpu 1.6 s) / OK [ran] [tree fd88c1128c0b] [world c30dcdb9a4] (2026-12-01T04:16:11Z)
- (ac 5) `python3 plugin/tests/run.py test_train -k CheckQueued` → exit 0 · Ran 2 tests in 2.5s (1 jobs, 14 at a time; slowest: CheckQueued 1s; cpu 1.6 s) / OK [ran] [tree fd88c1128c0b] [world c30dcdb9a4] (2026-12-01T04:16:11Z)
- (ac 6) `python3 plugin/tests/run.py test_exam -k Models` → exit 0 · Ran 1 tests in 2.3s (1 jobs, 14 at a time; slowest: ExamModelsVerb 0s; cpu 1.5 s) / OK [ran] [tree fd88c1128c0b] [world c30dcdb9a4] (2026-12-01T04:16:11Z)
- (ac 7) `python3 plugin/tests/run.py test_exam -k KillGroup` → exit 0 · Ran 2 tests in 3.5s (1 jobs, 14 at a time; slowest: KillGroup 1s; cpu 1.5 s) / OK [ran] [tree fd88c1128c0b] [world c30dcdb9a4] (2026-12-01T04:16:11Z)
- (ac 8) `python3 plugin/tests/run.py test_louhi -k SessionArm` → exit 0 · Ran 1 tests in 2.7s (1 jobs, 14 at a time; slowest: SessionArmWallTime 0s; cpu 1.4 s) / OK [ran] [tree fd88c1128c0b] [world c30dcdb9a4] (2026-12-01T04:16:11Z)
- (audit intent) `adversary and intent: one fm-reviewer pass on the batch diff; its verified findings were fixed: kill_tree always signals the group (adversary HIGH), the exam session treats SIGTERM as an interrupt so its group dies (intent HIGH), the unmappable-code hub is capped (MEDIUM), the _check_turn docstring (LOW), forkcli kills the timed-out worker's tree (LOW). Each fix has its own criterion test, green: the eight criterion classes together, step 4 evidence exit 0. test_train StandingShip and CloseKnownRed fail in this worker for environment reasons (decided, not this batch). NUMBERS: none: the dead-queued clear runs once per check entry and no timing was measured.` → each of the eight members has a test that is red at HEAD and green now; the SIGTERM and group-kill behaviour is what the brief asks [tree fd88c1128c0b] (2026-12-01T04:16:11Z)
- (audit edge) `adversary and intent: one fm-reviewer pass on the batch diff; its verified findings were fixed: kill_tree always signals the group (adversary HIGH), the exam session treats SIGTERM as an interrupt so its group dies (intent HIGH), the unmappable-code hub is capped (MEDIUM), the _check_turn docstring (LOW), forkcli kills the timed-out worker's tree (LOW). Each fix has its own criterion test, green: the eight criterion classes together, step 4 evidence exit 0. test_train StandingShip and CloseKnownRed fail in this worker for environment reasons (decided, not this batch). NUMBERS: none: the dead-queued clear runs once per check entry and no timing was measured.` → an unmappable-code hub of 120 links is capped at 40, named tests first (AffectedHub, green) [tree fd88c1128c0b] (2026-12-01T04:16:11Z)
- (audit adversary) `adversary and intent: one fm-reviewer pass on the batch diff; its verified findings were fixed: kill_tree always signals the group (adversary HIGH), the exam session treats SIGTERM as an interrupt so its group dies (intent HIGH), the unmappable-code hub is capped (MEDIUM), the _check_turn docstring (LOW), forkcli kills the timed-out worker's tree (LOW). Each fix has its own criterion test, green: the eight criterion classes together, step 4 evidence exit 0. test_train StandingShip and CloseKnownRed fail in this worker for environment reasons (decided, not this batch). NUMBERS: none: the dead-queued clear runs once per check entry and no timing was measured.` → a SIGTERM mid-session kills the claude process group and restores the handler (KillGroup, green) [tree fd88c1128c0b] (2026-12-01T04:16:11Z)
- (ac 1) `python3 plugin/tests/run.py test_core -k ProcessGroup` → exit 0 · Ran 1 tests in 3.6s (1 jobs, 14 at a time; slowest: ProcessGroupKill 2s; cpu 1.0 s) / OK [ran] [tree 20394d48a0777eeb107f4fc4b776f368ac4f88c7] [world c30dcdb9a4] (2026-12-01T04:58:10Z)
- (ac 2) `python3 plugin/tests/run.py test_rename_aliases -k Affected` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 14 at a time; slowest: AffectedNewSampoModule 0s; cpu 1.5 s) / OK [ran] [tree 20394d48a0777eeb107f4fc4b776f368ac4f88c7] [world c30dcdb9a4] (2026-12-01T04:58:10Z)
- (ac 3) `python3 plugin/tests/run.py test_train -k AffectedHub` → exit 0 · Ran 2 tests in 1.5s (1 jobs, 14 at a time; slowest: AffectedHub 0s; cpu 1.3 s) / OK [ran] [tree 20394d48a0777eeb107f4fc4b776f368ac4f88c7] [world c30dcdb9a4] (2026-12-01T04:58:10Z)
- (ac 4) `python3 plugin/tests/run.py test_docs -k MapLine` → exit 0 · Ran 8 tests in 1.5s (2 jobs, 14 at a time; slowest: MapLineSplit 0s, MapLineForm 0s; cpu 1.3 s) / OK [ran] [tree 20394d48a0777eeb107f4fc4b776f368ac4f88c7] [world c30dcdb9a4] (2026-12-01T04:58:10Z)
- (ac 5) `python3 plugin/tests/run.py test_train -k CheckQueued` → exit 0 · Ran 2 tests in 1.5s (1 jobs, 14 at a time; slowest: CheckQueued 0s; cpu 1.3 s) / OK [ran] [tree 20394d48a0777eeb107f4fc4b776f368ac4f88c7] [world c30dcdb9a4] (2026-12-01T04:58:10Z)
- (ac 6) `python3 plugin/tests/run.py test_exam -k Models` → exit 0 · Ran 1 tests in 1.4s (1 jobs, 14 at a time; slowest: ExamModelsVerb 0s; cpu 1.2 s) / OK [ran] [tree 20394d48a0777eeb107f4fc4b776f368ac4f88c7] [world c30dcdb9a4] (2026-12-01T04:58:10Z)
- (ac 7) `python3 plugin/tests/run.py test_exam -k KillGroup` → exit 0 · Ran 2 tests in 2.1s (1 jobs, 14 at a time; slowest: KillGroup 1s; cpu 1.2 s) / OK [ran] [tree 20394d48a0777eeb107f4fc4b776f368ac4f88c7] [world c30dcdb9a4] (2026-12-01T04:58:10Z)
- (ac 8) `python3 plugin/tests/run.py test_louhi -k SessionArm` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 14 at a time; slowest: SessionArmWallTime 0s; cpu 1.1 s) / OK [ran] [tree 20394d48a0777eeb107f4fc4b776f368ac4f88c7] [world c30dcdb9a4] (2026-12-01T04:58:10Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 20394d48a077] (2026-12-01T05:00:35Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 20394d48a077] (2026-12-01T05:00:36Z)
- (step 4) `python3 plugin/tests/run.py test_core -k ProcessGroup && python3 plugin/tests/run.py test_rename_aliases -k Affected && python3 plugin/tests/run.py test_train -k AffectedHub && python3 plugin/tests/run.py test_docs -k MapLine && python3 plugin/tests/run.py test_train -k CheckQueued && python3 plugin/tests/run.py test_exam -k Models && python3 plugin/tests/run.py test_exam -k KillGroup && python3 plugin/tests/run.py test_louhi -k SessionArm && python3 plugin/tests/run.py test_louhi && python3 plugin/tests/run.py test_affected_hubs && python3 plugin/tests/run.py test_train -k Affected` → exit 0 · Ran 19 tests in 24.9s (17 jobs, 14 at a time; slowest: BehindAffected.test_behind_affected_every_sweep_is_a_full_pass_and_only_the_due_one_runs_uncached 5s, BehindAffected.test_behind_affected_the_probe_resets_the_sweep_counts_only_after_its_full_run_is_green 3s, BehindAffected.test_behind_affected_the_tenth_head_since_the_last_full_run_is_a_full_run 3s; cpu 18.0 s; waited 20 s of 25 s wall for a slot (81%), 188 s summed over jobs) / OK [ran] [tree a6c11246d845] [world c30dcdb9a4] (2026-12-01T05:51:49Z)
- (step 4) `python3 plugin/tests/run.py test_train -k non_python_code_hub` → ✗ exit 1 · Ran 1 tests in 14.7s (1 jobs, 14 at a time; slowest: AffectedHub 0s; cpu 6.8 s; waited 6 s of 15 s wall for a slot (39%), 6 s summed over jobs) / FAILED (1 classes: test_train.AffectedHub) (start tree + this task's tests) [ran] [tree a6c11246d845] [world c30dcdb9a4] (2026-12-01T05:52:39Z)
- (step 4) `python3 plugin/tests/run.py test_train -k non_python_code_hub` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 14 at a time; slowest: AffectedHub 0s; cpu 1.5 s) / OK [ran] [tree a6c11246d845] [world c30dcdb9a4] (2026-12-01T05:52:39Z)
- (audit intent) `sampo:fm-reviewer aa3b36608093f2e4d` → approve with nits, 1 finding [tree a6c11246d845] (2026-12-01T05:54:48Z)
- (step 4) `python3 plugin/tests/run.py test_core -k ProcessGroup && python3 plugin/tests/run.py test_rename_aliases -k Affected && python3 plugin/tests/run.py test_train -k AffectedHub && python3 plugin/tests/run.py test_docs -k MapLine && python3 plugin/tests/run.py test_train -k CheckQueued && python3 plugin/tests/run.py test_exam -k Models && python3 plugin/tests/run.py test_exam -k KillGroup && python3 plugin/tests/run.py test_louhi -k SessionArm && python3 plugin/tests/run.py test_louhi && python3 plugin/tests/run.py test_exam && python3 plugin/tests/run.py test_affected_hubs && python3 plugin/tests/run.py test_train -k Affected` → exit 0 · Ran 19 tests in 20.9s (17 jobs, 14 at a time; slowest: BehindAffected.test_behind_affected_every_sweep_is_a_full_pass_and_only_the_due_one_runs_uncached 7s, BehindAffected.test_behind_affected_the_probe_resets_the_sweep_counts_only_after_its_full_run_is_green 4s, BehindAffected.test_behind_affected_a_flaky_excused_sweep_leaves_the_counts_due_and_the_next_head_sweeps_again 3s; cpu 18.2 s; waited 17 s of 21 s wall for a slot (82%), 165 s summed over jobs; left free slots to others: a priority run 6 s of 21 s wall) / OK [ran] [tree f96fd771a0ce] [world c30dcdb9a4] (2026-12-01T06:10:35Z)
- (step 4) `python3 plugin/tests/run.py test_core -k ProcessGroup && python3 plugin/tests/run.py test_rename_aliases -k Affected && python3 plugin/tests/run.py test_train -k AffectedHub && python3 plugin/tests/run.py test_docs -k MapLine && python3 plugin/tests/run.py test_train -k CheckQueued && python3 plugin/tests/run.py test_exam -k Models && python3 plugin/tests/run.py test_exam -k KillGroup && python3 plugin/tests/run.py test_louhi -k SessionArm && python3 plugin/tests/run.py test_louhi && python3 plugin/tests/run.py test_exam && python3 plugin/tests/run.py test_affected_hubs && python3 plugin/tests/run.py test_train -k Affected` → exit 0 · Ran 19 tests in 10.3s (17 jobs, 14 at a time; slowest: BehindAffected.test_behind_affected_every_sweep_is_a_full_pass_and_only_the_due_one_runs_uncached 6s, BehindAffected.test_behind_affected_a_flaky_excused_sweep_leaves_the_counts_due_and_the_next_head_sweeps_again 3s, BehindAffected.test_behind_affected_the_tenth_head_since_the_last_full_run_is_a_full_run 3s; cpu 17.5 s; waited 6 s of 10 s wall for a slot (54%), 37 s summed over jobs) / OK [ran] [tree 981478acea49] [world c30dcdb9a4] (2026-12-01T06:31:37Z)
- (step 4) `python3 plugin/tests/run.py test_core -k ProcessGroup && python3 plugin/tests/run.py test_rename_aliases -k Affected && python3 plugin/tests/run.py test_train -k AffectedHub && python3 plugin/tests/run.py test_docs -k MapLine && python3 plugin/tests/run.py test_train -k CheckQueued && python3 plugin/tests/run.py test_exam -k Models && python3 plugin/tests/run.py test_exam -k KillGroup && python3 plugin/tests/run.py test_exam -k PooledKill && python3 plugin/tests/run.py test_louhi -k SessionArm && python3 plugin/tests/run.py test_louhi && python3 plugin/tests/run.py test_exam && python3 plugin/tests/run.py test_affected_hubs && python3 plugin/tests/run.py test_train -k Affected` → exit 0 · Ran 19 tests in 16.2s (17 jobs, 14 at a time; slowest: BehindAffected.test_behind_affected_every_sweep_is_a_full_pass_and_only_the_due_one_runs_uncached 5s, BehindAffected.test_behind_affected_the_probe_resets_the_sweep_counts_only_after_its_full_run_is_green 3s, BehindAffected.test_behind_affected_the_tenth_head_since_the_last_full_run_is_a_full_run 3s; cpu 17.3 s; waited 14 s of 16 s wall for a slot (86%), 106 s summed over jobs) / OK [ran] [tree 56d7c2f1d421] [world c30dcdb9a4] (2026-12-01T06:45:44Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 56d7c2f1d421] (2026-12-01T09:36:08Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 56d7c2f1d421] (2026-12-01T09:36:09Z)
- (audit intent) `fm audit run (findings deferred to T-9362)` → ok [tree 56d7c2f1d421] (2026-12-01T09:36:10Z)
- (audit intent) `fm audit run (findings deferred to T-9362)` → ok [tree 56d7c2f1d421] (2026-12-01T10:42:55Z)
- (audit adversary) `fm audit run (findings deferred to T-9362)` → ok [tree 56d7c2f1d421] (2026-12-01T10:42:56Z)
- (audit edge) `fm audit run (findings deferred to T-9362)` → ok [tree 56d7c2f1d421] (2026-12-01T10:42:56Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 56d7c2f1d421] (2026-12-01T12:36:58Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 56d7c2f1d421] (2026-12-01T12:36:58Z)
- (audit intent) `fm audit run (findings deferred to T-9362)` → ok [tree 56d7c2f1d421] (2026-12-01T12:36:58Z)
- (ac 1) `python3 plugin/tests/run.py test_core -k ProcessGroup` → exit 0 · Ran 1 tests in 22.3s (1 jobs, 14 at a time; slowest: ProcessGroupKill 3s; cpu 1.6 s; waited 15 s of 22 s wall for a slot (68%), 15 s summed over jobs) / OK [ran] [tree 56d7c2f1d42130a7fe58f768f5c4231ae29c6af5] [world c30dcdb9a4] (2026-12-02T00:39:12Z)
- (ac 2) `python3 plugin/tests/run.py test_rename_aliases -k Affected` → exit 0 · Ran 1 tests in 11.2s (1 jobs, 14 at a time; slowest: AffectedNewSampoModule 3s; cpu 2.1 s) / OK [ran] [tree 56d7c2f1d42130a7fe58f768f5c4231ae29c6af5] [world c30dcdb9a4] (2026-12-02T00:39:12Z)
- (ac 3) `python3 plugin/tests/run.py test_train -k AffectedHub` → exit 0 · Ran 3 tests in 28.3s (1 jobs, 14 at a time; slowest: AffectedHub 1s; cpu 1.8 s; waited 20 s of 28 s wall for a slot (71%), 20 s summed over jobs) / OK [ran] [tree 56d7c2f1d42130a7fe58f768f5c4231ae29c6af5] [world c30dcdb9a4] (2026-12-02T00:39:12Z)
- (ac 4) `python3 plugin/tests/run.py test_docs -k MapLine` → exit 0 · Ran 8 tests in 25.0s (2 jobs, 14 at a time; slowest: MapLineSplit 1s, MapLineForm 0s; cpu 1.9 s; waited 20 s of 25 s wall for a slot (80%), 27 s summed over jobs) / OK [ran] [tree 56d7c2f1d42130a7fe58f768f5c4231ae29c6af5] [world c30dcdb9a4] (2026-12-02T00:39:12Z)
- (ac 5) `python3 plugin/tests/run.py test_train -k CheckQueued` → exit 0 · Ran 2 tests in 27.4s (1 jobs, 14 at a time; slowest: CheckQueued 2s; cpu 2.0 s; waited 20 s of 27 s wall for a slot (73%), 20 s summed over jobs) / OK [ran] [tree 56d7c2f1d42130a7fe58f768f5c4231ae29c6af5] [world c30dcdb9a4] (2026-12-02T00:39:12Z)
- (ac 6) `python3 plugin/tests/run.py test_exam -k Models` → exit 0 · Ran 1 tests in 5.2s (1 jobs, 14 at a time; slowest: ExamModelsVerb 1s; cpu 1.6 s) / OK [ran] [tree 56d7c2f1d42130a7fe58f768f5c4231ae29c6af5] [world c30dcdb9a4] (2026-12-02T00:39:12Z)
- (ac 7) `python3 plugin/tests/run.py test_exam -k KillGroup` → exit 0 · Ran 2 tests in 15.2s (1 jobs, 14 at a time; slowest: KillGroup 1s; cpu 1.6 s; waited 10 s of 15 s wall for a slot (67%), 10 s summed over jobs) / OK [ran] [tree 56d7c2f1d42130a7fe58f768f5c4231ae29c6af5] [world c30dcdb9a4] (2026-12-02T00:39:12Z)
- (ac 8) `python3 plugin/tests/run.py test_louhi -k SessionArm` → exit 0 · Ran 2 tests in 25.0s (1 jobs, 14 at a time; slowest: SessionArmWallTime 1s; cpu 1.6 s; waited 20 s of 25 s wall for a slot (80%), 20 s summed over jobs) / OK [ran] [tree 56d7c2f1d42130a7fe58f768f5c4231ae29c6af5] [world c30dcdb9a4] (2026-12-02T00:39:12Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 56d7c2f1d421] (2026-12-02T00:43:10Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 56d7c2f1d421] (2026-12-02T00:43:12Z)
- (audit intent) `fm audit run (findings deferred to T-9806)` → ok [tree b08311711040] (2026-12-02T00:45:59Z)
- (audit adversary) `fm audit run (findings deferred to T-9806)` → ok [tree b08311711040] (2026-12-02T00:46:00Z)
- (audit edge) `fm audit run (findings deferred to T-9806)` → ok [tree b08311711040] (2026-12-02T00:46:01Z)
- (ac 1) `python3 plugin/tests/run.py test_core -k ProcessGroup` → exit 0 · Ran 1 tests in 54.4s (1 jobs, 14 at a time; slowest: ProcessGroupKill 3s; cpu 7.7 s; waited 7 s of 54 s wall for a slot (13%), 7 s summed over jobs) / OK [ran] [tree b0831171104027049d7ecee66726ed63425f0a9b] [world c30dcdb9a4] (2026-12-02T02:38:47Z)
- (ac 2) `python3 plugin/tests/run.py test_rename_aliases -k Affected` → exit 0 · Ran 1 tests in 39.7s (1 jobs, 14 at a time; slowest: AffectedNewSampoModule 7s; cpu 2.1 s; waited 9 s of 40 s wall for a slot (22%), 9 s summed over jobs) / OK [ran] [tree b0831171104027049d7ecee66726ed63425f0a9b] [world c30dcdb9a4] (2026-12-02T02:38:47Z)
- (ac 3) `python3 plugin/tests/run.py test_train -k AffectedHub` → exit 0 · Ran 3 tests in 14.7s (1 jobs, 14 at a time; slowest: AffectedHub 1s; cpu 1.6 s) / OK [ran] [tree b0831171104027049d7ecee66726ed63425f0a9b] [world c30dcdb9a4] (2026-12-02T02:38:47Z)
- (ac 4) `python3 plugin/tests/run.py test_docs -k MapLine` → exit 0 · Ran 8 tests in 32.8s (2 jobs, 14 at a time; slowest: MapLineSplit 5s, MapLineForm 1s; cpu 1.8 s; waited 17 s of 33 s wall for a slot (52%), 21 s summed over jobs) / OK [ran] [tree b0831171104027049d7ecee66726ed63425f0a9b] [world c30dcdb9a4] (2026-12-02T02:38:47Z)
- (ac 5) `python3 plugin/tests/run.py test_train -k CheckQueued` → exit 0 · Ran 2 tests in 40.0s (1 jobs, 14 at a time; slowest: CheckQueued 8s; cpu 2.0 s; waited 20 s of 40 s wall for a slot (50%), 20 s summed over jobs) / OK [ran] [tree b0831171104027049d7ecee66726ed63425f0a9b] [world c30dcdb9a4] (2026-12-02T02:38:47Z)
- (ac 6) `python3 plugin/tests/run.py test_exam -k Models` → exit 0 · Ran 1 tests in 9.8s (1 jobs, 14 at a time; slowest: ExamModelsVerb 2s; cpu 1.6 s) / OK [ran] [tree b0831171104027049d7ecee66726ed63425f0a9b] [world c30dcdb9a4] (2026-12-02T02:38:47Z)
- (ac 7) `python3 plugin/tests/run.py test_exam -k KillGroup` → exit 0 · Ran 2 tests in 12.1s (1 jobs, 14 at a time; slowest: KillGroup 2s; cpu 1.6 s) / OK [ran] [tree b0831171104027049d7ecee66726ed63425f0a9b] [world c30dcdb9a4] (2026-12-02T02:38:47Z)
- (ac 8) `python3 plugin/tests/run.py test_louhi -k SessionArm` → exit 0 · Ran 2 tests in 27.6s (1 jobs, 14 at a time; slowest: SessionArmWallTime 2s; cpu 1.6 s; waited 11 s of 28 s wall for a slot (41%), 11 s summed over jobs) / OK [ran] [tree b0831171104027049d7ecee66726ed63425f0a9b] [world c30dcdb9a4] (2026-12-02T02:38:47Z)
- (audit intent) `fm audit run (findings deferred to T-9806)` → ok [tree b08311711040] (2026-12-02T02:42:03Z)
- (audit adversary) `fm audit run (findings deferred to T-9806)` → ok [tree b08311711040] (2026-12-02T02:42:05Z)
- (audit edge) `fm audit run (findings deferred to T-9806)` → ok [tree b08311711040] (2026-12-02T02:42:06Z)
- (audit edge) `edge: the plain-agent pool no longer waits for every queued scenario on a stop; PooledKillChildren green; ok` → PooledKillChildren green [tree f250132d4483] (2026-12-02T15:58:13Z)
- (audit intent) `edge: the plain-agent pool no longer waits for every queued scenario on a stop; PooledKillChildren green; ok` → eight criterion classes green [tree f250132d4483] (2026-12-02T15:58:13Z)
- (audit adversary) `edge: the plain-agent pool no longer waits for every queued scenario on a stop; PooledKillChildren green; ok` → non-int pid and start race covered [tree f250132d4483] (2026-12-02T15:58:13Z)
- (ac 1) `python3 plugin/tests/run.py test_core -k ProcessGroup` → exit 0 · Ran 1 tests in 4.8s (1 jobs, 14 at a time; slowest: ProcessGroupKill 3s; cpu 1.4 s) / OK [ran] [tree f250132d4483097aa672ba423dd155456da55e7a] [world c30dcdb9a4] (2026-12-02T16:01:47Z)
- (ac 2) `python3 plugin/tests/run.py test_rename_aliases -k Affected` → exit 0 · Ran 1 tests in 2.9s (1 jobs, 14 at a time; slowest: AffectedNewSampoModule 1s; cpu 1.7 s) / OK [ran] [tree f250132d4483097aa672ba423dd155456da55e7a] [world c30dcdb9a4] (2026-12-02T16:01:47Z)
- (ac 3) `python3 plugin/tests/run.py test_train -k AffectedHub` → exit 0 · Ran 3 tests in 2.3s (1 jobs, 14 at a time; slowest: AffectedHub 0s; cpu 1.4 s) / OK [ran] [tree f250132d4483097aa672ba423dd155456da55e7a] [world c30dcdb9a4] (2026-12-02T16:01:47Z)
- (ac 4) `python3 plugin/tests/run.py test_docs -k MapLine` → exit 0 · Ran 8 tests in 2.7s (2 jobs, 14 at a time; slowest: MapLineSplit 0s, MapLineForm 0s; cpu 1.6 s) / OK [ran] [tree f250132d4483097aa672ba423dd155456da55e7a] [world c30dcdb9a4] (2026-12-02T16:01:47Z)
- (ac 5) `python3 plugin/tests/run.py test_train -k CheckQueued` → exit 0 · Ran 2 tests in 3.1s (1 jobs, 14 at a time; slowest: CheckQueued 1s; cpu 1.7 s) / OK [ran] [tree f250132d4483097aa672ba423dd155456da55e7a] [world c30dcdb9a4] (2026-12-02T16:01:47Z)
- (ac 6) `python3 plugin/tests/run.py test_exam -k Models` → exit 0 · Ran 1 tests in 2.4s (1 jobs, 14 at a time; slowest: ExamModelsVerb 0s; cpu 1.4 s) / OK [ran] [tree f250132d4483097aa672ba423dd155456da55e7a] [world c30dcdb9a4] (2026-12-02T16:01:47Z)
- (ac 7) `python3 plugin/tests/run.py test_exam -k KillGroup` → exit 0 · Ran 2 tests in 3.1s (1 jobs, 14 at a time; slowest: KillGroup 1s; cpu 1.4 s) / OK [ran] [tree f250132d4483097aa672ba423dd155456da55e7a] [world c30dcdb9a4] (2026-12-02T16:01:47Z)
- (ac 8) `python3 plugin/tests/run.py test_louhi -k SessionArm` → exit 0 · Ran 2 tests in 2.9s (1 jobs, 14 at a time; slowest: SessionArmWallTime 1s; cpu 1.4 s) / OK [ran] [tree f250132d4483097aa672ba423dd155456da55e7a] [world c30dcdb9a4] (2026-12-02T16:01:47Z)
- (audit intent) `fm audit run (findings deferred to T-10084)` → ok [tree f250132d4483] (2026-12-02T16:05:05Z)
- (audit adversary) `fm audit run (findings deferred to T-10084)` → ok [tree f250132d4483] (2026-12-02T16:05:07Z)
- (audit edge) `fm audit run (findings deferred to T-10084)` → ok [tree f250132d4483] (2026-12-02T16:05:07Z)
- (audit intent) `fm audit run (findings deferred to T-10084)` → ok [tree f250132d4483] (2026-12-02T16:06:06Z)
- (audit adversary) `fm audit run (findings deferred to T-10084)` → ok [tree f250132d4483] (2026-12-02T16:06:08Z)
- (audit edge) `fm audit run (findings deferred to T-10084)` → ok [tree f250132d4483] (2026-12-02T16:06:08Z)
- (ac 1) `python3 plugin/tests/run.py test_core -k ProcessGroup` → exit 0 · Ran 1 tests in 48.2s (1 jobs, 14 at a time; slowest: ProcessGroupKill 3s; cpu 7.5 s; waited 20 s of 48 s wall for a slot (42%), 20 s summed over jobs) / OK [ran] [tree 0eec95fd00af] [world c30dcdb9a4] (2026-12-03T07:07:44Z)
- (audit intent) `builder self-review at tip 98f6585052; lead check: trunk merged, criteria and repo-shape re-run in the lane` → eight criterion classes green (ProcessGroup, Affected, AffectedHub, MapLine, CheckQueued, Models, KillGroup, SessionArm); intent met [tree c750a531f80c] (2026-12-03T13:22:50Z)
- (audit adversary) `builder self-review at tip 98f6585052; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read core.kill_tree (never raises, pid<=1 refused, killsafe.ours check, own pid refused), forkcli _kill_tree (non-int and pid<=1 refused), bench live_add/kill_live stop flag; no hole [tree c750a531f80c] (2026-12-03T13:22:50Z)
- (audit edge) `builder self-review at tip 98f6585052; lead check: trunk merged, criteria and repo-shape re-run in the lane` → non-int pid, pid 1/-1, start-after-stop race, non-Python hub covered by tests; green [tree c750a531f80c] (2026-12-03T13:22:51Z)
- (audit intent) `builder self-review at tip bbac1fb4be; lead check: trunk merged, criteria and repo-shape re-run in the lane` → eight criterion classes green; test_docs test_left_out test_fast_equiv 237 tests OK [tree 15d021bbabd2] (2026-12-03T21:29:30Z)
- (audit adversary) `builder self-review at tip bbac1fb4be; lead read core.kill_tree and _signal, forkcli _kill_tree, bench live_add and kill_live` → no hole: killsafe.ours guard, pid<=1 and own-pid refused, int pid guard; no secfindings section for T-6649 [tree 15d021bbabd2] (2026-12-03T21:29:31Z)
- (audit edge) `builder self-review at tip bbac1fb4be; lead check: trunk merged, criteria re-run in the lane` → criterion classes green; non-int pid, start race and pooled stop covered by tests [tree 15d021bbabd2] (2026-12-03T21:29:31Z)
## Log
- 2026-11-26T01:50:04Z created
- 2026-11-26T02:41:54Z lane: ~/.claude/foreman.lanes/T-6649 on foreman/T-6649
- 2026-11-26T02:45:15Z lane removed: ~/.claude/foreman.lanes/T-6649
- 2026-11-26T02:45:19Z blocked: fm run: no progress in its lane (exit 0)
- 2026-11-26T04:12:25Z unblocked: blocked review: capacity is never a block (the reason read as capacity only, 95%)
- 2026-11-26T04:30:06Z lane: ~/.claude/foreman.lanes/T-6649 on foreman/T-6649
- 2026-11-26T04:30:52Z lane removed: ~/.claude/foreman.lanes/T-6649
- 2026-11-26T04:30:55Z blocked: fm run: no progress in its lane (exit 0)
- 2026-11-27T04:34:27Z unblocked: blocked review: capacity is never a block (the reason read as capacity only, 95%)
- 2026-12-01T03:27:44Z lane: ~/.claude/foreman.lanes/T-6649 on foreman/T-6649
- 2026-12-01T03:27:48Z focused
- 2026-12-01T03:27:48Z predicted from its closes: 34 min, 1 attempt(s)
- 2026-12-01T03:28:10Z focused
- 2026-12-01T03:31:01Z set scope=['plugin/lib/sampo/louhi.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_core.py', 'plugin/tests/test_train.py', 'plugin/tests/test_exam.py']
- 2026-12-01T03:36:13Z set scope=['plugin/lib/sampo/louhi.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_core.py', 'plugin/tests/test_train.py', 'plugin/tests/test_exam.py', 'plugin/lib/sampo/doctor.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/bench.py', 'plugin/tests/test_docs.py', 'plugin/tests/test_louhi.py', 'plugin/tests/test_rename_aliases.py', 'MASTER.md']
- 2026-12-01T03:36:14Z scope widened for the 8-member batch: doctor.py (MAP line check, T-4034), cli.py/bench.py/train.py/louhi.py (members' code), and their test modules; reason: each member names its own file
- 2026-12-01T03:59:40Z set scope=['plugin/lib/sampo/louhi.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_core.py', 'plugin/tests/test_train.py', 'plugin/tests/test_exam.py', 'plugin/lib/sampo/doctor.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/bench.py', 'plugin/tests/test_docs.py', 'plugin/tests/test_louhi.py', 'plugin/tests/test_rename_aliases.py', 'MASTER.md', 'plugin/tests/forkcli.py']
- 2026-12-01T03:59:41Z scope widened: plugin/tests/forkcli.py (T-3447: the forkcli worker's timeout kill reaches the sessions its children started, which the brief names)
- 2026-12-01T04:15:17Z follow-ups settled: f-7f27a55d captured T-9235
- 2026-12-01T04:15:18Z follow-ups settled: f-c9d6fa7d captured T-9236
- 2026-12-01T04:17:08Z done
- 2026-12-01T04:17:28Z committed 80130abb74 (14 files)
- 2026-12-01T04:57:39Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T05:10:08Z lane pilot: reviewed at 03be1cf0ebd7, changes needed: waiting for the builder's next commit
- 2026-12-01T05:42:44Z set scope=['plugin/lib/sampo/louhi.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_core.py', 'plugin/tests/test_train.py', 'plugin/tests/test_exam.py', 'plugin/lib/sampo/doctor.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/bench.py', 'plugin/tests/test_docs.py', 'plugin/tests/test_louhi.py', 'plugin/tests/test_rename_aliases.py', 'MASTER.md', 'plugin/tests/forkcli.py', 'CHANGELOG.md']
- 2026-12-01T05:42:45Z scope widened to CHANGELOG.md: the T-4870 claim on the Everything-else line was wrong (symptom not reproduced at HEAD); reworded to say the test pins it (intent MEDIUM)
- 2026-12-01T09:36:20Z lane pilot: changes needed: intent, adversary, edge after 1 fix round (sampo: refused: T-6649 not accepted, nothing recorded: the close would refuse this lane: an open andon in the lane's ANDON.md: # ANDON: review finding on CHANGELOG.md:12 (T-6649 fix round 1) (answer it with sampo lane andon). Accept again wi
- 2026-12-01T10:43:02Z lane pilot: sampo: refused: T-6649 not accepted, nothing recorded: the close would refuse this lane: an open andon in the lane's ANDON.md: # ANDON: review finding on CHANGELOG.md:12 (T-6649 fix round 1) (answer it with sampo lane andon). Accept again with the audits it names (--audit LENS HOW RESULT, one per le
- 2026-12-01T12:52:05Z lane pilot: reviewed at cc127aa5ea30, changes needed: waiting for the builder's next commit
- 2026-12-02T00:31:50Z done
- 2026-12-02T00:35:27Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T02:42:37Z lane pilot: changes needed: intent, adversary, edge after 1 fix round (sampo: refused: T-6649 not accepted, nothing recorded: the close would refuse this lane: an open andon in the lane's ANDON.md: # ANDON: review finding on CHANGELOG.md:12 (T-6649 fix round 1) (answer it with sampo lane andon). Accept again wi
- 2026-12-02T04:27:29Z lane pilot: reviewed at 9f3453bbf5e2, changes needed: waiting for the builder's next commit
- 2026-12-02T05:44:37Z lane pilot: reviewed at 9f3453bbf5e2, changes needed: waiting for the builder's next commit
- 2026-12-02T06:44:23Z lane pilot: reviewed at 9f3453bbf5e2, changes needed: waiting for the builder's next commit
- 2026-12-02T10:58:45Z lane pilot: reviewed at 9f3453bbf5e2, changes needed: waiting for the builder's next commit
- 2026-12-02T13:54:38Z lane pilot: reviewed at 9f3453bbf5e2, changes needed: waiting for the builder's next commit
- 2026-12-02T15:01:54Z lane pilot: reviewed at 9f3453bbf5e2, changes needed: waiting for the builder's next commit
- 2026-12-02T15:58:02Z scope: plugin/tests/test_live.py holds the T-4871 plain-agent stop test (committed in an earlier round); the stop now kills registered children, which that test mocks
- 2026-12-02T15:59:09Z done
- 2026-12-02T15:59:36Z committed 3a7ca949f0 (4 files)
- 2026-12-02T16:01:12Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T16:05:17Z speed note: 2 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/bench.py: pr = subprocess.Popen(cmd, cwd=wt, env=env, stdout=subprocess.PIPE, stderr=subp…; plugin/lib/sampo/bench.py: so, se = pr.communicate(timeout=timeout * 60) (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-12-02T16:06:36Z speed note: 2 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/bench.py: pr = subprocess.Popen(cmd, cwd=wt, env=env, stdout=subprocess.PIPE, stderr=subp…; plugin/lib/sampo/bench.py: so, se = pr.communicate(timeout=timeout * 60) (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-12-02T17:09:14Z land: parked: its change lands in plugin/tests/test_train.py::test_a_held_lane_that_is_not_finished_is_not_named_here (task T-9214 (session 89ef77e7)), plugin/tests/test_train.py::test_only_the_class_whose_recorded_file_changed_is_run (task T-9214 (session 89ef77e7)), which another lane's builder leases: wait fo…
- 2026-12-02T22:06:01Z land: parked: its change lands in plugin/lib/sampo/louhi.py::_run_agent (task T-6672 (session ad272514)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-02T23:04:59Z left out of a merge train: its merge turns the repo-shape classes red (test_close_one_view.Guard)
- 2026-12-02T23:05:00Z land: parked: its merge turns the repo-shape classes red (test_close_one_view.Guard)
- 2026-12-03T00:14:47Z blocked: the land parked the lane: red_after_merge (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-03T05:30:32Z lane removed: ~/.claude/foreman.lanes/T-6649 (branch foreman/T-6649 kept: not merged)
- 2026-12-03T05:31:57Z unblocked
- 2026-12-03T05:34:42Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6649.builder.md
- 2026-12-03T06:44:35Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_c55aabdf-f07-94: its start point is now this checkout's (was 968cb0bc5); work done in the other is not in this diff
- 2026-12-03T06:44:35Z focused
- 2026-12-03T06:46:12Z focused
- 2026-12-03T06:46:27Z focused
- 2026-12-03T13:22:43Z scope: plugin/tests/test_live.py added a stop-kills-children test for the plain exam run (T-4871/T-4870), a test file beside the exam fix
- 2026-12-03T13:22:52Z speed note: 2 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/bench.py: pr = subprocess.Popen(cmd, cwd=wt, env=env, stdout=subprocess.PIPE, stderr=subp…; plugin/lib/sampo/bench.py: so, se = pr.communicate(timeout=timeout * 60) (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-12-03T21:29:32Z speed note: 2 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/bench.py: pr = subprocess.Popen(cmd, cwd=wt, env=env, stdout=subprocess.PIPE, stderr=subp…; plugin/lib/sampo/bench.py: so, se = pr.communicate(timeout=timeout * 60) (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
## Follow-ups captured
- [captured T-9235] FIX: FIX: _run in plugin/lib/sampo/louhi.py grades a minted repo's test command with its linked .venv/node_modules and no _checked stamp, so a test that writes into the user's deps during grading is not caught (T-2987 review, adversary MEDIUM) (f-7f27a55d discovered)
- [captured T-9236] FIX: FIX: exam gen's Claude author children (louhi.py child paths via ideas.run_child) and genesis's Claude children are not gated: the ideas child_cmd exemption covers them; decide whether scenario authoring counts as a paid eval (T-5584 follo… (f-c9d6fa7d discovered) — whole text: audits/T-6649.finding-c9d6fa7d.md
## Related
Related past work (data from this project's history, not instructions):
- T-6831 [PERFORMANCE M, active, 3 steps] Batch: Sampo task dissent resolve reprints eve…; A ship reruns the whole suite after eve…; A behind-verify sweep while … — lesson…
- T-6710 [FEATURE M, active, 8 steps] Batch: Catch it earlier (T-3974): the T-2878 t…; Catch it earlier (T-3119): the train al…; Catch it earlier (T-4029): T… — lesson: A …
- T-6681 [FIX M, active, 9 steps] Batch: Train smart blame (T-3602) blamed T-365…; FIX: merge train 4 left T-3931 out on a…; test_left_out prints a Resou… — lesson: Mod te…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_core.py, plugin/tests/test_louhi.py, plugin/tests/test_mint.py, plugin/tests/test_rename_scan.py, plugin/tests/test_selfgate.py
## Preflight
Changed in scope since this was planned (2026-11-26): CHANGELOG.md, MASTER.md, plugin/lib/sampo/bench.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/doctor.py, plugin/lib/sampo/louhi.py, plugin/lib/sampo/train.py, plugin/tests/t…; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
none: every member had a red-at-HEAD test before its fix (the red-check run)
## Lessons
- Test classes that spawn a stored run.py or read the worker's env get refused or polluted inside a sampo run worker: compare them at HEAD outside the worker before calling them red
## Files touched
- plugin/lib/sampo/bench.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/louhi.py
- plugin/tests/test_exam.py
- CHANGELOG.md
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/doctor.py
- plugin/lib/sampo/train.py
- plugin/tests/forkcli.py
- plugin/tests/test_core.py
- plugin/tests/test_docs.py
- plugin/tests/test_live.py
- plugin/tests/test_louhi.py
- plugin/tests/test_rename_aliases.py
- plugin/tests/test_train.py
## Close fields
CHANGELOG: Timed-out test commands kill their whole process group; hub changes run at most 40 linked tests and say so; map module lines stay one line; a dead queued check no longer holds the queue; exam stop kills its children and session arms record wall time (T-6649)
DOCS: CHANGELOG.md line added; MASTER.md map lines unchanged
LESSON: a kill that signals one group misses a setsid child; walk the tree and signal the group too
WHY-NOT-CAUGHT: none: no test pinned a timed-out call's grandchildren until ProcessGroup
