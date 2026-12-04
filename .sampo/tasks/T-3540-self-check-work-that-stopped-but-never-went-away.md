---
id: T-3540
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-06T22:00:30Z
updated: 2026-11-22T01:47:08Z
rival_at: 2026-11-06T22:16:53Z
rival_split: true
base: 11a7f66f9f8e3f84947fe13f2052fe436efacc0a
base_tree: 1fa622173f77df8ae61ce312aba8cb3ef73f9bb1
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-06T22:17:16Z
plan0_scope: []
lane_stop: merged 2026-11-22T00:04:59Z
reviewed_tip: dba3e58db5c1b855ffcf063586d7938da6dcc43d
lane_verified: 3b7dcecb4466e0ce445b3e7ea380d2fa201dbc83
verified: strong
---
# Self-check: work that stopped but never went away: lanes of closed tasks and lanes with no task still on disk, and background jobs or subagents alive hours after their work ended, named with counts and ages and cleaned when safe
## Raw request
> Self-check: work that stopped but never went away: lanes of closed tasks and lanes with no task still on disk, and background jobs or subagents alive hours after their work ended, named with counts and ages and cleaned when safe
## Interpretation
Reading 1 (chosen): name leftovers in sampo next (selfcheck lines, counts and ages) and remove a closed task's lane at its own close once merged; stopping jobs stays the agent's call. Reading 2 (ruled out): an automatic reaper that deletes lanes and kills jobs itself: it could kill a resumed, working agent or drop unmerged work, and the user asked to be told, not surprised.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo next names lanes whose task is closed (removed by the next close or sampo tidy), lanes with no task, and background jobs or subagents running past LONG_JOB_S whose work ended, each with its count and age, and a close removes its own task's merged lane — verify with `python3 plugin/tests/run.py test_selfcheck`
## Non-goals
## Approach (options → choice → why)
1) Two selfcheck checks over existing state (git worktree list via a lanes.listing helper; the Stop hook's drive since plus a since_at stamp joined with ledger subagent events) and a close-time lanes.close_lane. Likely outcome: named within one 300 s cache window; fails if: the engine's job ids differ from SubagentStop's agent_id (checked live: they match). 2) A reaper process that kills old jobs and removes lanes. Fails if: a resumed agent or an unmerged lane is destroyed. 3) do less: only widen sampo tidy. Likely outcome: still never said unasked, the original miss. Choice 1 (80%): cheapest reads, cached, no new process, removal only when merged and clean (remove() refuses uncommitted work).
## Risks and rollback
## Execution prompt
## Steps
1. [x] leftover lanes and long-lived background work as self-checks, test-first
2. [x] a close removes its task's merged lane
## Resume here
## Docs impact
docs/map/files-lib-4.md (the fmselfcheck line)
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_selfcheck` → ✗ exit 1 · Ran 11 tests in 50.0s (11 jobs, 16 at a time; slowest: SelfCheck.test_a_close_removes_its_own_merged_lane_and_keeps_an_unmerged_one 6s, SelfCheck.test_the_users_asks_not_landed_are_counted_oldest_firs [ran] [tree 8259d3857145] [world 2f1906870a] (2026-11-06T22:19:44Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_selfcheck` → exit 0 · Ran 11 tests in 8.2s (1 jobs, 16 at a time; slowest: SelfCheck 7s) / OK [ran] [tree 097bbea57e26] [world 2f1906870a] (2026-11-06T22:21:55Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_selfcheck.SelfCheck.test_a_close_removes_its_own_merged_lane_and_keeps_an_unmerged_one test_lanes test_lane_train` → exit 0 · Ran 224 tests in 62.5s (196 jobs, 16 at a time; slowest: LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, ProbeProvisional.test_revert_route_restores_the_dearer_pick_and_pauses_ [ran] [tree 097bbea57e26] [world 2f1906870a] (2026-11-06T22:23:25Z)
- (audit intent) `read the rework diff: selfcheck leftover_lanes and long_background, lanes.listing and close_lane, finish's call, the Stop hook's since stamping` → leftover lanes (closed or missing task) and background jobs past LONG_JOB_S whose agent reported are named with count and age, cut lists say what they left out; a hand close removes its merged lane; the train's own close keeps removing its lane [tree 21b52b2073ae] (2026-11-18T06:47:23Z)
- (audit edge) `a close from inside a lane, an unmerged tip, uncommitted or ignored files, a train close, a Stop that returns early` → close_lane does nothing inside a lane or for an unmerged tip; remove() refuses dirty or ignored files and the lane is kept with the reason; a train close is skipped by its audit text; an early Stop can leave since stale, harmless as long_background needs a ledger report (noted) [tree 21b52b2073ae] (2026-11-18T06:47:23Z)
- (audit operator) `the self-check lines a session reads each turn` → two short lines with counts and ages; test_selfcheck 26 OK, test_hooks 311 OK, drive and wait modules 87 OK, shape modules OK [tree 21b52b2073ae] (2026-11-18T06:47:23Z)
- (audit intent) `fm-reviewer 2026-11-19: I compared each of the six findings with the fix diff and the lane's code, and read the three new tests against the code paths they exercise.` → Both MEDIUM findings are fixed with tests that fail on the old code. The two LOW code findings are fixed. The docs fold is done. The ledger look-back finding is left unchanged, and the fixer's reason holds. [tree 0d1212eb9828] (2026-11-19T14:20:05Z)
- (audit edge) `fm-reviewer 2026-11-19: I traced _drive_push for a Stop with bg=[], bg=None, since empty and since non-empty, and traced close_lane/remove for an OSError and for leftover processes.` → One narrowing: with no work, bg empty or None and since empty, scan-found subagents the engine omits are no longer dated (LOW). The OSError and leftover-process paths behave correctly. [tree 0d1212eb9828] (2026-11-19T14:20:06Z)
- (audit adversary) `fm-reviewer 2026-11-19: I looked at what close_lane now prints and what the Stop hook reads, and checked the audit-prefix guard against LAND_AUDIT.` → Process command names (local data) are printed in the close note and nothing in the diff weakens a guard. The audit check is now tied to the train's own constant, which is stricter than the old literal. No new leak or bypass. [tree 0d1212eb9828] (2026-11-19T14:20:06Z)
- (audit operator) `fm-reviewer 2026-11-19: I multiplied out the cost of the 6000-row events tail per Stop across idle, listed-job and work cases.` → An idle Stop with no listed job and nothing dated now does zero scans, so the hook's p95 bench is not hurt. A Stop with a list or dated jobs pays one scan per Stop, as before the lane. No bench number was recorded, which the fixer disclosed. The import added to cli.py runs once per close. [tree 0d1212eb9828] (2026-11-19T14:20:06Z)
- (audit edge) `lane tip read before restarting its check: unchanged since its last accept; the hold said the checker changed or the run was cut off` → met: no new commit on the lane; its earlier lenses stand and the check runs again at the same tip [tree 0d1212eb9828] (2026-11-19T16:56:17Z)
- (audit intent) `read dba3e58db: a docs/map-only commit that leaves one bullet for the module where the trunk merge had kept a stale copy beside trunk's own; git show --stat confirms no code or test changed` → met: the lane's own change is as reviewed; the map now carries its clause once [tree 2a94557c0821] (2026-11-19T17:18:21Z)
- (audit adversary) `read dba3e58db: a docs/map-only commit that leaves one bullet for the module where the trunk merge had kept a stale copy beside trunk's own; git show --stat confirms no code or test changed` → holds: text only, no input, path or command changed [tree 2a94557c0821] (2026-11-19T17:18:21Z)
- (audit edge) `read dba3e58db: a docs/map-only commit that leaves one bullet for the module where the trunk merge had kept a stale copy beside trunk's own; git show --stat confirms no code or test changed` → met: one bullet per module change, the trunk entry's newer clauses kept [tree 2a94557c0821] (2026-11-19T17:18:21Z)
- (audit operator) `read dba3e58db: a docs/map-only commit that leaves one bullet for the module where the trunk merge had kept a stale copy beside trunk's own; git show --stat confirms no code or test changed` → met: the map shard shrinks by the copy; no runtime change [tree 2a94557c0821] (2026-11-19T17:18:22Z)
- (audit maintainer) `read dba3e58db: a docs/map-only commit that leaves one bullet for the module where the trunk merge had kept a stale copy beside trunk's own; git show --stat confirms no code or test changed` → met: no near-copy bullets left for the module (mapdups.py over every lane) [tree 2a94557c0821] (2026-11-19T17:18:22Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → self docs: MASTER.md lacks fm measure · ✗ exit 1 · Ran 15 tests in 38.6s (4 jobs, 4 at a time; slowest: RenameAliases 17s, LeftOut 0s, EnvClassified 0s; cpu 14.0 s); joined 1 (10 tests green in a run beside this one) / OK [ran] [tree 2a94557c0821] [world c30dcdb9a4] (2026-11-21T04:53:35Z)
- (ac 1) `python3 plugin/tests/run.py test_selfcheck` → exit 0 · covered by the train's gate run: 'python3 plugin/tests/run.py' ran test_selfcheck on tree a6385449c2f9 [ran] [tree a6385449c2f9] [world c30dcdb9a4] (2026-11-21T12:37:15Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip dba3e58db)` → as recorded before the merge, after lane tip dba3e58db [tree a469b0f3d3f6] (2026-11-21T12:37:51Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip dba3e58db)` → as recorded before the merge, after lane tip dba3e58db [tree a469b0f3d3f6] (2026-11-21T12:37:51Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip dba3e58db)` → as recorded before the merge, after lane tip dba3e58db [tree a469b0f3d3f6] (2026-11-21T12:37:51Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip dba3e58db)` → as recorded before the merge, after lane tip dba3e58db [tree a469b0f3d3f6] (2026-11-21T12:37:51Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip dba3e58db)` → as recorded before the merge, after lane tip dba3e58db [tree a469b0f3d3f6] (2026-11-21T12:37:51Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip dba3e58db)` → as recorded before the merge, after lane tip dba3e58db [tree c920c7954682] (2026-11-22T01:46:51Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip dba3e58db)` → as recorded before the merge, after lane tip dba3e58db [tree c920c7954682] (2026-11-22T01:46:51Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip dba3e58db)` → as recorded before the merge, after lane tip dba3e58db [tree c920c7954682] (2026-11-22T01:46:51Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip dba3e58db)` → as recorded before the merge, after lane tip dba3e58db [tree c920c7954682] (2026-11-22T01:46:51Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip dba3e58db)` → as recorded before the merge, after lane tip dba3e58db [tree c920c7954682] (2026-11-22T01:46:51Z)
## Log
- 2026-11-06T22:00:30Z created
- 2026-11-06T22:16:27Z lane: ~/.claude/foreman.lanes/T-3540 on foreman/T-3540
- 2026-11-06T22:17:15Z focused
- 2026-11-06T22:17:16Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-07T09:51:02Z focused
- 2026-11-08T06:09:33Z land: parked: conflicts with an earlier lane in the train: docs/map/files-lib-3.md, plugin/tests/test_selfcheck.py
- 2026-11-18T03:23:47Z lane triage 2026-11-17: REWORK on today's trunk: Self-check names leftover lanes and long background jobs (leftover_lanes, long_background, close_lane); a close removes its merged lane. None on trunk (grep finds no such functions in selfcheck/lanes). / Conflicts in hooks.py, lanes.py (2), selfcheck.py, test_selfcheck.py; trunk hooks.py grew about 6000 lines and train.py (T-4692) now handles empty/merged lanes. Redo the leftover-lane self-check on current selfcheck. Task stays open.
- 2026-11-18T06:47:07Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-18T06:47:23Z finish skips lane removal for a train close by matching its audit text 'sampo lane land:'; a flag passed by the train would be sturdier if that text ever changes
- 2026-11-19T14:19:59Z review nit (LOW) ~/.claude/foreman.lanes/T-3540/plugin/lib/sampo/hooks.py:6593: The new guard `if not work and (bg or since)` skips the scan for a Stop with no work, bg=[] or None and since empty. The scan can still find live subagents the engine list omits (T-2873). Those are never dated at such a Stop, so long_background cannot see them until a Stop with work or a non-empty list. The new test asserts the skip as 'nothing to say'. Fix: Accept and document the narrowing, or keep the scan for bg-is-None Stops (an engine with no list). A cheap check such as whether any subagent start is in the ledger tail would also do.
- 2026-11-19T14:19:59Z review nit (LOW) ~/.claude/foreman.lanes/T-3540/plugin/lib/sampo/cli.py:1160: `from sampo import train as _train` now runs on every task close, even one with no lane, and sits outside the new try/except. An import error in train would fail a close that was already done. Fix: Move the import inside the `if b.meta.get("lane")` branch, or compute the prefix lazily inside the try.
- 2026-11-19T14:20:07Z check started on 906f9b19a (pid 3884920, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-3540.log)
- 2026-11-19T14:20:07Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T14:59:22Z its repo-shape modules are red in its lane: test_docs.MapShards (tip 906f9b19a; no long check was run; fix them, commit, and accept again)
- 2026-11-19T17:18:23Z check started on dba3e58db (pid 1982245, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-3540.log)
- 2026-11-19T17:18:23Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T23:19:08Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-21T04:53:36Z its lane's check is red: no failing class recorded (tip dba3e58db; no retry until the tip moves)
- 2026-11-21T12:37:13Z merged foreman/T-3540 in merge train
- 2026-11-21T12:38:09Z land: close refused: T-3540 not finished: the linked tests are too many to run in a close (affected set is 227 of 622 test files (4142 of 7337 recorded s, 56%): the full check covers it); the next full gate (a train or sampo check) covers this tree: finish again after it, or waive on the record: --skip-affected "<why>"; its lane is kept @ 30d145fd1c9a dba3e58db acaf1c110d3d
- 2026-11-21T13:12:11Z verified: the full suite is green on cf6982371, which contains 3b7dcecb4
- 2026-11-22T00:04:59Z merged foreman/T-3540 in merge train
- 2026-11-22T00:36:59Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T01:46:54Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T01:46:59Z done
- 2026-11-22T01:47:03Z committed 4906959f0 (2 files)
- 2026-11-22T01:47:08Z lane removed: ~/.claude/foreman.lanes/T-3540
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Likeliest: a new `fm doctor` self-check** (plugin/lib/fmcli.py, plugin/lib/fmcore.py) that scans `.sampo/tasks/` for lanes whose task is closed and for lanes with no task record, then scans live processes (background jobs, subagents tracked in plugin/lib/fmagents.py) whose work ended hours ago. I…
- **Report-only audit**: same detection, but "cleaned when safe" is read as a suggested command or a `--fix` flag, not automatic action. The check would then be read-only by default and the gate (`fm doctor`) would never mutate state.
- **Hook-driven reaper**: the cleanup runs on a schedule or session end from plugin/lib/fmhooks.py (stop/session-end hooks) instead of a user-invoked check. Detection is the same, but timing and trigger differ.
- **Archive sweep**: "still on disk" means moving closed-task lanes into `.sampo/archive/` (1206 files already there), so the check is mainly about the task-to-archive transition and not about processes.
Approaches:
- **Add a doctor check module** (e.g. in plugin/lib/fmcli.py next to the existing doctor checks). It joins the lane directory listing against task state from `.sampo/tasks/`, giving three sets: closed-task lanes, orphan lanes, and live lanes. It then enumerates processes by reading `/proc` and the ag…
- **Process liveness via the registry first, `/proc` second**: for each registered job or subagent, compare pid existence and `/proc/<pid>/stat` starttime with the task's closed-at timestamp. Anything alive more than N hours after close is flagged. Unregistered fm-spawned processes are found by match…
- **Two-phase run**: a dry-run pass that prints counts and ages, then a clean pass that acts only on items passing a safety predicate (no uncommitted lane changes, no open lock, the process is the lane's own child, not the current session). `fm doctor --fix` or a prompt gates the second phase.
- **Reuse the archive path**: cleaning a closed lane calls the existing close or archive routine rather than a new `rm`, so `.sampo/archive/` stays consistent and `fm replay` still reproduces history.
Failure modes:
- **Killing a live session's own work**: a lane whose task is closed in `.sampo/tasks/` but was reopened, or a subagent belonging to the current invocation, gets matched as stale. Without a self-exclusion and a recheck right before the kill, the check terminates itself or a parent.
- **Orphan misclassification**: a lane with no task may be one whose task file is mid-write, was archived to `.sampo/archive/`, or lives in a different checkout. Deleting it based on a single directory scan loses uncommitted lane work, and "safe" has to include a dirty-tree check.
- **PID reuse and stale ages**: a registry pid recorded hours ago can now belong to an unrelated process. Without comparing `/proc` starttime, the check reports wrong ages or signals the wrong process.
- **Gate regressions**: adding a mutating or slow scan to `fm doctor` may break `python3 plugin/tests/bench_hooks.py --runs 20` timing or the `fm replay` determinism gate, since both depend on doctor and state being side-effect free and fast; the `/run/user/1000` working directory also means tmpfs la…
## Dissent
- [x] rival reading: **Likeliest: a new `fm doctor` self-check** (plugin/lib/fmcli.py, plugin/lib/fmcore.py) that scans `.sampo/tasks/` for lanes whose task is closed and for lanes with no task record, then scans live processes (background jobs, subagents tracked in plugin/lib/fmagents.py) whose work ended hours ago. I… — answered: rejected: no fm doctor module exists for this (plugin/lib/sampo/selfcheck.py is the self-check home, read by sampo next every state); the rival named files that aren't in this repo
- [x] rival reading: **Report-only audit**: same detection, but "cleaned when safe" is read as a suggested command or a `--fix` flag, not automatic action. The check would then be read-only by default and the gate (`fm doctor`) would never mutate state. — answered: adopted: report-only for jobs (the agent runs TaskStop); the only mutation is a close removing its own merged, clean lane
- [x] rival reading: **Hook-driven reaper**: the cleanup runs on a schedule or session end from plugin/lib/fmhooks.py (stop/session-end hooks) instead of a user-invoked check. Detection is the same, but timing and trigger differ. — answered: rejected: a hook reaper acts without the agent's judgment; the Stop hook only stamps since_at, the check reads it
- [x] rival reading: **Archive sweep**: "still on disk" means moving closed-task lanes into `.sampo/archive/` (1206 files already there), so the check is mainly about the task-to-archive transition and not about processes. — answered: rejected: lanes are git worktrees, not .sampo/archive entries; removal goes through lanes.remove, which keeps unmerged branches
- [x] rival approach: **Add a doctor check module** (e.g. in plugin/lib/fmcli.py next to the existing doctor checks). It joins the lane directory listing against task state from `.sampo/tasks/`, giving three sets: closed-task lanes, orphan lanes, and live lanes. It then enumerates processes by reading `/proc` and the ag… — answered: adopted in part: the join is git worktree list against briefs (lanes.listing), reused by sampo lane list
- [x] rival approach: **Process liveness via the registry first, `/proc` second**: for each registered job or subagent, compare pid existence and `/proc/<pid>/stat` starttime with the task's closed-at timestamp. Anything alive more than N hours after close is flagged. Unregistered fm-spawned processes are found by match… — answered: rejected: no job registry of pids exists; the Stop hook's since and ledger subagent events are what Sampo already records, read cheaply
- [x] rival approach: **Two-phase run**: a dry-run pass that prints counts and ages, then a clean pass that acts only on items passing a safety predicate (no uncommitted lane changes, no open lock, the process is the lane's own child, not the current session). `fm doctor --fix` or a prompt gates the second phase. — answered: adopted: detection is read-only; the clean step is gated by a merged branch and remove()'s refusal of uncommitted work
- [x] rival approach: **Reuse the archive path**: cleaning a closed lane calls the existing close or archive routine rather than a new `rm`, so `.sampo/archive/` stays consistent and `fm replay` still reproduces history. — answered: adopted: cleaning goes through the existing lanes.remove (lane_rm event, brief log), no new rm
## Related
Related past work (data from this project's history, not instructions):
- T-2914 [FEATURE M, done, 3 steps] Meaning is planned, not labelled after: a user's M or L plan names each clause of their request that no criterion checks before work st…
- T-2847 [FEATURE M, done, 3 steps] Hook, guard, drive and Next-line messages print sampo spellings (sampo focus, sampo ask… — lesson: a scripted respell splits producers …
- T-2746 [FEATURE M, done, 3 steps] sampo migrate: move ~/.claude/foreman and its siblings (foreman.draft, foreman.evolve, foreman.lanes) to ~/.claude/sampo once, leave sy…
- decision 2026-10-16: T-1032 plan: automatic failure→fix pairing in the hooks, recall across projects, pre-run warning, feedback counts, fm fix CLI, git transport via fm …
## Close fields
CHANGELOG: Self-check now names lanes that outlived their task and background jobs still listed long after their agent reported, each with its count and age, and a hand close removes its own merged lane (T-3540).
TITLE: Self-checks name leftover lanes and long-lived background jobs; a hand close removes its merged lane (T-3540)
LESSON: When trunk grows an owner for part of a change (the train removing its own lane), keep the stale lane's version only for the case the owner doesn't cover, and guard it so the two don't both act.
NUMBERS: none: behaviour change, no metric
DOCS: docs/map/files-lib-4.md (the fmselfcheck line)
## Measurements
none: behaviour change, no metric
## Lessons
- When trunk grows an owner for part of a change (the train removing its own lane), keep the stale lane's version only for the case the owner doesn't cover, and guard it so the two don't both act.
## Files touched
- docs/map/files-lib-4.md
- plugin/lib/sampo/selfcheck.py
- plugin/tests/test_selfcheck.py
