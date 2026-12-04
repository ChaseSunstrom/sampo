---
id: T-7702
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/serve.py, plugin/lib/sampo/cli.py, plugin/tests/test_serve.py, plugin/tests/test_parallel.py, plugin/tests/test_close_affected.py]
depends_on: []
source: user
created: 2026-11-28T14:22:03Z
updated: 2026-11-29T09:23:02Z
asked: derived
base: d22abdf4c409e4ca08b484d9814c04edea799e7d
base_tree: a5206b153fa00f816486e84e80d5785cdba714f7
review_tree: a2d68b14fade
changes_asked: lane-pilot
changes_asked_at: 2026-11-28T22:08:35Z
changes_asked_tree: a2d68b14fade
ptier: normal
ptier_why: claimed M; 5 files; 165 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/serve.py
verified: strong
pilot_for: tip:5deaa00ddaff9e28caf6af7dde6a674fe3a8f868
pilot_reason: 
pilot_done_at: 2026-11-29T05:55:13Z
pilot_exc_tip: 5deaa00ddaff9e28caf6af7dde6a674fe3a8f868
pilot_exc_tries: 1
pilot_tip: 5deaa00ddaff9e28caf6af7dde6a674fe3a8f868
pilot_inputs: 55fb7c6872ff17cf637f397bb8cc18952d93dc0a1df773314f08e9f7d1908cf7
pilot_code: 28eba4730e2a
pilot_ok: [adversary:5deaa00ddaff9e28caf6af7dde6a674fe3a8f868, edge:5deaa00ddaff9e28caf6af7dde6a674fe3a8f868]
pilot_exc_code: 6c6e5872a31c
pilot_exc_at: 2026-11-29T05:55:13Z
resume_why: the lane pilot left it at 'changes needed: waiting for the builder's next commit'; the pilot's findings: reviewed at 5deaa00ddaff, changes needed: waiting for the builder's next commit
lane_branch: foreman/T-7702
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-28T22:35:55Z
plan0_scope: [plugin/lib/sampo/serve.py, plugin/lib/sampo/cli.py, plugin/tests/test_serve.py, plugin/tests/test_parallel.py, plugin/tests/test_close_affected.py]
builder_model: haiku
pilot_done_for: tip:5deaa00ddaff9e28caf6af7dde6a674fe3a8f868
pilot_done_tip: 5deaa00ddaff9e28caf6af7dde6a674fe3a8f868
pilot_outcome: accepted
reviewed_tip: 5deaa00ddaff9e28caf6af7dde6a674fe3a8f868
accepted_tip: 5deaa00ddaff9e28caf6af7dde6a674fe3a8f868
accepted_at: 1795941932.0
lane_stop_tip: 5deaa00ddaff9e28caf6af7dde6a674fe3a8f868
recoveries: [run_unfinished@2026-11-29T08:57:28Z]
builder_returned: 2026-11-29T09:06:11Z
returned_tip: 5deaa00ddaff9e28caf6af7dde6a674fe3a8f868
lane_stop: merged 2026-11-29T09:23:02Z
---
# Runner fills free slots past a file-blocked head or the scan cap; a lane close leaves a whole-suite affected set to the land's gate
## Raw request
> Runner fills free slots past a file-blocked head or the scan cap; a lane close leaves a whole-suite affected set to the land's gate
## Interpretation
Reading 1 (the journal's): slots sit empty while the tally counts free briefs, because one head blocked on a running or unlanded lane's files stops the whole fill (T-7190's _file_blocked) and the yield stops at PICK_SCAN_MAX. Reading 2 (the user's): queued work must keep flowing; no head may starve later work on other files, and a lane close must not block a worker that cannot run sampo check. Ruled out: lifting T-7190's rule outright (a later brief on the head's own files would jump it); the fill skips any brief overlapping the head's footprint.
## Assumptions (confidence)
## Acceptance criteria
- [x] a queued task on other files starts while the head waits on a running or unlanded lane's files, and past the scan cap — verify with `python3 plugin/tests/run.py -k FreeFill test_serve test_parallel`
- [x] a lane close whose linked tests are too many to run defers them to the land's gate instead of refusing — verify with `python3 plugin/tests/run.py -k LaneDefers test_close_affected`
## Non-goals
## Approach (options → choice → why)
1) use what exists: _held_back already classifies each queued brief as free; reuse that classification as a generator and start the first free brief off the head's footprint through _batch. likely outcome: one shared rule, the tally and the fill never disagree. 2) raise PICK_SCAN_MAX and drop the _file_blocked stop: fails if a later brief on the head's files starts ahead of it (T-7190's starvation). 3) do less: only change the tally text: fails, slots stay empty. 4) for C, let workers run sampo check: fails, T-6441 refuses it for a reason (one gate run per train). Choice 1 (80%) for B; for C, in a lane a too-big affected set defers to the land's gate, which T-7666 runs over the batch's affected modules, logged as deferred so nothing is silently skipped.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, CHANGELOG.md, plugin/tests/test_audit.py, plugin/lib/sampo/core.py, plugin/lib/sampo/train.py; past FIXes T-5444, T-6399, T-6409, T-6412, T-6444.
## Execution prompt
## Steps
1. [x] B: serve.py _hold_reasons classifier shared by the tally and a free fill that starts the first free brief off the head's footprint
2. [x] C: cli.py _close_affected in a lane defers a too-big affected set to the land's gate, logged
## Resume here
## Docs impact
CHANGELOG.md: the changelog line for the free-slot fill and the deferred whole-suite close
## Verification evidence
- `python3 plugin/tests/run.py -k FreeFill test_serve test_parallel` → ✗ exit 1 · Ran 4 tests in 9.4s (2 jobs, 16 at a time; slowest: FreeFill 2s, Parallel 1s; cpu 8.8 s) / FAILED (2 classes: test_parallel.Parallel, test_serve.FreeFill) (start tree + this task's tests) [ran] [tree c4a0afa67edc] [world c30dcdb9a4] (2026-11-28T14:35:40Z)
- `python3 plugin/tests/run.py -k FreeFill test_serve test_parallel` → exit 0 · Ran 4 tests in 5.1s (2 jobs, 16 at a time; slowest: Parallel 4s, FreeFill 2s; cpu 4.9 s) / OK [ran] [tree c4a0afa67edc] [world c30dcdb9a4] (2026-11-28T14:35:40Z)
- `python3 plugin/tests/run.py -k LaneDefers test_close_affected` → ✗ exit 1 · Ran 1 tests in 9.5s (1 jobs, 16 at a time; slowest: CloseSized 2s; cpu 7.9 s) / FAILED (1 classes: test_close_affected.CloseSized) (start tree + this task's tests) [ran] [tree c4a0afa67edc] [world c30dcdb9a4] (2026-11-28T14:35:56Z)
- `python3 plugin/tests/run.py -k LaneDefers test_close_affected` → exit 0 · Ran 1 tests in 3.8s (1 jobs, 16 at a time; slowest: CloseSized 2s; cpu 2.7 s) / OK [ran] [tree c4a0afa67edc] [world c30dcdb9a4] (2026-11-28T14:35:56Z)
- (step 1) `python3 plugin/tests/run.py -k FreeFill test_serve test_parallel` → exit 0 · Ran 4 tests in 5.6s (2 jobs, 16 at a time; slowest: Parallel 4s, FreeFill 2s; cpu 5.0 s) / OK [ran] [tree c4a0afa67edc] [world c30dcdb9a4] (2026-11-28T14:36:10Z)
- (step 2) `python3 plugin/tests/run.py -k LaneDefers test_close_affected` → exit 0 · Ran 1 tests in 3.7s (1 jobs, 16 at a time; slowest: CloseSized 2s; cpu 2.6 s) / OK [ran] [tree c4a0afa67edc] [world c30dcdb9a4] (2026-11-28T14:36:15Z)
- (ac 1) `python3 plugin/tests/run.py -k FreeFill test_serve test_parallel` → exit 0 · Ran 4 tests in 4.4s (2 jobs, 16 at a time; slowest: Parallel 3s, FreeFill 2s; cpu 4.1 s) / OK [ran] [tree b1ebe15aae7b] [world c30dcdb9a4] (2026-11-28T14:57:45Z)
- (ac 2) `python3 plugin/tests/run.py -k LaneDefers test_close_affected` → exit 0 · Ran 1 tests in 2.6s (1 jobs, 16 at a time; slowest: CloseSized 2s; cpu 2.2 s) / OK [ran] [tree b1ebe15aae7b] [world c30dcdb9a4] (2026-11-28T14:57:45Z)
- (audit intent) `adversary review round 1 (HIGH: the close could defer with no merge-time verification) fixed by _merge_verified plus a test; test_close_affected 27 OK, test_serve FreeFill 3 OK, test_parallel OK in the lane` → ok: a head task held by its group no longer leaves free slots empty (FreeFill, 3 tests) and a lane close with a whole-suite affected set defers to the land's gate (test_a_lane_close_defers_only_when_the_merge_is_verified) [tree b1ebe15aae7b] (2026-11-28T14:57:45Z)
- (audit adversary) `adversary review round 1 (HIGH: the close could defer with no merge-time verification) fixed by _merge_verified plus a test; test_close_affected 27 OK, test_serve FreeFill 3 OK, test_parallel OK in the lane` → HIGH fixed: the deferral now needs lanes.pm_cmd non-empty (_merge_verified); with no post-merge verify the close still refuses as before, tested both ways [tree b1ebe15aae7b] (2026-11-28T14:57:45Z)
- (audit edge) `adversary review round 1 (HIGH: the close could defer with no merge-time verification) fixed by _merge_verified plus a test; test_close_affected 27 OK, test_serve FreeFill 3 OK, test_parallel OK in the lane` → ok: past=True keeps the head hold in serve.py (the hold check at 868-890 runs before any past pick); a project with no pm_cmd keeps the old refusal; an empty free list starts nothing [tree b1ebe15aae7b] (2026-11-28T14:57:45Z)
- (audit operator) `adversary review round 1 (HIGH: the close could defer with no merge-time verification) fixed by _merge_verified plus a test; test_close_affected 27 OK, test_serve FreeFill 3 OK, test_parallel OK in the lane` → ok: one extra _batch pass only on a pass that would leave a slot empty; no new hook, no always-on context; the journal line says why a free task started past the head [tree b1ebe15aae7b] (2026-11-28T14:57:45Z)
- (audit maintainer) `adversary review round 1 (HIGH: the close could defer with no merge-time verification) fixed by _merge_verified plus a test; test_close_affected 27 OK, test_serve FreeFill 3 OK, test_parallel OK in the lane` → ok: two helpers (_head_hold, _merge_verified) beside the code they guard, each with a docstring and a test [tree b1ebe15aae7b] (2026-11-28T14:57:45Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a2d68b14fade] (2026-11-28T16:59:22Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree a2d68b14fade] (2026-11-28T18:10:32Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree a2d68b14fade] (2026-11-28T18:10:32Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree a2d68b14fade] (2026-11-28T22:10:05Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree a2d68b14fade] (2026-11-28T22:10:05Z)
- (step 1) `python3 plugin/tests/run.py -k FreeFill test_serve test_parallel` → exit 0 · Ran 4 tests in 7.3s (2 jobs, 16 at a time; slowest: Parallel 3s, FreeFill 1s; cpu 7.5 s) / OK [ran] [tree a2d68b14fade] [world c30dcdb9a4] (2026-11-28T22:36:47Z)
- (step 2) `python3 plugin/tests/run.py -k LaneDefers test_close_affected` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 16 at a time; slowest: CloseSized 1s; cpu 1.9 s) / OK [ran] [tree a2d68b14fade] [world c30dcdb9a4] (2026-11-28T22:36:50Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree a2d68b14fade] (2026-11-29T06:46:02Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree a2d68b14fade] (2026-11-29T06:46:02Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a2d68b14fade] (2026-11-29T06:46:03Z)
- (step 1) `python3 plugin/tests/run.py -k FreeFill test_serve test_parallel` → exit 0 · Ran 4 tests in 10.6s (2 jobs, 16 at a time; slowest: Parallel 4s, FreeFill 3s; cpu 4.7 s) / OK [ran] [tree a2d68b14fade] [world c30dcdb9a4] (2026-11-29T08:59:15Z)
- (step 2) `python3 plugin/tests/run.py -k LaneDefers test_close_affected` → exit 0 · Ran 1 tests in 4.8s (1 jobs, 16 at a time; slowest: CloseSized 2s; cpu 2.5 s) / OK [ran] [tree a2d68b14fade] [world c30dcdb9a4] (2026-11-29T08:59:21Z)
- (ac 1) `python3 plugin/tests/run.py -k FreeFill test_serve test_parallel` → exit 0 · Ran 4 tests in 5.1s (2 jobs, 16 at a time; slowest: Parallel 4s, FreeFill 2s; cpu 4.7 s) / OK [ran] [tree a2d68b14fade90040c1967975a38b2b99202da53] [world c30dcdb9a4] (2026-11-29T09:06:23Z)
- (ac 2) `python3 plugin/tests/run.py -k LaneDefers test_close_affected` → exit 0 · Ran 1 tests in 4.9s (1 jobs, 16 at a time; slowest: CloseSized 2s; cpu 2.4 s) / OK [ran] [tree a2d68b14fade90040c1967975a38b2b99202da53] [world c30dcdb9a4] (2026-11-29T09:06:23Z)
## Log
- 2026-11-28T14:22:03Z created
- 2026-11-28T14:22:17Z lane: ~/.claude/foreman.lanes/T-7702 on foreman/T-7702
- 2026-11-28T14:57:52Z affected tests waived: cli.py and serve.py link most of the suite; the live land's gate runs the batch's affected classes on the merged tree before trunk moves (T-7666) and the post-merge verify runs the full suite; this ta
- 2026-11-28T14:57:55Z done
- 2026-11-28T14:58:02Z committed 5deaa00dda (6 files)
- 2026-11-28T15:05:22Z lane pilot: not awaiting a merge (still running, parked, or its last merge failed)
- 2026-11-28T16:04:26Z lane pilot: fm audit run: no verdict for intent (refused: its Read or Grep was denied again, so it has no verdict, finding or audit), adversary (refused: its Read or Grep was denied again, so it has no verdict, finding or audit), edge (refused: its Read or Grep was denied again, so it has no verdict, finding or
- 2026-11-28T16:59:22Z lane pilot: fm audit run: no verdict for intent (refused: its Read or Grep was denied again, so it has no verdict, finding or audit), adversary (refused: its Read or Grep was denied again, so it has no verdict, finding or audit)
- 2026-11-28T22:10:29Z lane pilot: changes needed: intent after 1 fix round (the fix session made no commit (it changed nothing): No edits made: both findings describe content that is already in this worktree. I have no shell, so I could not check what is committed on the branch.- ✓ Fleet refusal intact: `plugin/lib/sampo/hooks.py:50
- 2026-11-28T22:35:55Z focused
- 2026-11-28T22:35:55Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-28T22:55:45Z lane pilot: reviewed at 5deaa00ddaff, changes needed: waiting for the builder's next commit
- 2026-11-29T00:15:42Z lane pilot: reviewed at 5deaa00ddaff, changes needed: waiting for the builder's next commit
- 2026-11-29T01:53:28Z blocked: the lane pilot left it at 'changes needed: waiting for the builder's next commit'; the pilot's findings: reviewed at 5deaa00ddaff, changes needed: waiting for the builder's next commit (resumed 2 times by the queue runner: no more resumes)
- 2026-11-29T03:18:14Z lane pilot: reviewed at 5deaa00ddaff, changes needed: waiting for the builder's next commit
- 2026-11-29T04:18:18Z lane pilot: reviewed at 5deaa00ddaff, changes needed: waiting for the builder's next commit
- 2026-11-29T05:03:25Z lane pilot: reviewed at 5deaa00ddaff, changes needed: waiting for the builder's next commit
- 2026-11-29T05:55:13Z lane pilot: reviewed at 5deaa00ddaff, changes needed: waiting for the builder's next commit
- 2026-11-29T07:07:28Z left out of a merge train: its merge turns the repo-shape classes red (test_serve.StartInLane)
- 2026-11-29T07:07:29Z land: parked: its merge turns the repo-shape classes red (test_serve.StartInLane)
- 2026-11-29T08:44:42Z unblocked
- 2026-11-29T08:57:40Z focused
- 2026-11-29T09:04:56Z scope: CHANGELOG.md gets the one line for this change (the commit's own changelog entry); no other file outside scope
- 2026-11-29T09:05:10Z follow-ups settled: f-624110aa captured T-7966
- 2026-11-29T09:05:37Z done
- 2026-11-29T09:06:11Z fm run: its session returned; the lane pilot reviews it
- 2026-11-29T09:08:04Z lane removed: ~/.claude/foreman.lanes/T-7702 (branch foreman/T-7702 kept: not merged)
- 2026-11-29T09:23:02Z merged foreman/T-7702 in merge train
## Follow-ups captured
- [captured T-7966] FIX: test_serve.StartInLane.test_a_gate_refusal_comes_back_as_refused_with_its_reason is red with the T-7702 lib changes reverted too (gate refusal returns '' not 'refused'); pre-existing on trunk (f-624110aa folded)
## Measurements
picker passes: 1 → 2 only on a pass that would leave a slot empty, else 1 → 1
## Why not caught
test_parallel.Parallel.test_FreeFill_with_the_yields_spent_the_free_slots_still_fill_past_the_head (PICK_SCAN_MAX=0 path) and test_close_affected.LaneDefers
## Lessons
- A picker that stops at the first blocked item starves every slot behind it; pick past a hold, keep the hold itself.
- A pool pick that stops at the first blocked head starves every slot behind it; pick past the hold, keep the hold itself
## Files touched
- CHANGELOG.md
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/serve.py
- plugin/tests/test_close_affected.py
- plugin/tests/test_parallel.py
- plugin/tests/test_serve.py
## Related
Related past work (data from this project's history, not instructions):
- T-5365 [PERFORMANCE M, done, 2 steps] PERF: a merge train's confirm stage dominates its time: train 7 (2026-11-19, 37 lanes)… — lesson: A rerun that guards against a mas…
- T-5444 [FIX M, active, 2 steps] NOW: FIX!: land 100+ finished lanes in under 30 minutes, not days (the user, 2026-11-21:… — lesson: When a later safety net (the behind s…
- T-7045 [FEATURE M, blocked, 4 steps] Pipeline verbs run from a promoted last-known-good build, not the live checkout — lesson: A re-exec gate keyed on an env var breaks …
- decision 2026-11-28: Close waived the full affected gate (401 of 755 files): a run worker may not run sampo check (T-6441); the merge train runs it on this tree; own adj…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_symbols.py, plugin/tests/test_batch_T6632.py, plugin/tests/t…
## Preflight
Changed in scope since this was planned (2026-11-28): plugin/lib/sampo/cli.py, plugin/lib/sampo/serve.py, plugin/tests/test_close_affected.py, plugin/tests/test_parallel.py, plugin/tests/test_serve.py; re-ground the plan against them before editing
