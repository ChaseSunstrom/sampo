---
id: T-4538
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-13T00:38:48Z
updated: 2026-11-15T15:35:04Z
builder_model: haiku
base: 3d341345a9b66ca9916f72371981627bb0c101d0
base_tree: cd464165402148214c4fce6f85918404cf24b75e
predict_minutes: 35
predict_attempts: 1
plan0_at: 2026-11-13T14:08:11Z
plan0_scope: []
builder_returned: 2026-11-13T14:29:17Z
lane_stop: merged 2026-11-13T15:10:44Z
lane_verified: 35feb19aa1fd6c545afa477a677583c66a0c8acd
group: lane leases and cleanup
verified: strong
unproven: [docs]
---
# FIX: an orphaned test run (its sampo check or builder parent gone) keeps holding CPU…
## Raw request
> FIX: an orphaned test run (its sampo check or builder parent gone) keeps holding CPU slots: on 2026-11-12 a run.py in a builder lane ran 33 minutes reparented to init with nobody reading its result. run.py ends itself when its parent is gone (prctl PDEATHSIG as its classes already do, or a parent-pid poll), unless started detached on purpose
## Interpretation
Reading 1 (chosen): a test run whose parent is gone has nobody to read its result, so plugin/tests/run.py ends itself (and its class jobs, releasing the slots) soon after its parent exits, unless it was started detached on purpose. Reading 2 (ruled out): a sweeper that kills old run.py processes; it guesses at ownership and can kill a wanted detached run.
## Assumptions (confidence)
## Acceptance criteria
- [x] a run.py whose parent process exits ends itself within about 10 s and leaves no class job or held slot behind; with the keep-running switch set it finishes as before — verify with `python3 plugin/tests/run.py test_run_orphan`
## Non-goals
No sweeper; no change to how slots are counted; detached runs Sampo starts on purpose keep running.
## Approach (options → choice → why)
1) use what exists: run.py's class jobs already die with their parent (PDEATHSIG); the top process does the same for its own parent, with a parent-pid poll where prctl is missing, and a switch (an env the detached starters set, classified in OPERATOR_SWITCHES) to keep running. Likely outcome: an orphan ends within seconds; fails if: a wanted background run is started without the switch, so the starters Sampo has (check --bg, the land, the verify) are read and set it where they detach. 2) a sweeper in sampo doctor. Likely outcome: orphans end at the next doctor; fails if: it kills a wanted run. 3) do less: only show orphans in the slot listing. Likely outcome: seen sooner; fails if: nobody looks, as on 2026-11-12 for 33 minutes. Choice 1 (85%): the mechanism is already in the file for the jobs.
## Risks and rollback
Risk: a run started by a short-lived wrapper (a shell that execs or exits) dies early; the test covers a parent that execs versus one that exits, and the switch covers detached starts. Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] failing tests in plugin/tests/test_run_orphan.py (a parent that exits mid-run: the run and its jobs are gone and no slot file is held; the switch keeps it), then the parent-death exit in run.py, the switch classified in OPERATOR_SWITCHES and set by Sampo's own detached starters; map entry
## Resume here
<!-- auto -->
- 2026-11-13T14:11:09Z step 1/1: failing tests in plugin/tests/test_run_orphan.py (a parent that exits mid-run: the run and its jobs are gone and no slot file is held; the switch keeps it), then the parent-death exit in run.py, the switch classified in OPERATOR_SWITCHES and set by Sampo's own detached starters; map entry
- git: worktree-agent-a815b6f532ab90dac; 1 uncommitted: plugin/tests/test_run_orphan.py
- touched since last checkpoint: plugin/tests/test_run_orphan.py
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_run_orphan` → ✗ exit 1 · Ran 3 tests in 18.0s (1 jobs, 8 at a time; slowest: Orphan 15s; cpu 3.1 s) / FAILED (1 classes: test_run_orphan.Orphan) [ran] [tree 8e820a0d69ae] [world c30dcdb9a4] (2026-11-13T14:11:55Z)
- (step 1) `python3 plugin/tests/run.py test_run_orphan` → ✗ exit 1 · Ran 3 tests in 11.4s (3 jobs, 8 at a time; slowest: Orphan.test_an_orphaned_run_ends_within_ten_seconds_with_its_class_and_slot 10s, Orphan.test_the_keep_switch_lets_a_detached_run_finish_after_its_pa [ran] [tree 8e820a0d69ae] [world c30dcdb9a4] (2026-11-13T14:12:09Z)
- (ac 1) `python3 plugin/tests/run.py test_run_orphan` → exit 0 · Ran 3 tests in 11.6s (3 jobs, 8 at a time; slowest: Orphan.test_the_keep_switch_lets_a_detached_run_finish_after_its_parent 5s, Orphan.test_an_orphaned_run_ends_within_ten_seconds_with_its_class_and_s [ran] [tree 3b51b4793b9b] [world c30dcdb9a4] (2026-11-13T14:13:00Z)
- (step 1) `python3 plugin/tests/run.py test_run_orphan` → exit 0 · Ran 0 tests in 2.8s (0 jobs, 8 at a time; slowest: ; cpu 1.1 s); 3 more green in the cache / OK [ran] [tree 3b51b4793b9b] [world c30dcdb9a4] (2026-11-13T14:13:06Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_run_orphan` → exit 0 · Ran 3 tests in 5.0s (3 jobs, 8 at a time; slowest: Orphan.test_the_keep_switch_lets_a_detached_run_finish_after_its_parent 4s, Orphan.test_an_orphaned_run_ends_within_ten_seconds_with_its_class_and_sl [ran] [tree 51f4acef72f4] [world c30dcdb9a4] (2026-11-13T14:29:07Z)
- (audit intent) `read the builder's report and andon for commits 3662196a2 and 71208eb3c; merged trunk 3d341345a (tip 7636f7d6e)` → run.py watches the process that started it and ends itself and its classes when that process is gone, freeing the slots; SAMPO_KEEP_ORPHAN=1 keeps a run detached on purpose. The andon's deviation is accepted: Sampo's own starters stay alive as the parent, so setting the switch there would bring the bug back [tree cd4641654021] (2026-11-13T14:37:36Z)
- (audit edge) `asked about a starter that died before run.py began, and a class started after the kill loop` → a run whose parent is already init at start is never detected (named, left); a late class dies by its own parent-death signal; the killed run's temp folder is swept by the next run [tree cd4641654021] (2026-11-13T14:37:36Z)
- (audit adversary) `asked whether a wanted background run can now be killed, and how sure the 10 s bound is` → a run started through a wrapper that stays alive (timeout, nice, bash -c, a detached script) keeps its parent; a shell that exits right after starting it would end the run unless the switch is set. The bound was measured on a quiet machine. The builder ran test_run_orphan, test_slots, test_slot_small_wait, test_suite_hygiene, test_selfcheck and the six shape modules at 71208eb3c: 519 tests, OK; red before the fix, 2 of 3 [tree cd4641654021] (2026-11-13T14:37:37Z)
- (ac 1) `python3 plugin/tests/run.py test_run_orphan` → exit 0 · Ran 3 tests in 8.9s (1 jobs, 8 at a time; slowest: Orphan 6s; cpu 3.4 s) / OK [ran] [tree fad6560d6949] [world c30dcdb9a4] (2026-11-15T15:29:43Z)
- (audit self) `self: its lane was merged and gated by a train earlier and reviewed at that time (see its log); today its criteria were re-run on trunk by this close` → no findings [tree fad6560d6949] (2026-11-15T15:29:43Z)
## Log
- 2026-11-13T00:38:48Z created
- 2026-11-13T08:40:30Z planned: it has criteria and steps
- 2026-11-13T14:07:57Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4538.builder.md
- 2026-11-13T14:08:11Z focused
- 2026-11-13T14:08:11Z predicted from its closes: 35 min, 1 attempt(s)
- 2026-11-13T15:10:44Z merged worktree-agent-a815b6f532ab90dac in merge train
- 2026-11-13T15:15:15Z verified: the full suite is green on 35feb19aa, which contains 35feb19aa
- 2026-11-14T01:09:36Z land --merged: left active: its lane has uncommitted work (ANDON.md): commit it or remove it, nothing is discarded
- 2026-11-14T03:26:11Z andon answered 2026-11-13: the builder's assumption stands. Sampo's own starters stay alive as the parent of the run they start, so none sets SAMPO_KEEP_ORPHAN; a starter that must exit on purpose sets it for its run. ANDON.md removed.
- 2026-11-14T03:42:44Z land --merged: left active: no close fields on its brief (none came from a builder's report: it held no CHANGELOG line, or none stopped here)
- 2026-11-14T15:07:38Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a815b6f532ab90dac; dropped: disk at 100%: the lane is clean and every commit of its branch is on the trunk; only caches are left in it
- 2026-11-15T15:29:26Z focused
- 2026-11-15T15:35:04Z done
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4267 [PERFORMANCE M, done, 4 steps] Tests cost part A (T-4266): two runs never run the same test class on the same inputs at once — lesson: A shortcut around a cache m…
- T-4268 [PERFORMANCE M, done, 5 steps] Tests cost part B (T-4266): a red run leaves a record; the per-class times are shared by every worktree — lesson: A record shared a…
- T-3663 [PERFORMANCE M, dropped, 4 steps] Test classes start from a pre-imported fork server: run.py spawns a fresh python per…
- decision 2026-11-06: No new builder lanes until T-3252's slot pool lands
- similar past tasks were M: consider --tier M
- similar finished tasks took 4–5 steps
## Plan gaps
- failed first: step 1 failing tests in plugin/tests/test_run_orphan.py (a parent that exits mid-run: the run and its jobs…
## Files touched
- plugin/tests/test_run_orphan.py
- plugin/tests/run.py
- docs/map/ops-1.md
- ANDON.md
