---
id: T-9348
type: PERFORMANCE
tier: M
status: done
priority: urgent
scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]
depends_on: []
source: discovered
created: 2026-12-01T08:44:12Z
updated: 2026-12-01T19:23:58Z
asked: derived
builder_model: haiku
base: 75f54335100a49bd84b8437b579f9fcb9fb57592
base_tree: db5a0b9d47c15ce2f376620dc69973c38bfc7f8d
predict_minutes: 38
predict_attempts: 1
plan0_at: 2026-12-01T18:09:59Z
plan0_scope: [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]
builder_returned: 2026-12-01T18:15:13Z
returned_tip: a972becaac1041f840686d52d75f96afd999526e
verify_gaps: []
pilot_for: 2026-12-01T18:15:13Z
review_tree: 9be31f04dead
pilot_outcome: exception
pilot_reason: sampo: refused: T-9348 not accepted, nothing recorded: the close would refuse this lane: edited outside scope [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]: ANDON.md; widen it (sampo task set T-9348 scope=…) or say why after your last edit of ANDON.md (sampo task log T-9348 "scope: <why>";
pilot_done_for: 2026-12-01T18:15:13Z
pilot_done_tip: f5ed09d72176b5a488f8ec3acb029c969b07ffbf
pilot_done_at: 2026-12-01T18:18:02Z
pilot_exc_tip: f5ed09d72176b5a488f8ec3acb029c969b07ffbf
pilot_exc_tries: 1
pilot_exc_code: c6d3dc977504
pilot_exc_at: 2026-12-01T18:18:02Z
reviewed_tip: a972becaac1041f840686d52d75f96afd999526e
ptier: small
ptier_why: M, 2 file(s), 57 changed lines, linked tests
accepted_tip: a972becaac1041f840686d52d75f96afd999526e
accepted_at: 1796149469.8
lane_stop: merged 2026-12-01T18:53:03Z
verified: strong
unproven: [perf-typed]
---
# Runner shares mid-size files too: lanepilot.py (176 KB, 61 planned tasks) and serve.py (178 KB, 27) run one lane at a time, though T-8225 measured 0 of 70 real merge conflicts on shared files
## Raw request
> Runner shares mid-size files too: lanepilot.py (176 KB, 61 planned tasks) and serve.py (178 KB, 27) run one lane at a time, though T-8225 measured 0 of 70 real merge conflicts on shared files
## Interpretation
Reading 1 (chosen): the pick's share rule is a size cutoff (serve.py:489-494, _big_file at serve.py:762), so a 176 KB file that 61 planned tasks name is held by one lane at a time and an urgent head on it holds 66 tasks; share mid-size files with a holder cap scaled to size. Reading 2 (ruled out): raise SHARE_LANES above 16 for the big files; the T-8225 comment (serve.py:491-493) measured that the held count stops falling past 16, so it frees nothing.
## Assumptions (confidence)
## Acceptance criteria
- [x] a 100 KB file is shared by up to 8 lanes and the ninth task on it waits; a 300 KB file still takes 16; a 1 KB file still holds the task — verify with `python3 plugin/tests/run.py test_serve -k UnlandedShare`
- [x] the pick's other file-hold tests stay green — verify with `python3 plugin/tests/run.py test_serve -k UnlandedOverlap`
## Non-goals
## Approach (options → choice → why)
Option 1: use what exists: turn SHARE_BYTES into a ladder SHARE_TIERS = ((256 KB, 16), (64 KB, 8)) read by _big_file (serve.py:762), _hold (serve.py:774), _hits (serve.py:811) and _passed_hit (serve.py:820), so each shared file's holder cap comes from its size; likely outcome: lanepilot.py, serve.py, test_lanepilot.py, test_serve.py, plugin/tests/run.py and pilotsig.py (70-230 KB, 20-61 planned tasks each) take up to 8 lanes at once. Option 2: do less: lower the SHARE_BYTES constant to 64 KB and leave 16 holders on every shared file; likely outcome: the same files freed by a one-line diff; fails if a 70 KB file with 16 lanes on it conflicts at land, since a mid-size file has fewer functions to spread edits over. Option 3: hold functions, not files: plans name the functions they change and holders share any file when the names differ; likely outcome: the most tasks freed, but it needs a plan field and a diff check at each return, a task of its own. Choice 1 (75%): it frees the same files as option 2 with a cap scaled to the file's size, keeps the 16-holder rule T-8225 measured for big files, and is a few lines in four functions I read.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, plugin/tests/test_parallel.py, CHANGELOG.md, plugin/lib/sampo/hooks.py, plugin/lib/sampo/cli.py; past FIXes T-6399, T-6409, T-6412, T-6444, T-6480.
## Execution prompt
## Steps
1. [x] Red first: add the 100 KB case (8 holders share it, the ninth waits) and the 300 KB case (16) to test_serve.UnlandedShare; run the class alone on the start tree; sampo task prove
2. [x] serve.py: SHARE_TIERS ladder; _big_file returns the file's holder cap (0 when not shared); _hold, _hits and _passed_hit read that cap instead of SHARE_LANES; update the T-8029/T-8225 comment with the per-file planned-task counts
3. [x] Run test_serve UnlandedShare and LaneFiles alone; record evidence
## Resume here
## Docs impact
none: not stated by the builder
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_serve -k UnlandedShare` → ✗ exit 1 · Ran 15 tests in 24.8s (15 jobs, 14 at a time; slowest: UnlandedShare.test_a_300_kb_file_is_still_shared_by_16_lanes 5s, UnlandedShare.test_a_share_tally_names_the_held_tasks_the_picks_would_refuse 4s, UnlandedShare.test_a_big_file_is_shared_by_up_to_share_lanes_and_the_next_task_on_it_waits 4s; cpu 26.0 s; waited 12 s of 25 s wall for a slot (48%), 90 s summed over jobs; left free slots to others: a priority run 3 s of 25 s wall) / FAILED (1 classes: test_serve.UnlandedShare.test_a_100_kb_file_is_shared_by_8_lanes_and_the_ninth_task_on_it_waits) [ran] [tree c49e6e3570f2] [world c30dcdb9a4] (2026-12-01T18:10:48Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k UnlandedShare` → exit 0 · Ran 15 tests in 14.7s (15 jobs, 14 at a time; slowest: UnlandedShare.test_a_big_file_is_shared_by_up_to_share_lanes_and_the_next_task_on_it_waits 4s, UnlandedShare.test_a_share_tally_names_the_held_tasks_the_picks_would_refuse 4s, UnlandedShare.test_a_300_kb_file_is_still_shared_by_16_lanes 4s; cpu 21.8 s; waited 11 s of 15 s wall for a slot (72%), 73 s summed over jobs; left free slots to others: a priority run 2 s of 15 s wall) / OK [ran] [tree 3e1cc9f7be0d] [world c30dcdb9a4] (2026-12-01T18:11:16Z)
- (step 2) `python3 plugin/tests/run.py test_serve -k UnlandedShare` → exit 0 · Ran 15 tests in 14.7s (15 jobs, 14 at a time; slowest: UnlandedShare.test_a_big_file_is_shared_by_up_to_share_lanes_and_the_next_task_on_it_waits 4s, UnlandedShare.test_a_share_tally_names_the_held_tasks_the_picks_would_refuse 4s, UnlandedShare.test_a_300_kb_file_is_still_shared_by_16_lanes 4s; cpu 21.8 s; waited 11 s of 15 s wall for a slot (72%), 73 s summed over jobs; left free slots to others: a priority run 2 s of 15 s wall) / OK [ran] [tree 3e1cc9f7be0d] [world c30dcdb9a4] (2026-12-01T18:11:16Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k UnlandedOverlap` → exit 0 · Ran 1 tests in 2.7s (1 jobs, 14 at a time; slowest: UnlandedOverlap 1s; cpu 1.9 s) / OK [ran] [tree 3e1cc9f7be0d] [world c30dcdb9a4] (2026-12-01T18:11:23Z)
- (step 3) `python3 plugin/tests/run.py test_serve -k UnlandedOverlap` → exit 0 · Ran 1 tests in 2.7s (1 jobs, 14 at a time; slowest: UnlandedOverlap 1s; cpu 1.9 s) / OK [ran] [tree 3e1cc9f7be0d] [world c30dcdb9a4] (2026-12-01T18:11:23Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k UnlandedShare` → exit 0 · Ran 15 tests in 23.4s (15 jobs, 14 at a time; slowest: UnlandedShare.test_a_300_kb_file_is_still_shared_by_16_lanes 6s, UnlandedShare.test_a_big_file_is_shared_by_up_to_share_lanes_and_the_next_task_on_it_waits 6s, UnlandedShare.test_a_share_tally_names_the_held_tasks_the_picks_would_refuse 4s; cpu 22.6 s; waited 16 s of 23 s wall for a slot (66%), 108 s summed over jobs; left free slots to others: a priority run 5 s of 23 s wall) / OK [ran] [tree 9be31f04dead] [world c30dcdb9a4] (2026-12-01T18:14:51Z)
- (step 1) `python3 plugin/tests/run.py test_serve -k UnlandedShare` → exit 0 · Ran 15 tests in 23.4s (15 jobs, 14 at a time; slowest: UnlandedShare.test_a_300_kb_file_is_still_shared_by_16_lanes 6s, UnlandedShare.test_a_big_file_is_shared_by_up_to_share_lanes_and_the_next_task_on_it_waits 6s, UnlandedShare.test_a_share_tally_names_the_held_tasks_the_picks_would_refuse 4s; cpu 22.6 s; waited 16 s of 23 s wall for a slot (66%), 108 s summed over jobs; left free slots to others: a priority run 5 s of 23 s wall) / OK [ran] [tree 9be31f04dead] [world c30dcdb9a4] (2026-12-01T18:14:51Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k UnlandedOverlap` → exit 0 · Ran 1 tests in 3.9s (1 jobs, 14 at a time; slowest: UnlandedOverlap 1s; cpu 2.0 s) / OK [ran] [tree 9be31f04dead] [world c30dcdb9a4] (2026-12-01T18:14:56Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k UnlandedShare` → exit 0 · Ran 15 tests in 27.3s (15 jobs, 14 at a time; slowest: UnlandedShare.test_a_300_kb_file_is_still_shared_by_16_lanes 5s, UnlandedShare.test_a_share_tally_names_the_held_tasks_the_picks_would_refuse 5s, UnlandedShare.test_a_big_file_is_shared_by_up_to_share_lanes_and_the_next_task_on_it_waits 4s; cpu 22.4 s; waited 20 s of 27 s wall for a slot (73%), 170 s summed over jobs; left free slots to others: a priority run 4 s of 27 s wall) / OK [ran] [tree 9be31f04dead39f573a63df39968b1c136eaf915] [world c30dcdb9a4] (2026-12-01T18:15:48Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k UnlandedOverlap` → exit 0 · Ran 1 tests in 3.7s (1 jobs, 14 at a time; slowest: UnlandedOverlap 1s; cpu 1.9 s) / OK [ran] [tree 9be31f04dead39f573a63df39968b1c136eaf915] [world c30dcdb9a4] (2026-12-01T18:15:48Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 9be31f04dead] (2026-12-01T18:17:55Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 9be31f04dead] (2026-12-01T18:17:56Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 9be31f04dead] (2026-12-01T18:17:57Z)
- (audit adversary) `sampo:fm-reviewer a023f8b45458e5d0d` → approve with nits, 0 findings [tree 9be31f04dead] (2026-12-01T18:21:42Z)
- (audit intent) `fm-reviewer read the lane diff a972becaac against the brief and decision log` → ok: SHARE_TIERS 64 KB/8 and 256 KB/16 meet the criteria; LOW nits (vacuous 1 KB test, stale SHARE_BYTES text) filed as a follow-up [tree 9be31f04dead] (2026-12-01T18:23:58Z)
- (audit adversary) `fm-reviewer traced every kill/unlink sink in the diff and _big_file's path checks` → ok: killpg refuses non-int and pid<=1, _big_file refuses globs, .., absolute and NUL, stat errors stay exclusive [tree 9be31f04dead] (2026-12-01T18:23:59Z)
- (audit edge) `fm-reviewer read the tier boundaries and size source` → ok with nit: 63/64/255/256 KB boundary tests missing, filed as a follow-up [tree 9be31f04dead] (2026-12-01T18:24:00Z)
- (ac 1) `python3 plugin/tests/run.py test_serve -k UnlandedShare` → exit 0 · Ran 15 tests in 29.9s (15 jobs, 14 at a time; slowest: UnlandedShare.test_a_300_kb_file_is_still_shared_by_16_lanes 8s, UnlandedShare.test_a_big_file_is_shared_by_up_to_share_lanes_and_the_next_task_on_it_waits 8s, UnlandedShare.test_a_share_tally_names_the_held_tasks_the_picks_would_refuse 8s; cpu 24.6 s; waited 20 s of 30 s wall for a slot (68%), 167 s summed over jobs) / OK [ran] [tree 454c20964217] [world c30dcdb9a4] (2026-12-01T18:54:06Z)
- (ac 2) `python3 plugin/tests/run.py test_serve -k UnlandedOverlap` → exit 0 · Ran 1 tests in 4.3s (1 jobs, 14 at a time; slowest: UnlandedOverlap 1s; cpu 2.2 s) / OK [ran] [tree 454c20964217] [world c30dcdb9a4] (2026-12-01T18:54:06Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a972becaac)` → as recorded before the merge, after lane tip a972becaac [tree 454c20964217] (2026-12-01T18:54:06Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a972becaac)` → as recorded before the merge, after lane tip a972becaac [tree 454c20964217] (2026-12-01T18:54:06Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip a972becaac)` → as recorded before the merge, after lane tip a972becaac [tree 454c20964217] (2026-12-01T18:54:06Z)
## Log
- 2026-12-01T08:44:12Z created
- 2026-12-01T08:45:58Z set priority=urgent
- 2026-12-01T18:07:41Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9348.builder.md
- 2026-12-01T18:09:59Z focused
- 2026-12-01T18:09:59Z predicted from its closes: 38 min, 1 attempt(s)
- 2026-12-01T18:10:14Z focused
- 2026-12-01T18:18:02Z lane pilot: sampo: refused: T-9348 not accepted, nothing recorded: the close would refuse this lane: edited outside scope [plugin/lib/sampo/serve.py, plugin/tests/test_serve.py]: ANDON.md; widen it (sampo task set T-9348 scope=…) or say why after your last edit of ANDON.md (sampo task log T-9348 "scope: <why>";
- 2026-12-01T18:24:18Z scope: ANDON.md was the builder's question about the 2026-11-30 decision; the lead answered it (decision superseded in the log) and deleted the file, so the lane's diff is serve.py and test_serve.py only
- 2026-12-01T18:53:03Z merged worktree-agent-accb093654d02cdc5 in merge train
- 2026-12-01T18:54:11Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-12-01T18:54:19Z done
- 2026-12-01T18:54:19Z land: close commit pending
- 2026-12-01T19:23:54Z committed 8b245c7f71 (1 file)
- 2026-12-01T19:23:56Z land: close committed
- 2026-12-01T19:23:58Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-accb093654d02cdc5
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8225 [FIX S, done, 2 steps] FIX: the pool's share limit for a big file rises from 4 to 16 lanes: 0 of 70 lane pairs on cli.py/lanes.py/core.py/train.py conflict, and t…
- T-9049 [FIX M, blocked, 9 steps] Bottlenecks round 2: union-file leases, merged-not-done closes, L briefs, andon brief check, trunk-red auto-fixer, ando… — lesson: A rat…
- T-8407 [FIX M, done, 5 steps] Batch: Review findings left on T-7047 after it…; Review findings left on T-7279 after it…; A lane stacked on a blocked … — lesson: a reset …
- decision 2026-11-30: [confidence: 80%] [revisit: after 2026-12-14] Keep the runner's exclusive hold on lane files under 256 KB (serve.py, lanepilot.py, test_serve.py); s…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_batch_T6632.py, plugin/tests/test_serve.py
## Preflight
Changed in scope since this was planned (2026-12-01): plugin/lib/sampo/serve.py, plugin/tests/test_serve.py; re-ground the plan against them before editing
## Measurements
none: not measured by the builder
## Lessons
- none: not stated by the builder
## Files touched
- plugin/tests/test_serve.py
- plugin/lib/sampo/serve.py
- ANDON.md
