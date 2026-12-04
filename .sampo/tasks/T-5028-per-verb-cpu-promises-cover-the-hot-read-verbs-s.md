---
id: T-5028
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-18T21:00:02Z
updated: 2026-11-19T17:18:46Z
inferred_deps: [T-4312]
inferred_why: T-4312: named in its request
group: CPU promises and Rust decisions
builder_model: haiku
base: fdf50b3b0d21fdb1db6d19c8e42cf4a5f22654ba
base_tree: 5594a56bf9146ca87688e933fa36dfbf583832d4
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-19T04:58:06Z
plan0_scope: []
builder_returned: 2026-11-19T05:20:25Z
accepted_at: 1795067822.8
lane_stop: merged 2026-11-19T12:23:29Z
lane_verified: fcef58dcd4a09d6bd6de7b8df0fc0de0cf58422a
verified: strong
---
# Per-verb CPU promises cover the hot read verbs (slice of T-4312)
## Raw request
> Per-verb CPU promises cover the hot read verbs (slice of T-4312)
## Interpretation
Reading 1 (chosen): per-verb CPU budgets gated at merge = more rows in speed_promises.PROMISES (the Live test already runs in the suite the merge gate runs). Reading 2 (ruled out): a new gate runner, because test_speed_promises.Live already enforces rows in sampo check.
## Assumptions (confidence)
## Acceptance criteria
- [x] speed_promises PROMISES holds rows for sampo status, task list and queue, each measured and gated by the Live speed test — verify with `python3 plugin/tests/run.py test_speed_promises`
## Non-goals
## Approach (options → choice → why)
1) use what exists: add status, task list, queue rows to PROMISES at speed_promises.py:34 with ratios measured plus ~25% headroom; likely outcome: gated at merge with no new code. 2) do less: leave 4 rows; fails if: hot read verbs regress unseen. 3) new per-verb budget file read by the train; fails if: duplicates the Live test and costs CPU. Choice 1 (90%): smallest change, reuses the second-window logic.
## Risks and rollback
## Execution prompt
## Steps
1. [x] measure child CPU ratio vs bare python for status, task list, queue in speed_promises; add rows with headroom; test the table rows
## Resume here
## Docs impact
none: the table's header comment documents it
## Verification evidence
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_speed_promises` → exit 0 · Ran 21 tests in 27.3s (6 jobs, 8 at a time; slowest: Live 16s, Cpu 1s, Table 0s; cpu 19.1 s; waited 18 s of 27 s wall for a slot (65%), 41 s summed over jobs; left free slots to others: a priority run 2 s of 27 s wall) / OK [ran] [tree 09a7f1fd8071] [world c30dcdb9a4] (2026-11-19T04:59:27Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_speed_promises` → exit 0 · Ran 21 tests in 27.3s (6 jobs, 8 at a time; slowest: Live 16s, Cpu 1s, Table 0s; cpu 19.1 s; waited 18 s of 27 s wall for a slot (65%), 41 s summed over jobs; left free slots to others: a priority run 2 s of 27 s wall) / OK [ran] [tree 09a7f1fd8071] [world c30dcdb9a4] (2026-11-19T04:59:27Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_speed_promises` → exit 0 · Ran 0 tests in 2.1s (0 jobs, 8 at a time; slowest: ; cpu 1.5 s); 21 more green in the cache / OK [ran] [tree 09a7f1fd8071] [world c30dcdb9a4] (2026-11-19T04:59:31Z)
- (audit intent) `main thread read the diff against the criterion` → met: three rows with measured ratios, gated by the existing Live loop [tree c249150a230d] (2026-11-19T05:22:41Z)
- (audit adversary) `a verb that errors` → raises through live_timer, so a broken verb fails, never passes fast [tree c249150a230d] (2026-11-19T05:22:41Z)
- (audit edge) `headroom on a different box` → ~2x the worst of three measured runs, the table's own convention; CI may sit closer, still covered [tree c249150a230d] (2026-11-19T05:22:41Z)
- (audit operator) `test-only diff` → no install, hook or setting change [tree c249150a230d] (2026-11-19T05:22:42Z)
- (audit maintainer) `main thread` → fixed: the comment wrapped to the line limit (6e005fd1d) [tree c249150a230d] (2026-11-19T05:22:42Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_speed_promises && python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → exit 0 · Ran 21 tests in 25.0s (12 jobs, 8 at a time; slowest: RenameAliases.test_nothing_but_the_shims_names_an_old_module 8s, RenameAliases.test_completion_and_help_teach_the_sampo_names 1s, EnvClassified 1s; cpu 18.1 s; waited 9 s of 25 s wall for a slot (37%), 57 s summed over jobs; left free slots to others: a priority run 6 s of 25 s wall); 4 more green in the cache / OK [ran] [tree c249150a230d] [world c30dcdb9a4] (2026-11-19T05:57:02Z)
- (ac 1) `python3 plugin/tests/run.py test_speed_promises` → exit 0 · Ran 0 tests in 3.9s (0 jobs, 8 at a time; slowest: ; cpu 2.1 s); 21 more green in the cache / OK [ran] [tree a7795fc1f1c3] [world c30dcdb9a4] (2026-11-19T17:18:23Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6e005fd1d)` → as recorded before the merge, after lane tip 6e005fd1d [tree a7795fc1f1c3] (2026-11-19T17:18:23Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6e005fd1d)` → as recorded before the merge, after lane tip 6e005fd1d [tree a7795fc1f1c3] (2026-11-19T17:18:23Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6e005fd1d)` → as recorded before the merge, after lane tip 6e005fd1d [tree a7795fc1f1c3] (2026-11-19T17:18:23Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6e005fd1d)` → as recorded before the merge, after lane tip 6e005fd1d [tree a7795fc1f1c3] (2026-11-19T17:18:23Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6e005fd1d)` → as recorded before the merge, after lane tip 6e005fd1d [tree a7795fc1f1c3] (2026-11-19T17:18:23Z)
## Log
- 2026-11-18T21:00:02Z created
- 2026-11-18T21:00:23Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_speed_promises`
- 2026-11-19T04:57:42Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5028.builder.md
- 2026-11-19T04:58:06Z focused
- 2026-11-19T04:58:06Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-19T05:20:25Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-19T05:22:43Z check started on 6e005fd1d (pid 1418536, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5028.log)
- 2026-11-19T05:37:18Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-19T05:57:02Z check green on 6e005fd1d
- 2026-11-19T12:23:29Z merged worktree-agent-a21440fe7cf51eac3 in merge train
- 2026-11-19T14:37:38Z land --merged: left active: a running train holds trunk: the close waits for it, and the next land retries it; its lane is kept
- 2026-11-19T16:29:19Z verified: the full suite is green on 787233b4a, which contains fcef58dcd
- 2026-11-19T17:18:33Z done
- 2026-11-19T17:18:37Z committed 861ca8e72 (1 file)
- 2026-11-19T17:18:46Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a21440fe7cf51eac3
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3272 [FEATURE M, done, 3 steps] Moon C-001150: one table of speed promises for hot CLI verbs and hook imports, enforced by a robust test — lesson: none: a reviewed bui…
- T-5009 [FEATURE M, planned, 3 steps] Yardstick verb: sampo bench yardstick shows the gap per task kind and records it (slice of T-4314)
- T-5030 [FEATURE M, active, 1 steps] Rust decisions are recorded with their numbers (slice of T-4312)
- decision 2026-11-05: [costly] T-3219: the standing core yes now passes self-change gate holds made only of footprint, verb-count or hook-speed rows, per the user's 'I sa…
- the similar finished task took 3 steps
## Close fields
CHANGELOG: The speed-promise table now also holds CPU ratios for sampo status, task list and queue, gated by the same two-window Live test as the other hot verbs (T-5028)
TITLE: Per-verb CPU promises cover status, task list and queue (T-5028)
LESSON: A gate that already loops over a table needs only a measured row to cover a new verb; set the limit to the table's own headroom, not a tight margin, or it flakes.
NUMBERS: speed promise rows: 4 -> 7; measured ratios status 9.6-10.0x, task list 6.5-7.2x, queue 6.8-7.4x
DOCS: none: the table's header comment documents it
## Measurements
speed promise rows: 4 -> 7; measured ratios status 9.6-10.0x, task list 6.5-7.2x, queue 6.8-7.4x
## Lessons
- A gate that already loops over a table needs only a measured row to cover a new verb; set the limit to the table's own headroom, not a tight margin, or it flakes.
## Files touched
- .fm-scratch/measure.py
- plugin/tests/test_speed_promises.py
- plugin/tests/speed_promises.py
