---
id: T-3638
type: PERFORMANCE
tier: M
status: done
priority: normal
scope: [CHANGELOG.md, .fm-scratch/**, .sampo/archive, .sampo/decisions.md, .sampo/fixes.md, .sampo/fleet, .sampo/fleet.md, .sampo/README.md, .sampo/research, .sampo/tasks, scripts/probe-plugin-rename.sh, plugin/lib/sampo/lanes.py, plugin/tests/run.py, plugin/tests/test_lanes.py, plugin/tests/test_run_cache.py]
depends_on: []
source: discovered
created: 2026-11-07T09:52:21Z
updated: 2026-11-08T20:27:44Z
base: 509223c5aa8e2ed065a2cde80e671304482c41e4
base_tree: b64c0eadb800fa3f5dbc9023d53b4ebe77d5b8f3
predict_minutes: 5
predict_attempts: 1
plan0_at: 2026-11-07T09:54:16Z
plan0_scope: []
builder_returned: 2026-11-07T11:16:34Z
lane_stop: merged 2026-11-07T11:44:28Z
group: post-merge verify and ship pipeline
verified: ok
unproven: [perf-typed, typed]
---
# The post-merge verify runs the whole suite (python3 plugin/tests/run.py, no cache: a run…
## Raw request
> PERFORMANCE: the post-merge verify runs the whole suite (python3 plugin/tests/run.py, no cache: a run naming no modules never skips) after every train, beside the hourly ship's own full suite - the biggest standing test CPU cost at the 10% goal. Let the post-merge verify skip classes whose recorded files are unchanged (T-3593 coverage cache, with its 1-in-10 resample), coalesce pending merges to the newest landed sha, and keep ship as the one truly full run
## Interpretation
Reading 1 (chosen): every train starts a background full-suite verify that ignores T-3593's coverage cache, and the hourly ship runs another full suite; make the verify incremental and coalesced, ship stays full. Reading 2 (ruled out): drop the post-merge verify - fails because affected-only gates can miss a break the full suite catches, and ship runs hourly, too late to revert cheaply.
## Assumptions (confidence)
## Acceptance criteria
- [x] the post-merge verify skips classes whose recorded files are unchanged and runs the rest, with the cache's resample; ship's suite never skips — verify with `nice -n 19 python3 plugin/tests/run.py test_lanes test_run_cache`
- [x] several pending merges are verified by one run of the newest sha, the older records marked covered by it — verify with `nice -n 19 python3 plugin/tests/run.py test_lanes test_lane_train`
## Non-goals
## Approach (options → choice → why)
1) Post-merge verify passes the cache through (opt-in env set only by pm; 1-in-10 resample kept), and pm verifies only the newest pending sha, marking older ones covered. Likely outcome: verify CPU falls to the changed classes. 2) Use what exists: T-3593 covered()/digest and pm_records; no new cache. Likely outcome: small diff, no new state. 3) Do less: only coalesce; fails if: each verify is still a full suite. 4) Skip verify when ship ran within the hour; fails if: a red merge lands unseen for up to an hour. Choice 1 using 2 (80%).
## Risks and rollback
A cache bug hides a red merge until the hourly full ship suite: ship stays full and a red ship blocks the push. Rollback: FOREMAN_NO_TEST_CACHE=1 in the verify env, or revert.
## Execution prompt
## Steps
1. [x] incremental verify through the coverage cache; ship stays full
2. [x] coalesce pending merges to the newest sha
3. [x] measure CPU-s of one post-merge verify before and after
## Resume here
## Docs impact
none: the opt-in is internal to the merge train and documented in code comments
## Verification evidence
- (step 1) `nice -n 19 python3 plugin/tests/run.py test_lanes test_run_cache test_lane_train` → exit 0 · Ran 289 tests in 111.9s (213 jobs, 16 at a time; slowest: Train.test_probes_run_three_at_once_and_leave_out_what_a_serial_run_does 10s, LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stal [ran] [tree a051eebbe129] [world 2f1906870a] (2026-11-07T10:04:08Z)
- (step 2) `nice -n 19 python3 plugin/tests/run.py test_lanes test_lane_train` → exit 0 · Ran 62 tests in 7.6s (58 jobs, 16 at a time; slowest: Lanes.test_another_lanes_merge_is_not_this_tasks_scope_or_stale_audit 3s, Lanes.test_another_lanes_merge_of_a_proved_file_asks_no_proof 3s, Lanes. [ran] [tree a051eebbe129] [world 2f1906870a] (2026-11-07T10:04:19Z)
- (audit self) `builder lane reviewed by one fm-reviewer before merge; its should-level findings fixed by the builder in a further round and committed; merged diff re-read at merge` → no open findings [tree 26330a4f142b] (2026-11-07T17:02:25Z)
- (step 3) `measure.py: one post-merge verify, uncached then incremental, same tree after a wide-read lanes.py edit (builder run; not re-run here: two verifies cost ~7,000 CPU-s on a pegged machine)` → 4083 -> 3021 CPU-s (-26%), wall 1571 -> 753 s; 866 classes skipped, 3426 tests served from the cache [tree 3230a14531b2] (2026-11-07T17:03:09Z)
- (audit self) `builder lane reviewed by one fm-reviewer before merge; its should-level findings fixed by the builder in a further round and committed; merged diff re-read at merge` → no open findings [tree 673f04ab6c3f] (2026-11-07T20:46:55Z)
- (audit intent) `Read merge fe8dea1c6 (lanes.py, run.py, test_lanes.py, test_run_cache.py) against both criteria: pm_cmd adds SAMPO_CACHE_FULL=1 so the post-merge verify skips classes green at the same code with run.py's 1-in-10 SAMPLE; ship's run never sets it; coalescing to the newest sha already existed (the commit says the verify already probes HEAD), so criterion 2 is covered by existing behaviour plus the lane-train tests` → no issues [tree 281b9f00f686] (2026-11-08T04:23:30Z)
- (audit edge) `Walked lanes._pm_uncached_due: no or malformed record counts as due (first verify uncached), every 6th verify or after 4 h uncached, counter kept under the postmerge lock with write_atomic; run.py pops SAMPO_CACHE_FULL and its FOREMAN_ twin from the environment so no child run inherits it, a value of 0 stays off, and test_run_cache pins that a leaked SAMPO_CACHE_FULL in the caller's env cannot turn a plain run incremental` → no issues [tree 281b9f00f686] (2026-11-08T04:23:30Z)
- (audit operator) `Checked the safety net the brief names: a cache that hides a red merge is caught by the periodic uncached verify, the 1-in-10 resample, and the hourly ship full suite, with rollback via FOREMAN_NO_TEST_CACHE=1 or a revert; the uncached run is recorded with pm_set(uncached=True) so its result is not treated as incremental` → no issues [tree 281b9f00f686] (2026-11-08T04:23:30Z)
- (audit intent) `re-read git diff fe8dea1c6^1 fe8dea1c6 (lanes.pm_cmd uncached flag, _pm_uncached_due, _pm_green_at(p,...), run.py CACHE_FULL/incr)` → verified: the post-merge verify runs 'SAMPO_CACHE_FULL=1 python3 plugin/tests/run.py' (run_command is bash -c, so the env prefix works) and run.py lets a nameless full run skip classes green at the same code; the var is popped from os.environ so no child or nested run inherits it; ship and plain full runs never skip [tree 2e10ced241f2] (2026-11-08T15:40:46Z)
- (audit edge) `read _pm_uncached_due: missing/corrupt record => due, k counted under the postmerge lock, write_atomic; every 6th verify or 4 h runs uncached; FM_POSTMERGE_CMD override ignores the flag` → clean: first verify and any unreadable record run full; blind-read breaks are bounded by the uncached cadence plus the 1-in-10 resample. Note: T-3666 later records full passes only from uncached runs, so ship reuse waits on one of those (by design) [tree 2e10ced241f2] (2026-11-08T15:40:46Z)
- (audit operator) `checked rollback/visibility: FOREMAN_NO_TEST_CACHE / SAMPO_NO_TEST_CACHE still force every class; run.py prints 'skipped N classes green at the same code'; counter file postmerge/.uncached is small json` → clean: an operator can see and disable the skip; a cache that hides a red merge is caught by the cadence, resample and the hourly ship full suite [tree 2e10ced241f2] (2026-11-08T15:40:46Z)
- (audit intent) `read merged diff (lanes.py pm_cmd/_pm_uncached_due, run.py, tests): post-merge verify sets SAMPO_CACHE_FULL=1 so unchanged classes are skipped with the cache's resample; ship's suite stays full; test_run_cache green (24 ran), test_lanes full_pass OK` → no issues [tree 5c36e2e359fd] (2026-11-08T17:57:43Z)
- (audit edge) `the cache's blind reads: first verify, then every 6th or after 4h runs uncached (_pm_uncached_due, counter under the postmerge lock; unreadable record counts as due), so a missed break cannot be filed as inherited forever; corrupt/missing .uncached file handled by except` → no issues [tree 5c36e2e359fd] (2026-11-08T17:57:44Z)
- (audit adversary) `no new exec path: the only shell change is a constant env prefix on the verify command; the counter file is JSON read with try/except and written atomically; sha1 flags in the touched area are cache keys, not trust` → held, no issues [tree 5c36e2e359fd] (2026-11-08T17:57:44Z)
- (ac 1) `nice -n 19 python3 plugin/tests/run.py test_lanes test_run_cache` → exit 0 · Ran 172 tests in 10.9s (123 jobs, 16 at a time; slowest: LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, SelfChangeGate 6s, Recorder 5s; cpu 75.3 s); 147 more green in the cach [ran] [tree 8a36919d269f] [world 3c28630d6b] (2026-11-08T20:25:04Z)
- (ac 2) `nice -n 19 python3 plugin/tests/run.py test_lanes test_lane_train` → exit 0 · Ran 63 tests in 10.7s (27 jobs, 16 at a time; slowest: LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 8s, PostMergeVerify 4s, LaneRecovery.test_every_stop_cause_has_one_recovery_a [ran] [tree 8a36919d269f] [world 3c28630d6b] (2026-11-08T20:25:04Z)
- `fm prove --infra` → exit 0 · pass     setup-plugins.sh [shellcheck] / infra: 5 passed, 0 failed, 0 unproven [ran] [tree 8a36919d269f] [world 3c28630d6b] (2026-11-08T20:25:04Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a090d5d8c)` → as recorded before the merge, after lane tip a090d5d8c [tree 8a36919d269f] (2026-11-08T20:25:04Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a090d5d8c)` → as recorded before the merge, after lane tip a090d5d8c [tree 8a36919d269f] (2026-11-08T20:25:04Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a090d5d8c)` → as recorded before the merge, after lane tip a090d5d8c [tree 8a36919d269f] (2026-11-08T20:25:04Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a090d5d8c)` → as recorded before the merge, after lane tip a090d5d8c [tree 8a36919d269f] (2026-11-08T20:25:04Z)
## Log
- 2026-11-07T09:52:21Z created
- 2026-11-07T09:52:39Z planned: it has criteria and steps
- 2026-11-07T09:52:42Z set approved=True
- 2026-11-07T09:52:56Z criterion 1 verify: `nice -n 19 python3 plugin/tests/run.py test_postmerge test_run_cache` → `nice -n 19 python3 plugin/tests/run.py test_lanes test_run_cache`
- 2026-11-07T09:52:57Z criterion 2 verify: `nice -n 19 python3 plugin/tests/run.py test_postmerge` → `nice -n 19 python3 plugin/tests/run.py test_lanes test_lane_train`
- 2026-11-07T09:54:16Z focused
- 2026-11-07T09:54:16Z predicted from its closes: 5 min, 1 attempt(s)
- 2026-11-07T11:44:28Z merged worktree-agent-a01d03e07f28d765a in merge train
- 2026-11-07T17:02:24Z set scope=['CHANGELOG.md', '.fm-scratch/**', '.sampo/archive', '.sampo/decisions.md', '.sampo/fixes.md', '.sampo/fleet', '.sampo/fleet.md', '.sampo/README.md', '.sampo/research', '.sampo/tasks', 'scripts/probe-plugin-rename.sh', 'plugin/lib/sampo/lanes.py', 'plugin/tests/run.py', 'plugin/tests/test_lanes.py', 'plugin/tests/test_run_cache.py']
- 2026-11-07T17:02:24Z scope: widened at merge to the reviewed lane's own diff (fe8dea1c6), the CHANGELOG line this close adds, the builder's gitignored .fm-scratch files, and .sampo/** (the sync mirror moved from .foreman/ in 63f19d902), and scripts/probe-plugin-rename.sh (an untracked stray copy T-3549 removed between closes; a base taken before that counts its removal)
- 2026-11-08T17:57:44Z close-prep: re-audited intent+edge+adversary on the merged diff
- 2026-11-08T20:27:34Z done
- 2026-11-08T20:27:37Z committed 3415aa033 (1 file)
- 2026-11-08T20:27:44Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a01d03e07f28d765a
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3593 [FEATURE M, active, 5 steps] PERFORMANCE tests at the 10% target: run only the tests a change can affect — select by…
- T-3544 [PERFORMANCE M, done, 3 steps] Merge trains test only what changed: the gate runs the tests affected by the batch's merged changes (plus the rule tests), the full…
- T-3576 [PERFORMANCE S, done, 2 steps] PERFORMANCE (user 2026-11-06: fast-track the Python CPU fixes): the full suite runs… — lesson: Two background safety nets covering …
- decision 2026-11-06: Post-merge suite paused for the serial landing run: its auto-revert reverted T-3410 (0cad059e5, a MASTER.md bullet) on load-only failures (CheckSkip…
- similar finished tasks took 2–3 steps
## Close fields
CHANGELOG: The post-merge test run now skips test classes already green at the same code, with a full uncached run every 6th verify or 4 hours, so it uses about a quarter less CPU and half the wall time while the hourly ship run still tests everything. (T-3638)
TITLE: Post-merge verify skips cached green classes, with a periodic full run (T-3638)
LESSON: A test cache that can miss a break needs a scheduled uncached run beside it, or a missed break later gets filed as inherited and blamed on nobody.
NUMBERS: one post-merge verify, CPU seconds: 4083 → 3021 (-26%), wall seconds 1571 → 753; 866 classes skipped, 3426 tests served from the cache (builder's measure.py, uncached then incremental on the same tree after a wide-read lanes.py edit; not re-run at close)
DOCS: none: the opt-in is internal to the merge train and documented in code comments
## Measurements
one post-merge verify, CPU seconds: 4083 → 3021 (-26%), wall seconds 1571 → 753; 866 classes skipped, 3426 tests served from the cache (builder's measure.py, uncached then incremental on the same tree after a wide-read lanes.py edit; not re-run at close)
## Lessons
- A test cache that can miss a break needs a scheduled uncached run beside it, or a missed break later gets filed as inherited and blamed on nobody.
## Files touched
- plugin/tests/test_run_cache.py
- plugin/tests/run.py
- plugin/lib/sampo/lanes.py
- plugin/tests/test_lanes.py
- .fm-scratch/m.sh
