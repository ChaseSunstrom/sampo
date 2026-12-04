---
id: T-4677
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-14T22:39:16Z
updated: 2026-11-14T22:48:13Z
base: c0dab379f4129b2e64f90fc70e3f1a48600155ae
base_tree: 8820375a1bddf9404cdb2f061ad15cb81cf061fe
predict_minutes: 34
predict_attempts: 1
plan0_at: 2026-11-14T22:39:21Z
plan0_scope: []
verified: strong
---
# Trunk red on this machine: test_migrate and the restore drill judge the live machine's lane folders (a real snapshot names another project's lane that is gone)
## Raw request
> Trunk red on this machine: test_migrate and the restore drill judge the live machine's lane folders (a real snapshot names another project's lane that is gone)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] fsck --record skips lanes and the restore checks use it, so a restored record with a lane whose folder is gone reads back clean — verify with `python3 plugin/tests/run.py test_migrate test_reliability_tools test_drill`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing test; the flag; restore checks use it; modules green
## Resume here
## Docs impact
## Verification evidence
- `python3 plugin/tests/run.py test_reliability_tools test_drill test_migrate` → ✗ exit 1 · Ran 46 tests in 42.8s (14 jobs, 8 at a time; slowest: Migrate.test_a_run_killed_after_the_move_resumes 5s, Migrate.test_moves_links_backs_up_and_the_record_reads_back 5s, Migrate.test_undo_restores_the_old_layout_byte_for_byte 5s; cpu 34.9 s; waited 10 s of 43 s wall for a slot (23%), 44 s summed over jobs); 13 more green in the cache / FAILED (4 classes: test_drill.RestoreDrill, test_reliability_tools.Fsck, test_migrate.Migrate.test_a_run_killed_after_the_move_resumes, test_migrate.Migrate.test_moves_links_backs_up_and_the_record_reads_back) (start tree + this task's tests) [ran] [tree 08d91c93fffd] [world c30dcdb9a4] (2026-11-14T22:43:54Z)
- `python3 plugin/tests/run.py test_reliability_tools test_drill test_migrate` → exit 0 · Ran 0 tests in 2.6s (0 jobs, 8 at a time; slowest: ; cpu 2.2 s); 59 more green in the cache / OK [ran] [tree 08d91c93fffd] [world c30dcdb9a4] (2026-11-14T22:43:54Z)
- (step 1) `python3 plugin/tests/run.py test_reliability_tools test_drill test_migrate` → exit 0 · Ran 15 tests in 8.6s (1 jobs, 8 at a time; slowest: Fsck 5s; cpu 4.1 s); 44 more green in the cache / OK [ran] [tree 08d91c93fffd] [world c30dcdb9a4] (2026-11-14T22:44:17Z)
- (ac 1) `python3 plugin/tests/run.py test_migrate test_fsck test_drill_restore` → ✗ exit 1 · run.py: no test matches test_fsck, test_drill_restore [ran] [tree 08d91c93fffd] [world c30dcdb9a4] (2026-11-14T22:44:40Z)
- `python3 plugin/tests/run.py test_reliability_tools test_drill test_migrate` → exit 0 · reused: the same command passed on this tree and world at 2026-11-14T22:44:17Z [ran] [tree 08d91c93fffd] [world c30dcdb9a4] (2026-11-14T22:44:40Z)
- (ac 1) `python3 plugin/tests/run.py test_migrate test_reliability_tools test_drill` → exit 0 · Ran 5 tests in 5.7s (1 jobs, 8 at a time; slowest: GateLock 1s; cpu 2.9 s); 54 more green in the cache / OK [ran] [tree 08d91c93fffd] [world c30dcdb9a4] (2026-11-14T22:45:09Z)
- `python3 plugin/tests/run.py test_reliability_tools test_drill test_migrate` → exit 0 · reused: the same command passed on this tree and world at 2026-11-14T22:44:40Z [ran] [tree 08d91c93fffd] [world c30dcdb9a4] (2026-11-14T22:45:09Z)
- (audit edge) `self: diff read whole (fsck gains lanes=False behind --record; the restore checks and test_migrate call it; plain fsck unchanged, its lane test still green); cause read from the failing output: the newest real upgrade snapshot names another project's open task whose lane folder was removed from this machine on 2026-11-14, so the trunk went red with no commit` → plain fsck and doctor still report broken lanes; --record with --fix still removes stale locks; a verb with a flag is split on spaces in both callers [tree 08d91c93fffd] (2026-11-14T22:45:09Z)
- (audit intent) `self: diff read whole (fsck gains lanes=False behind --record; the restore checks and test_migrate call it; plain fsck unchanged, its lane test still green); cause read from the failing output: the newest real upgrade snapshot names another project's open task whose lane folder was removed from this machine on 2026-11-14, so the trunk went red with no commit` → a restore rehearsal judges the record, never the live machine's folders [tree 08d91c93fffd] (2026-11-14T22:45:09Z)
- (audit self) `self: diff read whole (fsck gains lanes=False behind --record; the restore checks and test_migrate call it; plain fsck unchanged, its lane test still green); cause read from the failing output: the newest real upgrade snapshot names another project's open task whose lane folder was removed from this machine on 2026-11-14, so the trunk went red with no commit` → no findings [tree 08d91c93fffd] (2026-11-14T22:45:09Z)
## Log
- 2026-11-14T22:39:16Z created
- 2026-11-14T22:39:21Z focused
- 2026-11-14T22:39:21Z predicted from its closes: 34 min, 1 attempt(s)
- 2026-11-14T22:44:52Z criterion 1 verify: `python3 plugin/tests/run.py test_migrate test_fsck test_drill_restore` → `python3 plugin/tests/run.py test_migrate test_reliability_tools test_drill`
- 2026-11-14T22:48:05Z done
- 2026-11-14T22:48:13Z committed 1dff8583d (6 files)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- decision 2026-11-13: [confidence: 90%] Snapshot before a one-way step: failing tests in plugin/tests/test_disk_pressure.py (doctor thresholds with a patched disk reading…
- T-2652 [FEATURE M, done, 3 steps] fm drill --restore [NAME]: restore an upgrade snapshot into a temp home and prove each project's record reads back (ledger chain, fsck,…
- T-4541 [FIX S, done, 1 steps] FIX: test_bench_swe reads the machine's real free disk, so trunk goes red (and every train refuses 'the base is red') whenever the disk is …
- T-4137 [FIX S, active, 3 steps] FIX: CI flake: test_speed_promises.Live.test_the_hook_budgets_hold_in_the_live_bench…
- similar finished tasks took 1–3 steps
## Why not caught
test_migrate staged a real snapshot and ran fsck against the live machine's lane folders; no test removed a lane folder after a snapshot, and the gate's base check read a green cached before the machine changed
## Lessons
- A test or rehearsal that stages real machine data must not also judge the live machine: one removed folder turned the trunk red with no commit, and three gates blamed three lanes for it.
## Files touched
- plugin/tests/test_reliability_tools.py
- plugin/tests/test_drill.py
- plugin/lib/sampo/doctor.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/drill.py
- plugin/tests/test_migrate.py
