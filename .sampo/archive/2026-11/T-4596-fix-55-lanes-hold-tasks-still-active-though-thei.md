---
id: T-4596
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-13T20:59:45Z
updated: 2026-11-14T01:09:36Z
builder_model: haiku
base: 02b15b3ca6bbade709a064cb5529a51aaa1cb948
base_tree: f5ed396018ca2846182132b6fda911cf702671bb
predict_minutes: 45
predict_attempts: 1
plan0_at: 2026-11-13T21:00:46Z
plan0_scope: []
builder_returned: 2026-11-13T22:57:42Z
lane_stop: merged 2026-11-14T00:03:39Z
inferred_deps: [T-4585]
inferred_why: T-4585: named in its request
group: lane land refusals and waits
lane_verified: 40e93210c101bdfcfc76058988d2d54a6dc744a0
verified: strong
unproven: [docs]
---
# FIX: 55 lanes hold tasks still 'active' though their work is on the trunk: a hand train…
## Raw request
> FIX: 55 lanes hold tasks still 'active' though their work is on the trunk: a hand train (sampo lane merge A B) lands lanes and closes nothing, and closing one by hand reruns the whole gate (T-4576's close: about 45 min, T-4585). Wanted: one verb (sampo lane land --merged, or lane land itself) that finds every lane whose tip is already an ancestor of the trunk, removes the lane and closes its task from the builder's report lines and the audits on record, proving each criterion with its own verify on the trunk, and reusing the trunk's newest verified gate pass (the train's gate or the post-merge verify) instead of a full gate per task; a task whose verify fails on the trunk is left active with the reason; and a hand train closes what it lands the same way
## Interpretation
Reading 1 (chosen): sampo lane land trains waiting lanes and closes each landed task from its brief's Close fields; sampo lane merge A B (a train by hand) lands and closes nothing, so on 2026-11-13 55 lanes held tasks still active with their commits on the trunk. Two parts: (a) the close that lane land runs after its own train is also run for every lane whose tip is already an ancestor of the trunk (found with git merge-base --is-ancestor), by lane land and by a new sampo lane land --merged that does only that (no train); (b) sampo lane merge with several ids closes what it lands through the same function. The close keeps every check sampo task finish makes; what it must not do is run the full gate once per task: the gate pass on record for the trunk tip (the train's own, or the post-merge verify's) is reused, as sampo check already does while only CHANGELOG.md and the sync mirror change. A task whose own verify fails on the trunk, or that lacks Close fields or audits, stays active with the reason logged on it and listed in the output. Reading 2 (ruled out): mark them done with no checks; a close is evidence. Reading 3 (ruled out): close each by hand; it took about 45 minutes for one today.
## Assumptions (confidence)
## Acceptance criteria
- [x] sampo lane land --merged closes every lane whose tip is an ancestor of the trunk (lane removed, task closed through finish's checks from its Close fields and recorded audits) with one gate pass reused for all, leaves a dirty lane or a task whose verify fails active with the reason listed, and a multi-id sampo lane merge closes what it lands the same way — verify with `python3 plugin/tests/run.py test_land_merged`
## Non-goals
No close without finish's checks; no forced or granted state; lanes with commits not on the trunk are never removed; nothing done beside an active main task (the existing rule).
## Approach (options → choice → why)
1) use what exists: train._land's per-lane close (lane removed, task focused, closed from the brief's Close fields through sampo task finish's own checks), the gate-pass reuse in sampo check, lanes' list of worktrees and branches; factor the close into one function, call it for already-merged lanes, and call it from the multi-id lane merge. Measure: how long the close of three already-merged lanes takes before (by reading the code path: one gate each) and after (run it on a fixture). Likely outcome: 55 lanes close in one background run with one gate pass reused; fails if: finish's reuse does not hold across two closes because each close commits a CHANGELOG line, in which case the closes are batched into one commit or the reuse is taught that a close commit changes only the changelog and state. 2) a tidy rule that removes merged lanes. Likely outcome: disk freed; fails if: tasks stay active. 3) do less: only the --merged sweep, hand trains unchanged. Likely outcome: the backlog clears once; fails if: it grows again with every hand train. Choice 1 (80%): the close function exists and only its callers are missing.
## Risks and rollback
Risk: a lane removed whose branch had a commit not on the trunk; the ancestor test is on the lane's tip and a dirty lane is left alone with a note. Rollback: revert the commit; branches are kept by git until pruned.
Blast radius (sampo graph blast): co-changes MASTER.md, plugin/lib/fmcli.py, plugin/lib/fmgenesis.py, plugin/tests/test_genesis.py, plugin/lib/fmdoctor.py; past FIXes T-2261, T-2334, T-2413, T-2423, T-2430.
## Execution prompt
## Steps
1. [x] read train._land's close, sampo task finish's gate reuse and lane merge's multi-id path; failing tests in plugin/tests/test_land_merged.py on a fixture repo with three merged lanes (one dirty, one whose verify fails)
2. [x] the shared close, the --merged sweep, the hand train's close; verbs' help text; map note in a docs/map shard
## Resume here
<!-- auto -->
- 2026-11-13T21:12:19Z step 1/2: read train._land's close, sampo task finish's gate reuse and lane merge's multi-id path; failing tests in plugin/tests/test_land_merged.py on a fixture repo with three merged lanes (one dirty, one whose verify fails)
- git: worktree-agent-a02e2c6867141cfd1; 5 uncommitted: docs/map/files-lib-4.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/tests/test_land_merged.py
- touched since last checkpoint: plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/tests/test_land_merged.py, docs/map/files-lib-4.md
## Docs impact
docs/map/files-lib-4.md (map entry for `lane land --merged` and the shared close), plus the `--merged` help text in `plugin/lib/sampo/cli.py`.
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_land_merged` → ✗ exit 1 · Ran 11 tests in 58.8s (1 jobs, 8 at a time; slowest: Merged 27s; cpu 12.9 s) / FAILED (1 classes: test_land_merged.Merged) [ran] [tree 3a1f9c3ed2ab] [world c30dcdb9a4] (2026-11-13T21:07:03Z)
- (ac 1) `python3 plugin/tests/run.py test_land_merged 2>&1 | tail -60` → ✗ exit 1 · Ran 11 tests in 35.5s (11 jobs, 8 at a time; slowest: Merged.test_a_multi_id_lane_merge_closes_what_it_lands 13s, Merged.test_merged_closes_every_merged_lane_on_one_gate_run_when_no_pass_is_on_record 10s, Merged.test_merged_reuses_the_trains_gate_pass_so_no_gate_runs_at_all 9s; cpu 22.9 s; waited 105 s for a slot) / FAILED (2 classes: test_land_merged.Merged.test_merged_leaves_a_dirty_lane_a_failing_verify_and_a_task_with_no_close_fields_active_with_the_reason, test_land_merged.Merged.test_merged_with_a_red_gate_closes_nothing) [ran] [tree f753b9f7a003] [world c30dcdb9a4] (2026-11-13T21:08:48Z)
- (ac 1) `python3 plugin/tests/run.py test_land_merged 2>&1 | tail -40` → ✗ exit 1 · Ran 12 tests in 32.6s (12 jobs, 8 at a time; slowest: Merged.test_a_multi_id_lane_merge_closes_what_it_lands 9s, Merged.test_merged_reuses_the_trains_gate_pass_so_no_gate_runs_at_all 8s, Merged.test_merged_closes_every_merged_lane_on_one_gate_run_when_no_pass_is_on_record 8s; cpu 24.7 s; waited 98 s for a slot) / FAILED (1 classes: test_land_merged.Merged.test_before_three_hand_closes_cost_the_gate_runs_this_measures) [ran] [tree 5b3e2605cda2] [world c30dcdb9a4] (2026-11-13T21:09:43Z)
- (ac 1) `python3 plugin/tests/run.py test_land_merged 2>&1 | tail -30` → exit 0 · Ran 12 tests in 35.5s (12 jobs, 8 at a time; slowest: Merged.test_merged_reuses_the_trains_gate_pass_so_no_gate_runs_at_all 9s, Merged.test_the_pass_survives_each_close_s_changelog_line_for_tasks_whose_own_verify_is_the_full_check 9s, Merged.test_a_multi_id_lane_merge_closes_what_it_lands 8s; cpu 30.3 s; waited 100 s for a slot) / OK [ran] [tree d0bb62c95eb6] [world c30dcdb9a4] (2026-11-13T21:11:23Z)
- (step 2) `python3 plugin/tests/run.py test_land_merged` → exit 0 · Ran 12 tests in 31.2s (12 jobs, 8 at a time; slowest: Merged.test_a_multi_id_lane_merge_closes_what_it_lands 9s, Merged.test_merged_reuses_the_trains_gate_pass_so_no_gate_runs_at_all 8s, Merged.test_merged_closes_every_merged_lane_on_one_gate_run_when_no_pass_is_on_record 8s; cpu 30.3 s; waited 96 s for a slot) / OK [ran] [tree 219666326e7b] [world c30dcdb9a4] (2026-11-13T21:12:05Z)
- (audit intent) `read close_landed, land_merged, _merged_lanes, _note_left and cmd(close=True) at the lane tip against the 55 landed-but-active lanes` → pass: one shared close for land, the multi-id merge and the --merged sweep; gate pass on record reused, else one check; red closes nothing [tree f5ed396018ca] (2026-11-13T23:28:11Z)
- (audit edge) `walked: dirty lane, no close fields, failing verify, a land already running (lock), an active main task, repeated sweeps` → pass: each is left active with its reason logged once; an unmerged lane is never touched [tree f5ed396018ca] (2026-11-13T23:28:11Z)
- (audit adversary) `merged trunk 02b15b3ca, ran test_land_merged test_lane_land test_lane_train test_core.LazyPatterns` → pass: OK, exit 0 [tree f5ed396018ca] (2026-11-13T23:28:12Z)
- (ac 1) `python3 plugin/tests/run.py test_land_merged` → exit 0 · Ran 12 tests in 8.4s (12 jobs, 8 at a time; slowest: Merged.test_a_multi_id_lane_merge_closes_what_it_lands 5s, Merged.test_merged_reuses_the_trains_gate_pass_so_no_gate_runs_at_all 5s, Merged.test_merged_closes_every_merged_lane_on_one_gate_run_when_no_pass_is_on_record 5s; cpu 26.3 s) / OK [ran] [tree 280c78dfcac6] [world c30dcdb9a4] (2026-11-14T01:09:12Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 320acb05d)` → as recorded before the merge, after lane tip 320acb05d [tree 280c78dfcac6] (2026-11-14T01:09:12Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 320acb05d)` → as recorded before the merge, after lane tip 320acb05d [tree 280c78dfcac6] (2026-11-14T01:09:12Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 320acb05d)` → as recorded before the merge, after lane tip 320acb05d [tree 280c78dfcac6] (2026-11-14T01:09:12Z)
## Log
- 2026-11-13T20:59:45Z created
- 2026-11-13T21:00:13Z planned: it has criteria and steps
- 2026-11-13T21:00:17Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4596.builder.md
- 2026-11-13T21:00:46Z focused
- 2026-11-13T21:00:46Z predicted from its closes: 45 min, 1 attempt(s)
- 2026-11-13T21:04:11Z focused
- 2026-11-13T22:57:42Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-14T00:03:39Z merged worktree-agent-a02e2c6867141cfd1 in merge train
- 2026-11-14T00:54:34Z verified: the full suite is green on 40e93210c, which contains 40e93210c
- 2026-11-14T01:09:25Z done
- 2026-11-14T01:09:29Z committed a5dcfc7d0 (1 file)
- 2026-11-14T01:09:36Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a02e2c6867141cfd1
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4386 [FIX M, done, 3 steps] FIX: sampo code ends a run at the plan when one criterion's verify is still refused… — lesson: one unprovable criterion should cost that cr…
- T-4540 [FIX M, active, 2 steps] FIX: a train that passed its gate is thrown away whole when trunk moved meanwhile…
- T-4349 [FEATURE M, planned, 4 steps] FEATURE: sampo lane sync ID [--onto BRANCH]: a finished lane that conflicts with main…
- decision 2026-11-08: [costly] Parked T-3926 at a one-way, ambiguous step: implement sampo safe / safe off (cli verb reusing serve.panic_stop and c.set_panic; land/train …
- the similar finished task took 3 steps
## Close fields
CHANGELOG: `sampo lane land --merged` sweeps the lanes whose work is already on the trunk and closes their tasks through one shared close on one reused gate pass, and a multi-id `sampo lane merge` now closes what it lands (T-4596).
TITLE: lane land --merged and one shared close for landed lanes (T-4596)
LESSON: A step that lands work must close its task through the same function every landing path uses, and the gate pass on record for the trunk is reused across closes instead of rerun for each.
NUMBERS: gate runs to close N merged lanes: one per hand close, by code reading → 0 with a pass on record, else 1 (`test_land_merged` fixture).
DOCS: docs/map/files-lib-4.md (map entry for `lane land --merged` and the shared close), plus the `--merged` help text in `plugin/lib/sampo/cli.py`.
WHY-NOT-CAUGHT: none: a hand train closing nothing was a missing feature, with no test asserting that a landing path closes its tasks.
## Measurements
gate runs to close N merged lanes: one per hand close, by code reading → 0 with a pass on record, else 1 (`test_land_merged` fixture).
## Why not caught
none: a hand train closing nothing was a missing feature, with no test asserting that a landing path closes its tasks.
## Lessons
- A step that lands work must close its task through the same function every landing path uses, and the gate pass on record for the trunk is reused across closes instead of rerun for each.
## Plan gaps
- failed first: step 1 read train._land's close, sampo task finish's gate reuse and lane merge's multi-id path; failing te…
## Files touched
- plugin/tests/test_land_merged.py
- plugin/lib/sampo/train.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/cli.py
- docs/map/files-lib-4.md
