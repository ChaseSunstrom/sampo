---
id: T-7793
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-29T00:30:32Z
updated: 2026-11-29T16:26:01Z
asked: derived
base: a14ffe48a58d591ec451bda5fe88f47c78b49fd6
base_tree: 8ff492c6ca8dada59e765425d33fba12141cf67c
predict_minutes: 17
predict_attempts: 1
plan0_at: 2026-11-29T00:30:33Z
plan0_scope: []
ptier: small
ptier_why: claimed S
verified: strong
pilot_for: 2026-11-29T10:32:23Z
review_tree: 773a88f8c43f
reviewed_tip: 63bf998c617acf0f58c14d696e05616fc346a69e
accepted_tip: 63bf998c617acf0f58c14d696e05616fc346a69e
accepted_at: 1795963804.6
pilot_reason: 
pilot_done_at: 2026-11-29T13:40:52Z
lane_stop_tip: a053bd56981a1726568b48ba1c85a73953de9aef
resume_why: the lane pilot gave up resolving its park; open findings: (intent): HIGH plugin/lib/sampo/recover.py:278 The fix keys every LOCK_GROUP kind to the single value ("lock",), so a project's leaked run, train, land and ship collapse / (adversary): LOW plugin/lib/sampo/recover.py:199 _alive only catches ProcessLookupError, OSError, TypeError and ValueError, so a record in running/ of this boot whose pid is / +4 more findings (sampo task show T-7793)
builder_model: sonnet
builder_returned: 2026-11-29T10:32:23Z
returned_tip: bfb85cea41c9d43d4dd041816e338d33e908e36b
pilot_tip: 2a66da78d24045430d867f8729d1af2f2c909f6d
pilot_inputs: 5f569971bdc52dda7e590a6b5c8c37b1881103334f93355b75e8e78af4163590
pilot_code: 0afbd83ae7fc
pilot_ok: [adversary:2a66da78d24045430d867f8729d1af2f2c909f6d]
changes_asked: lane-pilot
changes_asked_at: 2026-11-29T10:32:40Z
changes_asked_tree: 07b65a9d0f67
pilot_exc_tip: 2a66da78d24045430d867f8729d1af2f2c909f6d
pilot_exc_tries: 1
pilot_exc_code: 43e31465027e
pilot_exc_at: 2026-11-29T13:40:52Z
pilot_started: 1795949637
resolves: [changes_asked@2026-11-29T10:53:58Z, changes_asked@2026-11-29T10:55:33Z]
resolve_causes: [no-commit, no-commit]
resolve_reported: cap
pilot_done_for: 2026-11-29T10:32:23Z
pilot_done_tip: 2a66da78d24045430d867f8729d1af2f2c909f6d
pilot_outcome: accepted
run_kept: ~/.claude/foreman.lanes/T-7793
deferred_to: T-8046
deferred_tree: 773a88f8c43f
lane_stop: refused 2026-11-29T15:16:24Z
---
# recover relaunches every leaked run record at once; a --max 1 one took the run lock, so the runner stops after one task
## Raw request
> recover relaunches every leaked run record at once; a --max 1 one took the run lock, so the runner stops after one task
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a run's pre-execv journal record is gone once it re-execs under systemd-inhibit, and recover restarts one run per project (the newest), dropping the rest — verify with `python3 plugin/tests/run.py test_recover`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test first: journal under an exec leaves no record; recover with N run records restarts only the newest
2. [x] fix: recover.forget() called by serve._inhibit before execvpe; interrupted() keeps one entry per lock-sharing kind (run, land/train, ship), the newest
## Resume here
## Docs impact
none: recover's restart rule and the run journal are internal; no doc names them
## Verification evidence
- `python3 plugin/tests/run.py test_recover -k one_run_per_project -k leaves_no_record -k pruned_when` → ✗ exit 1 · run.py: no test matches test_recover with -k one_run_per_project -k leaves_no_record -k pruned_when (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 1736f40c93cd] [world c30dcdb9a4] (2026-11-29T00:32:04Z)
- `python3 plugin/tests/run.py test_recover -k one_run_per_project -k leaves_no_record -k pruned_when` → ✗ exit 1 · Ran 3 tests in 4.6s (1 jobs, 16 at a time; slowest: Recover 0s; cpu 4.4 s) / FAILED (1 classes: test_recover.Recover) [ran] [tree 1736f40c93cd] [world c30dcdb9a4] (2026-11-29T00:32:04Z)
- `python3 plugin/tests/run.py test_recover` → exit 0 · Ran 111 tests in 57.9s (18 jobs, 16 at a time; slowest: RemoveTakesTheLockFirst 6s, ParkedReturned 4s, Cause 4s; cpu 46.0 s) / OK (start tree: baseline, a test-only repair of a trunk red) [ran] [tree 1736f40c93cd] [world c30dcdb9a4] (2026-11-29T00:33:43Z)
- `python3 plugin/tests/run.py test_recover` → ✗ exit 1 · Ran 68 tests in 30.9s (16 jobs, 16 at a time; slowest: RemoveTakesTheLockFirst 5s, ParkedReturned 3s, Recover 2s; cpu 36.1 s); 46 more green in the cache / FAILED (1 classes: test_recover.Recover) [ran] [tree 1736f40c93cd] [world c30dcdb9a4] (2026-11-29T00:33:43Z)
- `python3 plugin/tests/run.py test_recover` → ✗ exit 1 · Ran 48 tests in 40.0s (10 jobs, 16 at a time; slowest: ParkedReturned 5s, Recover 2s, LaneRecovery 2s; cpu 42.8 s); 66 more green in the cache / FAILED (1 classes: test_recover.Recover) (start tree + this task's tests) [ran] [tree a41adf472324] [world c30dcdb9a4] (2026-11-29T00:36:18Z)
- `python3 plugin/tests/run.py test_recover` → exit 0 · Ran 114 tests in 35.5s (15 jobs, 16 at a time; slowest: RemoveTakesTheLockFirst 5s, Cause 4s, ParkedReturned 4s; cpu 42.2 s) / OK [ran] [tree a41adf472324] [world c30dcdb9a4] (2026-11-29T00:36:18Z)
- (step 1) `python3 plugin/tests/run.py test_recover` → exit 0 · Ran 12 tests in 30.6s (6 jobs, 16 at a time; slowest: LaneRecovery 2s, ChangesAskedStop 1s, RecoverPastBacklog 1s; cpu 28.7 s); 102 more green in the cache / OK [ran] [tree a41adf472324] [world c30dcdb9a4] (2026-11-29T00:36:56Z)
- (step 2) `python3 plugin/tests/run.py test_recover test_recover_cause` → exit 0 · Ran 12 tests in 29.9s (6 jobs, 16 at a time; slowest: LaneRecovery 1s, ChangesAskedStop 1s, RecoverPastBacklog 1s; cpu 28.7 s); 102 more green in the cache / OK [ran] [tree a41adf472324] [world c30dcdb9a4] (2026-11-29T00:37:27Z)
- (ac 1) `python3 plugin/tests/run.py test_recover` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T00:36:56Z [ran] [tree a41adf472324] [world c30dcdb9a4] (2026-11-29T00:37:52Z)
- (audit edge) `self: read every exec site in plugin/lib/sampo (only serve._inhibit changes pid; the others keep it and rewrite the same record); traced the 26 stale records on the machine to the pre-exec record plus one restart per distinct argv` → an exec that fails after forget() raises as before; a tie on start in a lock group keeps the later file, deterministic; a reused pid keeps its record (as before) [tree a41adf472324] (2026-11-29T00:37:52Z)
- (audit adversary) `self: read every exec site in plugin/lib/sampo (only serve._inhibit changes pid; the others keep it and rewrite the same record); traced the 26 stale records on the machine to the pre-exec record plus one restart per distinct argv` → _prune sends signal 0 only and removes files, a non-integer pid counts as alive and is kept; spawn and its argv are unchanged [tree a41adf472324] (2026-11-29T00:37:52Z)
- (audit operator) `self: read every exec site in plugin/lib/sampo (only serve._inhibit changes pid; the others keep it and rewrite the same record); traced the 26 stale records on the machine to the pre-exec record plus one restart per distinct argv` → dropped lock-group records go with the old-boot cleanup; restarted list shows the one run that came back [tree a41adf472324] (2026-11-29T00:37:52Z)
- (audit self) `self: read every exec site in plugin/lib/sampo (only serve._inhibit changes pid; the others keep it and rewrite the same record); traced the 26 stale records on the machine to the pre-exec record plus one restart per distinct argv` → no findings [tree a41adf472324] (2026-11-29T00:37:52Z)
- `python3 plugin/tests/run.py test_recover test_recover_cause` → exit 0 · reused: the same command passed on this tree and world at 2026-11-29T00:37:27Z [ran] [tree a41adf472324] [world c30dcdb9a4] (2026-11-29T00:38:57Z)
- (audit edge) `self: read every exec site in plugin/lib/sampo (only serve._inhibit changes pid; the others keep it and rewrite the same record); traced the 26 stale records on the machine to the pre-exec record plus one restart per distinct argv` → an exec that fails after forget() raises as before; a tie on start in a lock group keeps the later file, deterministic; a reused pid keeps its record (as before) [tree a41adf472324] (2026-11-29T00:38:57Z)
- (audit adversary) `self: read every exec site in plugin/lib/sampo (only serve._inhibit changes pid; the others keep it and rewrite the same record); traced the 26 stale records on the machine to the pre-exec record plus one restart per distinct argv` → _prune sends signal 0 only and removes files, a non-integer pid counts as alive and is kept; spawn and its argv are unchanged [tree a41adf472324] (2026-11-29T00:38:57Z)
- (audit operator) `self: read every exec site in plugin/lib/sampo (only serve._inhibit changes pid; the others keep it and rewrite the same record); traced the 26 stale records on the machine to the pre-exec record plus one restart per distinct argv` → dropped lock-group records go with the old-boot cleanup; restarted list shows the one run that came back [tree a41adf472324] (2026-11-29T00:38:57Z)
- (audit self) `self: read every exec site in plugin/lib/sampo (only serve._inhibit changes pid; the others keep it and rewrite the same record); traced the 26 stale records on the machine to the pre-exec record plus one restart per distinct argv` → no findings [tree a41adf472324] (2026-11-29T00:38:57Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree aa3fa424fc3c] (2026-11-29T02:00:13Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree aa3fa424fc3c] (2026-11-29T02:00:13Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree aa3fa424fc3c] (2026-11-29T02:00:14Z)
- `python3 plugin/tests/run.py test_recover` → ✗ exit 1 · Ran 112 tests in 41.1s (38 jobs, 16 at a time; slowest: RemoveTakesTheLockFirst 5s, ParkedReturned 4s, Recover 2s; cpu 52.2 s); 18 more green in the cache / FAILED (1 classes: test_recover.Recover) (start tree + this task's tests) [ran] [tree aa3fa424fc3c] [world c30dcdb9a4] (2026-11-29T04:42:44Z)
- `python3 plugin/tests/run.py test_recover` → exit 0 · Ran 114 tests in 26.4s (15 jobs, 16 at a time; slowest: RemoveTakesTheLockFirst 5s, ParkedReturned 3s, Cause 3s; cpu 34.6 s) / OK [ran] [tree aa3fa424fc3c] [world c30dcdb9a4] (2026-11-29T04:42:44Z)
- (audit self) `read the full fix diff (recover.py, serve.py) and test_recover; checked the lock-group key per project via entries(p), the exec in serve._inhibit after forget(), and _prune's dead-pid rule; the pilot's five LOW findings were read against it` → no defect beyond the pilot's LOW notes: exec failure after forget() raises as before; _prune only removes this boot's dead-pid records; the test covers one-per-lock-group and newest-kept; 114 tests green [tree aa3fa424fc3c] (2026-11-29T04:42:50Z)
- (audit adversary) `the pilot's adversary lens at this tip (211d529d7c) plus a read of the exec path: serve._inhibit calls recover.forget() then os.execvpe; forget() only removes this process's own journal records; no new input is parsed` → the pilot's LOW notes stand: the exec-failure case drops the record and raises as before; no exploitable path found; LOCK_GROUP cannot be steered by a caller [tree aa3fa424fc3c] (2026-11-29T04:42:54Z)
- (ac 1) `python3 plugin/tests/run.py test_recover` → exit 0 · Ran 12 tests in 26.4s (6 jobs, 16 at a time; slowest: ChangesAskedStop 1s, LaneRecovery 1s, RecoverPastBacklog 1s; cpu 27.0 s); 102 more green in the cache / OK [ran] [tree aa3fa424fc3c5e0aa0d4b382a785de8b356803c5] [world c30dcdb9a4] (2026-11-29T04:44:18Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_recover test_guard_pipes test_guard_sampo test_guard_try 2>&1 | tail -4` → exit 0 · Ran 137 tests in 154.3s (62 jobs, 16 at a time; slowest: RemoveTakesTheLockFirst 5s, ScriptPipeShell 5s, Recover 2s; cpu 67.5 s; waited 114 s of 154 s wall for a slot (74%), 1542 s summed over jobs; left free slots to others: a priority run 28 s of 154 s wall); 73 more green in the cache / OK [ran] [tree aa3fa424fc3c] [world c30dcdb9a4] (2026-11-29T07:51:49Z)
- (step 2) `python3 plugin/tests/run.py test_recover` → exit 0 · Ran 12 tests in 31.1s (9 jobs, 16 at a time; slowest: RecoverPastBacklog 1s, ChangesAskedStop.test_recover_runs_without_force_when_the_review_asked_a_minute_ago 1s, LaneRecovery.test_recover_frees_the_lane_keeps_the_work_logs_the_attempt_and_prints_the_agent_line 1s; cpu 29.8 s; left free slots to others: a priority run 2 s of 31 s wall); 102 more green in the cache / OK [ran] [tree aa3fa424fc3c] [world c30dcdb9a4] (2026-11-29T07:52:22Z)
- (ac 1) `timeout 900 nice python3 plugin/tests/run.py test_guard_sampo test_guard_try test_recover 2>&1 | tail -15` → exit 0 · Ran 230 tests in 73.4s (133 jobs, 16 at a time; slowest: SameAsFm 27s, StateEnvAsk.test_round9_each_process_substitution_slice_is_length_bounded 15s, StateEnvAsk.test_a_huge_word_is_searched_for_the_program_not_returned_whole 15s; cpu 130.1 s; waited 22 s of 73 s wall for a slot (29%), 175 s summed over jobs; left free slots to others: a priority run 2 s of 73 s wall) / OK [ran] [tree 75157458e480] [world c30dcdb9a4] (2026-11-29T10:29:45Z)
- `python3 plugin/tests/run.py test_recover test_guard_sampo test_guard_try` → exit 0 · Ran 14 tests in 36.7s (8 jobs, 16 at a time; slowest: LaneRecovery 2s, ChangesAskedStop 1s, RecoverPastBacklog 1s; cpu 31.9 s; waited 6 s of 37 s wall for a slot (17%), 25 s summed over jobs); 216 more green in the cache / OK [ran] [tree 75157458e480] [world c30dcdb9a4] (2026-11-29T10:31:38Z)
- (audit edge) `re-read the lane diff against trunk 5512f1aacd after the merge: still only recover.py, serve.py's forget() before execvpe, test_recover and the CHANGELOG line; the merge brought no conflict and touches none of them; the parked classes and test_recover pass on the merged tree` → the merge changes nothing in the lane's own diff; parked classes green on the merged tree [tree 75157458e480] (2026-11-29T10:31:38Z)
- (audit self) `re-read the lane diff against trunk 5512f1aacd after the merge: still only recover.py, serve.py's forget() before execvpe, test_recover and the CHANGELOG line; the merge brought no conflict and touches none of them; the parked classes and test_recover pass on the merged tree` → no findings [tree 75157458e480] (2026-11-29T10:31:38Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 75157458e480] (2026-11-29T10:32:05Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 07b65a9d0f67] (2026-11-29T10:33:25Z)
- (audit intent) `read the round-2 diff (a65da5dd9b) against the two open findings: LOCK_GROUP keys and _alive's OverflowError` → fixed: interrupted keys lock kinds by their lock (run, train, ship each once, land shares train), _alive returns False on OverflowError; new tests test_each_project_lock_restarts_its_own_newest_job and test_an_out_of_range_pid_is_not_alive; 117+ recover tests green after merging trunk [tree 062492699b74] (2026-11-29T14:05:01Z)
- (audit adversary) `tried pids 2**70 and negative-overflow through _alive, and five kinds across three locks through interrupted` → no raise; a corrupt record is pruned, not restarted; one job per lock, the newest [tree 062492699b74] (2026-11-29T14:05:01Z)
- (audit intent) `re-read the round-2 diff at the merged tip` → both findings fixed: per-lock restart keys and _alive OverflowError; test_recover green [tree 062492699b74] (2026-11-29T14:05:46Z)
- (ac 1) `python3 plugin/tests/run.py test_recover` → exit 0 · Ran 74 tests in 111.7s (64 jobs, 16 at a time; slowest: LaneRecovery 2s, RecoverApplySpeed 1s, ChangesAskedStop.test_recover_runs_without_force_when_the_review_asked_a_minute_ago 1s; cpu 64.1 s; waited 72 s of 112 s wall for a slot (64%), 888 s summed over jobs; left free slots to others: a priority run 6 s of 112 s wall); 66 more green in the cache / OK [ran] [tree 773a88f8c43f8efbf2b14d147555118339364e54] [world c30dcdb9a4] (2026-11-29T14:47:44Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 773a88f8c43f] (2026-11-29T14:49:59Z)
- (audit intent) `fm audit run (findings deferred to T-8046)` → ok [tree 773a88f8c43f] (2026-11-29T14:50:00Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 63bf998c61)` → as recorded before the merge, after lane tip 63bf998c61 [tree 582e91f6e7ee] (2026-11-29T16:10:47Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 63bf998c61)` → as recorded before the merge, after lane tip 63bf998c61 [tree 582e91f6e7ee] (2026-11-29T16:10:47Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 63bf998c61)` → as recorded before the merge, after lane tip 63bf998c61 [tree 582e91f6e7ee] (2026-11-29T16:10:47Z)
## Log
- 2026-11-29T00:30:32Z created
- 2026-11-29T00:30:33Z focused
- 2026-11-29T00:30:33Z predicted from its closes: 17 min, 1 attempt(s)
- 2026-11-29T00:30:48Z set status=planned
- 2026-11-29T00:30:49Z lane: ~/.claude/foreman.lanes/T-7793 on foreman/T-7793
- 2026-11-29T00:37:42Z scope: plugin/lib/sampo/recover.py (journal, forget, _prune, interrupted), plugin/lib/sampo/serve.py (_inhibit calls recover.forget before its exec), plugin/tests/test_recover.py
- 2026-11-29T00:39:02Z affected tests waived: the change is recover.py's journal/interrupted and one call in serve._inhibit; test_recover and test_recover_cause cover both and ran green here; the train's full gate runs the 203 linked files
- 2026-11-29T00:39:05Z done
- 2026-11-29T00:39:11Z committed 211d529d7c (4 files)
- 2026-11-29T00:40:27Z set priority=urgent
- 2026-11-29T00:40:27Z urgent: the runner restarted after the power cut runs one task and stops; this lane fixes why
- 2026-11-29T03:58:05Z left out of a merge train: its merge turns the repo-shape classes red (test_guard_sampo.SameAsFm, test_guard_try.GuardTry)
- 2026-11-29T03:58:06Z land: parked: its merge turns the repo-shape classes red (test_guard_sampo.SameAsFm, test_guard_try.GuardTry)
- 2026-11-29T04:37:27Z focused
- 2026-11-29T04:42:59Z done
- 2026-11-29T04:43:51Z fm run: its session returned; the lane pilot reviews it
- 2026-11-29T07:52:31Z done
- 2026-11-29T08:08:36Z fm run: its session returned; the lane pilot reviews it
- 2026-11-29T10:30:34Z steer: merged foreman/build (5512f1aacd) after the red_after_merge park; test_guard_sampo + test_guard_try + test_recover green on the merged tree (230 tests); Close fields set so the land stops refusing its close
- 2026-11-29T10:31:53Z done
- 2026-11-29T10:32:23Z fm run: its session returned; the lane pilot reviews it
- 2026-11-29T10:33:27Z lane pilot: changes needed: intent after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-29T10:57:02Z lane pilot: lane pilot resolve gave up on the changes the review asked for after 2 tries (causes: no-commit, no-commit): the lane waits for a person
- 2026-11-29T11:24:35Z lane pilot: reviewed at 2a66da78d240, changes needed: waiting for the builder's next commit
- 2026-11-29T11:43:00Z blocked: the lane pilot left it at 'changes needed: waiting for the builder's next commit'; open findings: (intent): HIGH plugin/lib/sampo/recover.py:278 The fix keys every LOCK_GROUP kind to the single value ("lock",), so a project's leaked run, train, land and ship collapse / (adversary): LOW plugin/lib/sampo/recover.py:199 _alive only catches ProcessLookupError, OSError, TypeError and ValueError, so a r (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-11-29T12:16:47Z lane pilot: reviewed at 2a66da78d240, changes needed: waiting for the builder's next commit
- 2026-11-29T13:40:52Z lane pilot: reviewed at 2a66da78d240, changes needed: waiting for the builder's next commit
- 2026-11-29T14:05:45Z unblocked
- 2026-11-29T15:13:42Z left out of a merge train: its merge turns the repo-shape classes red (test_suite_hygiene.SuiteHygiene)
- 2026-11-29T15:16:24Z land: parked: its merge turns the repo-shape classes red (test_suite_hygiene.SuiteHygiene)
- 2026-11-29T16:10:50Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-29T16:11:00Z done
- 2026-11-29T16:11:00Z land: close commit pending
- 2026-11-29T16:26:00Z land: close committed
- 2026-11-29T16:26:01Z lane removed: ~/.claude/foreman.lanes/T-7793
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6387 [FEATURE M, blocked, 3 steps] Reboot recovery needs no lead: sampo recover finishes every lane itself
- T-5903 [FIX M, done, 7 steps] After an unexplained session loss, sampo recover names the likely cause before anything is relaunched: the kill in the user journal and the…
- T-6620 [FIX M, blocked, 8 steps] Batch: A builder edited a file whose lease ano…; A lane's edits are credited to the sess…; A whole-file lease on cli.py…
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
- similar past tasks were M: consider --tier M
- the similar finished task took 7 steps
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Files touched
- plugin/tests/test_recover.py
## Close fields
CHANGELOG: sampo recover restarts one fm run per project, the newest, instead of every leaked run record (a --max 1 one won the run lock after the power cut); fm run no longer leaks its journal record when it re-execs under systemd-inhibit, and a dead job's record is pruned when the next long job starts (T-7793).
DOCS: none: recover's restart rule and the run journal are internal; no doc names them
LESSON: a process that execs under a wrapper with a new pid must drop the journal record it wrote first, or every recover sees a leaked run
WHY-NOT-CAUGHT: test_recover had no case for a record written before an execv nor for several run records in one project; both are added here
## Why not caught
test_recover had no case for a record written before an execv nor for several run records in one project; both are added here
## Lessons
- a process that execs under a wrapper with a new pid must drop the journal record it wrote first, or every recover sees a leaked run
- a process that execs under a wrapper with a new pid must drop the journal record it wrote first, or every recover sees a leaked run
