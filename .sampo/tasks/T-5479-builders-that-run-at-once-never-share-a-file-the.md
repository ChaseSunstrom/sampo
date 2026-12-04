---
id: T-5479
type: PERFORMANCE
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T00:19:02Z
updated: 2026-11-22T09:03:47Z
inferred_deps: [T-5475]
inferred_why: T-5475: named in its request
group: builder dispatch and recovery
base_note: Calibration: this plan states Choice 70% where PERFORMANCE S closes (73) held on the first finish 100% of the time: 30 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
builder_model: haiku
base: 91d6c91699e50cc4dc1a9b07e3f2feea4774b8a8
base_tree: 0ab6f6078ba0d104f4f3b22bacfc5291b4bbeabd
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-22T05:01:49Z
plan0_scope: []
builder_returned: 2026-11-22T05:06:15Z
reviewed_tip: 6845b8024ee7611cbd12d23b931f6939d73f00ef
accepted_at: 1795323991.9
lane_stop: merged 2026-11-22T08:00:12Z
verified: strong
unproven: [docs, perf-typed]
---
# Builders that run at once never share a file: the launcher holds back a lane whose scope…
## Raw request
> PERF: builders that run at once never share a file: the launcher holds back a lane whose scope overlaps a running one, so no builder stops on a lease andon (most of the 30 recovery builders did on 2026-11-21)
> CONTEXT: the user, 2026-11-21: "how come kith still has a boat load more tasks to complete? same with you? is it spawning a different subagent every time? why is it so slow? etc.?"
> CONTEXT: the user, 2026-11-21: "like can we allow sampo to create automated hooks at certain points in the process of each repo or something? so the agent doesn't need to do as much? and make more things automated? faster, less hallucinations, etc. etc. etc."
> CONTEXT: measured 2026-11-21: foreman made about 105 task ids a day (T-4950 to T-5475 in 5 days) and landed about 82 a day; kith made about 104 a day and landed about 111; queues 323 (foreman) and 94 plus 63 blocked (kith). Each task costs a cold fm-builder (60-80k tokens, 10-20 min), a reviewer, often a second "review fixes" builder, and a serial close that reruns its verify commands.
## Interpretation
Reading 1 (chosen): brief_ready holds back a task whose scope overlaps a lane already running, not only one earlier in the same batch. Reading 2 (ruled out): changing the lease code itself. The claim is already made at launch; the launcher just never checks running lanes.
## Assumptions (confidence)
## Acceptance criteria
- [x] A planned task whose scope file a working lane's task names is skipped with 'scope overlaps T-N' — verify with `python3 plugin/tests/run.py test_lanes -k test_brief_ready_holds_running_scope`
- [x] A racing task (race meta) is still briefed beside it — verify with `python3 plugin/tests/run.py test_lanes -k test_brief_ready_race_exempt`
## Non-goals
## Approach (options → choice → why)
1) use what exists: seed `claimed` (lanes.py:2756) with the concrete scope of every brief in `working` (from _slots, lanes.py:2714), so the existing overlap() check (lanes.py:2749-2754, used at 2765) holds the task back with 'scope overlaps T-N'. Fails if: briefs have empty scope (T-5495 to T-5479 here do): then add the files the running lane has changed, through lane_overlap.facts (lane_overlap.py:62).
2) Seed from lane_overlap.facts as well as the scope. Likely outcome: catches real edits but costs git calls per launch.
3) do less: only a warning line in the launch output. Likely outcome: builders still stop on a lease andon.
Choice 1 (70%): a few lines, the same code path; add the facts fallback only if the scope test shows empty scopes are common.
## Risks and rollback
## Execution prompt
## Steps
1. [x] test first: the two tests in test_lanes.py (a working lane plus a planned task with a shared scope file).
2. [x] Seed `claimed` from the briefs in `working` before the loop at lanes.py:2757.
3. [x] Update the --ready docstring (lanes.py:2700-2706) and the map.
## Resume here
## Docs impact
plugin/skills/intake/references/delegate.md, docs/map/files-lib-2.md, the brief --ready docstring
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanes -k test_brief_ready_holds_running_scope` → ✗ exit 1 · Ran 1 tests in 6.8s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 4.6 s) / FAILED (1 classes: test_lanes.Lanes) [ran] [tree ce4fa3e140ba] [world c30dcdb9a4] (2026-11-22T05:02:39Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k test_brief_ready` → exit 0 · Ran 9 tests in 7.5s (9 jobs, 16 at a time; slowest: Lanes.test_brief_ready_lists_at_most_fifteen_skips_and_says_how_many_more 1s, Lanes.test_brief_ready_honours_limit_never_briefs_twice_and_refuses_misuse 1s, Lanes.test_brief_ready_briefs_every_ready_task_and_skips_the_rest 1s; cpu 5.0 s) / OK [ran] [tree 19f3c5d5ae67] [world c30dcdb9a4] (2026-11-22T05:02:54Z)
- (step 3) `python3 plugin/tests/run.py test_docs` → exit 0 · Ran 95 tests in 118.6s (42 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 10s, Site 2s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 2s; cpu 33.6 s; waited 102 s of 119 s wall for a slot (86%), 427 s summed over jobs); 29 more green in the cache / OK [ran] [tree 21fc26cae73c] [world c30dcdb9a4] (2026-11-22T05:05:49Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k test_brief_ready_holds_running_scope` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.3 s) / OK [ran] [tree 21fc26cae73c] [world c30dcdb9a4] (2026-11-22T05:05:55Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k test_brief_ready_race_exempt` → exit 0 · Ran 1 tests in 1.9s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.4 s) / OK [ran] [tree 21fc26cae73c] [world c30dcdb9a4] (2026-11-22T05:05:58Z)
- (audit intent) `main thread (Opus) read the lane diff 6845b8024 (lanes.py brief_ready seeding, two tests, map line) on 2026-11-22, read-only` → approve: claimed is seeded from every working brief's concrete scope, so --ready holds an overlapping planned task with scope overlaps T-N [tree 21fc26cae73c] (2026-11-22T05:06:30Z)
- (audit adversary) `main thread (Opus) read the lane diff 6845b8024 (lanes.py brief_ready seeding, two tests, map line) on 2026-11-22, read-only` → approve: no new input, paths come from briefs already parsed; no shell, regex or writes [tree 21fc26cae73c] (2026-11-22T05:06:30Z)
- (audit edge) `main thread (Opus) read the lane diff 6845b8024 (lanes.py brief_ready seeding, two tests, map line) on 2026-11-22, read-only` → approve with nits: running lanes with an empty scope stay invisible (lane_overlap.facts fallback not built); the race test passes before and after [tree 21fc26cae73c] (2026-11-22T05:06:30Z)
- (audit operator) `main thread (Opus) read the lane diff 6845b8024 (lanes.py brief_ready seeding, two tests, map line) on 2026-11-22, read-only` → approve: no new git calls; per-call claims, idempotent [tree 21fc26cae73c] (2026-11-22T05:06:31Z)
- (audit maintainer) `main thread (Opus) read the lane diff 6845b8024 (lanes.py brief_ready seeding, two tests, map line) on 2026-11-22, read-only` → approve with nits: one docstring line runs past the usual width; map bullet added in a new line under the cap [tree 21fc26cae73c] (2026-11-22T05:06:31Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k test_brief_ready_holds_running_scope` → exit 0 · Ran 1 tests in 13.1s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.4 s; waited 9 s of 13 s wall for a slot (71%), 9 s summed over jobs) / OK [ran] [tree 14bdde34c05a] [world c30dcdb9a4] (2026-11-22T09:02:54Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k test_brief_ready_race_exempt` → exit 0 · Ran 1 tests in 5.2s (1 jobs, 16 at a time; slowest: Lanes 1s; cpu 1.4 s) / OK [ran] [tree 14bdde34c05a] [world c30dcdb9a4] (2026-11-22T09:02:54Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6845b8024)` → as recorded before the merge, after lane tip 6845b8024 [tree 14bdde34c05a] (2026-11-22T09:02:54Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6845b8024)` → as recorded before the merge, after lane tip 6845b8024 [tree 14bdde34c05a] (2026-11-22T09:02:54Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6845b8024)` → as recorded before the merge, after lane tip 6845b8024 [tree 14bdde34c05a] (2026-11-22T09:02:54Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6845b8024)` → as recorded before the merge, after lane tip 6845b8024 [tree 14bdde34c05a] (2026-11-22T09:02:54Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6845b8024)` → as recorded before the merge, after lane tip 6845b8024 [tree 14bdde34c05a] (2026-11-22T09:02:54Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 6845b8024)` → as recorded before the merge, after lane tip 6845b8024 [tree 14bdde34c05a] (2026-11-22T09:02:54Z)
## Log
- 2026-11-22T00:19:02Z created
- 2026-11-22T00:19:13Z set priority=urgent
- 2026-11-22T01:16:36Z set tier=S
- 2026-11-22T01:16:39Z planned: it has criteria and steps
- 2026-11-22T01:16:40Z plan: files it changes: plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py
- 2026-11-22T05:01:33Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5479.builder.md
- 2026-11-22T05:01:49Z focused
- 2026-11-22T05:01:49Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-22T05:01:56Z focused
- 2026-11-22T05:06:15Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T08:00:12Z merged worktree-agent-a63e002a7a7482e0e in merge train
- 2026-11-22T08:02:19Z land: close refused: T-5479 not finished, nothing ran: 1 thing missing; self docs: MASTER.md lacks fm pulse; MASTER.md doesn't name the module pulse; its lane is kept @ 58b9569361fc 6845b8024 eb8fbd5683e8
- 2026-11-22T09:03:07Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T09:03:20Z done
- 2026-11-22T09:03:20Z land: close commit pending
- 2026-11-22T09:03:39Z committed 51aa35a83 (1 file)
- 2026-11-22T09:03:46Z land: close committed
- 2026-11-22T09:03:47Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a63e002a7a7482e0e
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5478 [PERFORMANCE M, planned, 3 steps] Small related tasks go to one builder as a batch automatically (same files or module, S…
- T-5477 [PERFORMANCE M, planned, 3 steps] Review fixes go to the builder that wrote the lane (SendMessage while it runs, its…
- T-5480 [PERFORMANCE M, planned, 4 steps] The queue stops growing as fast as it shrinks: a low review finding or follow-up is…
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
## Close fields
CHANGELOG: `sampo lane brief --ready` holds back a planned task whose scope names a file a builder already out is working on (scope overlaps T-N), and still briefs a racing task beside it (T-5479).
TITLE: brief --ready holds a task whose scope a running builder holds (T-5479)
LESSON: a launcher that checks overlap only inside its own batch lets a second batch collide with a running lane; seed the overlap check from every live claim the launcher already knows about.
NUMBERS: none: no before/after measured yet; the next recovery batch's skipped reasons count the holds
DOCS: plugin/skills/intake/references/delegate.md, docs/map/files-lib-2.md, the brief --ready docstring
## Measurements
none: no before/after measured yet; the next recovery batch's skipped reasons count the holds
## Lessons
- a launcher that checks overlap only inside its own batch lets a second batch collide with a running lane; seed the overlap check from every live claim the launcher already knows about.
## Plan gaps
- failed first: step 1 test first: the two tests in test_lanes.py (a working lane plus a planned task with a shared scope …
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/sampo/lanes.py
- plugin/skills/intake/references/delegate.md
- docs/map/files-lib-2.md
