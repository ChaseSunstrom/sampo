---
id: T-4563
type: PERFORMANCE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-13T14:37:37Z
updated: 2026-11-14T02:44:50Z
builder_model: haiku
base: 1b1a103a69b4c9f9cd601c185c9b71a97108e2df
base_tree: 808beabd0d87142d2368867426c323f11eb808f2
predict_minutes: 9
predict_attempts: 1
plan0_at: 2026-11-13T16:57:53Z
plan0_scope: []
builder_returned: 2026-11-13T17:22:07Z
lane_stop: merged 2026-11-13T18:14:24Z
lane_verified: 4b1d8d0e3dd8af900387441c39aaaa323e570524
inferred_deps: [T-4542]
inferred_why: T-4542: named in its request
verified: strong
unproven: [docs, perf-typed]
---
# PERF: sampo lane accept now blocks up to 900 s on the repo-shape run (T-4542) and the…
## Raw request
> PERF: sampo lane accept now blocks up to 900 s on the repo-shape run (T-4542) and the lane's hold check then runs the same classes again; move the shape run into the detached check child as its first stage (refuse there, before the long part), reuse its green for the hold check, and fold core.REPO_SHAPE_MODULES and REPO_SHAPE_CLASSES into one list
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] the repo-shape run of sampo lane accept happens in the detached check child as its first stage (accept returns at once as before T-4542; a red shape ends the child with the refusal recorded on the lane, before the long part), a green shape result at the same tip is reused by the hold check instead of run again, and one list names the shape modules and classes — verify with `python3 plugin/tests/run.py test_accept_shape test_accept_check`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing tests in plugin/tests/test_accept_shape.py for the three behaviours, then move the run, reuse the green, fold the two lists
## Resume here
<!-- auto -->
- 2026-11-13T17:14:39Z steps 1/1 done
- git: worktree-agent-a68b16946a6183383; 10 uncommitted: docs/map/files-lib-4.md, plugin/agents/fm-builder.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_shape.py, plugin/tests/test_lanes.py, plugin/tests/test_macros.py
- touched since last checkpoint: plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, plugin/tests/test_macros.py, plugin/tests/test_accept_check.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, plugin/agents/fm-builder.md, docs/map/files-lib-4.md
## Docs impact
plugin/agents/fm-builder.md, docs/map/files-lib-4.md
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_accept_shape test_accept_check` → ✗ exit 1 · Ran 17 tests in 89.7s (4 jobs, 8 at a time; slowest: AcceptShape 4s, Fresh 1s, ContractShape 0s; cpu 11.3 s; waited 214 s for a slot); 54 more green in the cache / FAILED (2 classes: test_accept_shape.AcceptShape, test_accept_shape.ContractShape) [ran] [tree 31d9ac82358d] [world c30dcdb9a4] (2026-11-13T17:03:22Z)
- (step 1) `python3 plugin/tests/run.py test_accept_shape test_accept_check` → exit 0 · Ran 72 tests in 520.2s (18 jobs, 8 at a time; slowest: Review 7s, MergeTip 4s, Result 4s; cpu 24.7 s; waited 3252 s for a slot) / OK [ran] [tree 140c2736f2e6] [world c30dcdb9a4] (2026-11-13T17:14:38Z)
- (step 1) `python3 plugin/tests/run.py test_accept_shape test_accept_check test_lanes test_core.LazyPatterns test_suite_hygiene test_selfcheck test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv` → exit 0 · Ran 712 tests in 398.2s (428 jobs, 8 at a time; slowest: PerTestJobs.test_a_killed_class_is_timed_and_split_next_run 37s, Fences.test_a_panel_that_quits_or_hangs_never_passes 33s, RenameScan.test_no_fm_only_command_regex 11s; cpu 294.6 s; waited 2542 s for a slot); 110 more green in the cache / OK [ran] [tree 140c2736f2e6] [world c30dcdb9a4] (2026-11-13T17:21:56Z)
- (audit intent) `one fm-reviewer read commit 586497366 in full against the trunk` → accept returns at once; the shape run is the first stage of the detached check child, a red one refuses there and is recorded on the lane, a green one at the same tip is reused by the hold check, and one list (core.REPO_SHAPE) names modules and classes [tree 47a547e418b3] (2026-11-13T17:24:51Z)
- (audit edge) `the reviewer checked five sequences: a cut-off long check, a moved tip, retries, batching, and a crash between the stage and its record` → all five sound: the stored green is compared to the exact tip everywhere, a retry or restart without it runs the classes in full, a peer without a green is left out of a batch, the record is one atomic write [tree 47a547e418b3] (2026-11-13T17:24:51Z)
- (audit adversary) `asked whether any path clears a lane without the four shape classes green at its tip` → none found. Two low findings, both as on the trunk before: a shape red from a module outside the four classes can be overridden by a clean hold run, and the other shape modules are skipped on a restart; captured. The builder ran test_accept_shape, test_accept_check, test_lanes, test_core.LazyPatterns and the shape modules at the commit: 712 tests, OK [tree 47a547e418b3] (2026-11-13T17:24:51Z)
- (ac 1) `python3 plugin/tests/run.py test_accept_shape test_accept_check` → exit 0 · Ran 0 tests in 5.9s (0 jobs, 8 at a time; slowest: ; cpu 3.0 s); 72 more green in the cache / OK [ran] [tree 7153fa26dab9] [world c30dcdb9a4] (2026-11-14T02:43:59Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 586497366)` → as recorded before the merge, after lane tip 586497366 [tree 7153fa26dab9] (2026-11-14T02:43:59Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 586497366)` → as recorded before the merge, after lane tip 586497366 [tree 7153fa26dab9] (2026-11-14T02:43:59Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 586497366)` → as recorded before the merge, after lane tip 586497366 [tree 7153fa26dab9] (2026-11-14T02:43:59Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 586497366)` → as recorded before the merge, after lane tip 586497366 [tree 7153fa26dab9] (2026-11-14T02:43:59Z)
## Log
- 2026-11-13T14:37:37Z created
- 2026-11-13T15:27:34Z planned: it has criteria and steps
- 2026-11-13T16:05:01Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4563.builder.md
- 2026-11-13T16:57:53Z focused
- 2026-11-13T16:57:53Z predicted from its closes: 9 min, 1 attempt(s)
- 2026-11-13T18:14:24Z merged worktree-agent-a68b16946a6183383 in merge train
- 2026-11-13T19:02:57Z verified: the full suite is green on 4b1d8d0e3, which contains 4b1d8d0e3
- 2026-11-14T01:09:36Z land --merged: left active: no close fields on its brief (its builder's report had no CHANGELOG line)
- 2026-11-14T02:44:37Z done
- 2026-11-14T02:44:45Z committed 78cda80c3 (1 file)
- 2026-11-14T02:44:50Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a68b16946a6183383
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4286 [FEATURE M, done, 4 steps] FEATURE: sampo lane accept runs the lane's own affected check when its newest affected… — lesson: A recorded result is not a verdict: w…
- research T-4286-review: Verdict** — changes needed. [stale: plugin/agents/fm-builder.md, plugin/lib/sampo/train.py changed since it was written]
- T-4289 [FIX M, active, 4 steps] FIX: a merge train drops lane after lane for one test that is red without any of them.…
- decision 2026-11-03: SAMPO_X moves into FOREMAN_X when sampo.core loads and leaves the environment (SAMPO wins); FOREMAN_X is not copied back to SAMPO_X
- similar past tasks were M: consider --tier M
- the similar finished task took 4 steps
## Close fields
CHANGELOG: `sampo lane accept` runs the repo-shape run in the lane's check child and reuses a green result for the hold check (T-4563).
TITLE: PERF: move the repo-shape run into the lane's check child (T-4563)
LESSON: A stage that can refuse should run where its refusal is recorded, before the long part, not in the caller that blocks on it.
NUMBERS: none: the accept wait was not timed before or after; the behaviour is covered by tests, not measured.
DOCS: plugin/agents/fm-builder.md, docs/map/files-lib-4.md
## Measurements
none: the accept wait was not timed before or after; the behaviour is covered by tests, not measured.
## Lessons
- A stage that can refuse should run where its refusal is recorded, before the long part, not in the caller that blocks on it.
## Plan gaps
- failed first: step 1 failing tests in plugin/tests/test_accept_shape.py for the three behaviours, then move the run, reu…
## Files touched
- plugin/tests/test_accept_shape.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/lanes.py
- plugin/tests/test_lanes.py
- plugin/tests/test_macros.py
- plugin/tests/test_accept_check.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/train.py
- plugin/agents/fm-builder.md
- docs/map/files-lib-4.md
