---
id: T-4597
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-13T22:54:23Z
updated: 2026-11-14T02:53:36Z
builder_model: haiku
base: a5dcfc7d0611b64f795cee8e0c8e25b7ea1164d3
base_tree: 9053497bdd4c45af0ec2d990085616e78aa90989
predict_minutes: 45
predict_attempts: 1
plan0_at: 2026-11-13T23:09:09Z
plan0_scope: []
builder_returned: 2026-11-13T23:44:34Z
group: Smith task finish refusals
lane_stop: merged 2026-11-14T01:36:28Z
lane_verified: d5b7d5cc313c907a1fa10c48ecfaba4b15f48ec0
verified: strong
unproven: [docs]
---
# FIX: a Smith run with its work done and the keep check green ends blocked when fm task…
## Raw request
> FIX: a Smith run with its work done and the keep check green ends blocked when fm task finish refuses (three kinds seen on 2026-11-13: a missing Undo line, a capability miss, and now doc drift: held-out diag-dispatch-stalls, 'doc drift in a doc this task updated: FINDINGS.md: path tests/test_backoff.py::BusyButQuiet::test_…'). General rule wanted: any finish refusal in a Smith run goes back to the worker as a bounded fix round with the refusal's own text (it can mend a doc it wrote), and only a refusal that survives those rounds blocks, with the work kept. And the doc-drift check must not read a test id (path::Class::test) as a file path that is missing: the path part before the first :: is the file
## Interpretation
Reading 1 (chosen): two defects behind one held-out result (diag-dispatch-stalls, 2026-11-13: work done, keep check green, run ended blocked on 'doc drift in a doc this task updated: FINDINGS.md: path tests/test_backoff.py::Class::test'). (a) docs.py's drift check reads a test id written as path::Class::test as one file path and reports 'no such file' although the part before the first :: exists; the path of such a token is the part before the first ::, and a file that exists is proven. (b) In Smith, a sampo task finish refusal that is not one of the known kinds (GAP_FIELDS slots, the adversary lens, the Undo line, a capability miss) ends the run blocked. General rule: any finish refusal goes back to the worker as a fix round carrying the refusal's own text, at most FINISH_FIX_ROUNDS (2) rounds and within the clock, then finish is tried again; only a refusal that survives blocks, the work kept and the refusal named in the run's last line. Reading 2 (ruled out): downgrade every refusal to a note and close anyway; a close is evidence. Reading 3 (ruled out): only the doc-drift fix; the next unknown refusal kind dead-ends the same way (three kinds met in one day).
## Assumptions (confidence)
## Acceptance criteria
- [x] a doc that names tests/x.py::Class::test where tests/x.py exists has no drift finding (and one whose file is missing still has), and a Smith run whose finish is refused for a cause no existing slot answers gives the worker the refusal's text for at most 2 fix rounds, closes when the next finish passes, and otherwise ends blocked with the refusal named and the work kept — verify with `python3 plugin/tests/run.py test_finish_refusal_round`
## Non-goals
No close without finish's checks; no change to what finish refuses; no new judge call; no word lists deciding what a refusal means (its text goes to the worker whole).
## Approach (options → choice → why)
1) use what exists: Smith's fix-round loop for a red verify, the gap slots (T-2937) and the gate-gap note (smith.py near _gate_gap); add one bounded path after them for a refusal none of them answered: the refusal text (cut) is the round's prompt, the worker may edit only files the run changed or docs, then finish again. docs.py: split a path token at its first :: before the existence test. Measure: the two new tests red before; rerun diag-dispatch-stalls is not in a test (exam packs stay private). Likely outcome: runs whose work is done close or block with a named cause; fails if: a fix round breaks the keep check, in which case the existing keep guard refuses the done and the round counts as used. 2) teach Smith each refusal kind as its own slot. Likely outcome: precise prompts; fails if: a fourth kind appears (it did, three times today). 3) do less: doc-drift fix only. Likely outcome: this pack closes; fails if: any other refusal. Choice 1 (80%): the general round is small because the loop exists, and the refusal's own text is the best prompt.
## Risks and rollback
Risk: rounds spent on a refusal the worker cannot mend (a missing grant); bounded at 2 rounds and by the clock, and the run's end names the refusal. Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] read docs.py's path findings and Smith's close path (gap slots, _gate_gap, the fix-round loop); failing tests in plugin/tests/test_finish_refusal_round.py with a scripted model
2. [x] the path split in docs.py; the bounded refusal round in smith.py; event schema line; map note in a docs/map shard
## Resume here
## Docs impact
docs/map/files-lib-1.md
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_finish_refusal_round 2>&1 | tail -40` → ✗ exit 1 · Ran 8 tests in 35.3s (2 jobs, 8 at a time; slowest: FinishRefusal 16s, TestIdPath 0s; cpu 11.5 s) / FAILED (2 classes: test_finish_refusal_round.FinishRefusal, test_finish_refusal_round.TestIdPath) [ran] [tree af91655e703c] [world c30dcdb9a4] (2026-11-13T23:11:50Z)
- (ac 1) `python3 plugin/tests/run.py test_finish_refusal_round 2>&1 | tail -40` → ✗ exit 1 · Ran 8 tests in 18.6s (5 jobs, 8 at a time; slowest: FinishRefusal.test_a_refusal_that_survives_two_rounds_blocks_with_the_refusal_named_and_the_work_kept 6s, FinishRefusal.test_the_close_notes_are_not_asked_again_for_each_finish 6s, FinishRefusal.test_a_second_round_gets_the_refusal_again_and_a_later_finish_can_close 5s; cpu 15.6 s; waited 22 s for a slot) / FAILED (1 classes: test_finish_refusal_round.FinishRefusal.test_the_refusal_text_goes_to_the_worker_and_the_next_finish_closes) [ran] [tree 8a10c7eec6d7] [world c30dcdb9a4] (2026-11-13T23:12:42Z)
- (ac 1) `python3 plugin/tests/run.py test_finish_refusal_round 2>&1 | tail -15` → exit 0 · Ran 4 tests in 17.5s (4 jobs, 8 at a time; slowest: FinishRefusal.test_a_second_round_gets_the_refusal_again_and_a_later_finish_can_close 6s, FinishRefusal.test_a_refusal_that_survives_two_rounds_blocks_with_the_refusal_named_and_the_work_kept 6s, FinishRefusal.test_the_close_notes_are_not_asked_again_for_each_finish 5s; cpu 15.0 s; waited 11 s for a slot); 4 more green in the cache / OK [ran] [tree d69d00010f83] [world c30dcdb9a4] (2026-11-13T23:13:03Z)
- (step 2) `python3 plugin/tests/run.py test_finish_refusal_round 2>&1 | tail -15` → exit 0 · Ran 4 tests in 17.5s (4 jobs, 8 at a time; slowest: FinishRefusal.test_a_second_round_gets_the_refusal_again_and_a_later_finish_can_close 6s, FinishRefusal.test_a_refusal_that_survives_two_rounds_blocks_with_the_refusal_named_and_the_work_kept 6s, FinishRefusal.test_the_close_notes_are_not_asked_again_for_each_finish 5s; cpu 15.0 s; waited 11 s for a slot); 4 more green in the cache / OK [ran] [tree d69d00010f83] [world c30dcdb9a4] (2026-11-13T23:13:03Z)
- (step 1) `python3 plugin/tests/run.py test_finish_refusal_round -k test_a_test_id` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 8 at a time; slowest: TestIdPath 0s; cpu 0.8 s) / OK [ran] [tree b8ff377b88e8] [world c30dcdb9a4] (2026-11-13T23:13:42Z)
- (step 2) `python3 plugin/tests/run.py test_finish_refusal_round` → exit 0 · Ran 8 tests in 16.7s (5 jobs, 8 at a time; slowest: FinishRefusal.test_a_refusal_that_survives_two_rounds_blocks_with_the_refusal_named_and_the_work_kept 5s, FinishRefusal.test_a_second_round_gets_the_refusal_again_and_a_later_finish_can_close 5s, FinishRefusal.test_the_refusal_text_goes_to_the_worker_and_the_next_finish_closes 5s; cpu 14.8 s; waited 16 s for a slot) / OK [ran] [tree b8ff377b88e8] [world c30dcdb9a4] (2026-11-13T23:14:02Z)
- (audit intent) `read _finish's loop, _refusal_round and tidy.path_part at the lane tip against the held-out run blocked on doc drift` → pass: any finish refusal gets the worker its own text for at most 2 rounds within the clock, then blocks named with the work kept; a test id is read as its file [tree 6b9bcd16144a] (2026-11-14T00:08:37Z)
- (audit edge) `walked: no model and no worker, clock short, a refusal that survives, close notes asked twice, a token starting with ::, a capability miss a verify invokes` → pass: blocks at once or after 2 rounds; notes cached; the detour test scripts the two rounds and still ends blocked [tree 6b9bcd16144a] (2026-11-14T00:08:38Z)
- (audit adversary) `merged trunk 40e93210c, resolved three smith.py conflicts by hand (schema line, both helpers kept, detours set aside before the loop); ran test_finish_refusal_round test_smith_tool_detour test_proof_red_on_unfixed test_docs test_plan_clock test_plan_field_fallback` → pass: OK after the detour test's script was extended [tree 6b9bcd16144a] (2026-11-14T00:08:39Z)
- (audit adversary) `merged the trunk again (29 close commits, clean) after the hand-resolved merge; test_finish_refusal_round test_smith_tool_detour test_proof_red_on_unfixed test_docs test_plan_clock test_plan_field_fallback` → pass: OK [tree 9053497bdd4c] (2026-11-14T01:11:12Z)
- `python3 plugin/tests/run.py test_finish_refusal_round` → ✗ exit 1 · Ran 8 tests in 6.7s (5 jobs, 8 at a time; slowest: FinishRefusal.test_the_close_notes_are_not_asked_again_for_each_finish 3s, FinishRefusal.test_a_sec … .test_the_close_notes_are_not_asked_again_for_each_finish, test_finish_refusal_round.FinishRefusal.test_a_second_round_gets_the_refusal_again_and_a_later_finish_can_close, test_finish_refusal_round.FinishRefusal.test_a_refusal_that_survives_two_rounds_blocks_with_the_refusal_named_and_the_work_kept, test_finish_refusal_round.FinishRefusal.test_the_refusal_text_goes_to_the_worker_and_the_next_finish_closes, test_finish_refusal_round.TestIdPath) (start tree + this task's tests) [ran] [tree c1a93f29c75c] [world c30dcdb9a4] (2026-11-14T01:12:17Z)
- `python3 plugin/tests/run.py test_finish_refusal_round` → exit 0 · Ran 0 tests in 1.7s (0 jobs, 8 at a time; slowest: ; cpu 1.5 s); 8 more green in the cache / OK [ran] [tree c1a93f29c75c] [world c30dcdb9a4] (2026-11-14T01:12:17Z)
- (audit intent) `read _finish's loop, _refusal_round and tidy.path_part on the trunk at 04f8bf347 against the held-out run blocked on doc drift` → pass: any finish refusal gets the worker its own text for at most 2 rounds within the clock, then blocks named with the work kept; a test id is read as its file [tree f8f9f147401d] (2026-11-14T02:13:15Z)
- (ac 1) `python3 plugin/tests/run.py test_finish_refusal_round` → exit 0 · Ran 0 tests in 4.2s (0 jobs, 8 at a time; slowest: ; cpu 2.2 s); 8 more green in the cache / OK [ran] [tree b9be9ddcf017] [world c30dcdb9a4] (2026-11-14T02:52:42Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b35119e6c)` → as recorded before the merge, after lane tip b35119e6c [tree b9be9ddcf017] (2026-11-14T02:52:42Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b35119e6c)` → as recorded before the merge, after lane tip b35119e6c [tree b9be9ddcf017] (2026-11-14T02:52:42Z)
## Log
- 2026-11-13T22:54:23Z created
- 2026-11-13T23:06:43Z planned: it has criteria and steps
- 2026-11-13T23:06:46Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4597.builder.md
- 2026-11-13T23:09:09Z focused
- 2026-11-13T23:09:09Z predicted from its closes: 45 min, 1 attempt(s)
- 2026-11-13T23:44:35Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-14T01:36:28Z merged worktree-agent-af45baeb240195c03 in merge train
- 2026-11-14T01:36:35Z land: close refused: T-4597 not finished, nothing ran:; audit missing: --lens 'intent: <result>'; its lane is kept @ a5b541b24c54 b35119e6c 7ce9d49ea61d
- 2026-11-14T01:56:04Z verified: the full suite is green on 04f8bf347, which contains d5b7d5cc3
- 2026-11-14T02:53:21Z done
- 2026-11-14T02:53:31Z committed 8b2baad07 (1 file)
- 2026-11-14T02:53:36Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-af45baeb240195c03
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4593 [FIX M, active, 2 steps] FIX: a Smith run that did its work ends blocked at the close because fm task finish…
- T-4295 [FEATURE M, done, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm… — lesson: A step that follows an already-file…
- T-4357 [FIX M, done, 4 steps] Sampo code on local models: loops are still the top failure class after the… — lesson: Before a count drives a plan, open the raw records b…
- decision 2026-11-01: [costly] [cites: user steer 2026-11-01: cross-cutting review, gap map redraw, lean substance, proof before presentation, sealed prediction and blind…
- similar finished tasks took 3–4 steps
## Close fields
CHANGELOG: A Smith run whose work is done no longer ends blocked at the first sampo task finish refusal: the refusal's own text goes to the worker for at most 2 fix rounds and finish is tried again, and the docs drift check reads a test id path::Class::test as the file before the first :: (T-4597).
TITLE: Finish refusals get bounded worker fix rounds; docs drift reads test ids as their file (T-4597)
LESSON: A close that can refuse for kinds not yet seen should hand the refusal's own text to the worker for a bounded round instead of teaching the harness each kind, and a checker that reads a compound token must split it before testing existence.
NUMBERS: none: behaviour fix; the 8 new tests were red before and green after.
DOCS: docs/map/files-lib-1.md
WHY-NOT-CAUGHT: none: no test scripted a finish refusal outside the known kinds, and the docs drift tests used plain file paths, never a test id.
## Measurements
none: behaviour fix; the 8 new tests were red before and green after.
## Why not caught
none: no test scripted a finish refusal outside the known kinds, and the docs drift tests used plain file paths, never a test id.
## Lessons
- A close that can refuse for kinds not yet seen should hand the refusal's own text to the worker for a bounded round instead of teaching the harness each kind, and a checker that reads a compound token must split it before testing existence.
## Files touched
- plugin/tests/test_finish_refusal_round.py
- plugin/lib/sampo/tidy.py
- plugin/lib/sampo/docs.py
- plugin/lib/sampo/smith.py
- docs/map/files-lib-1.md
- docs/map/files-lib-3.md
- docs/map/files-lib-4.md
- docs/map/ops-3.md
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/miss.py
- plugin/lib/sampo/train.py
- plugin/tests/test_code.py
- plugin/tests/test_land_merged.py
- plugin/tests/test_perf_measure_first.py
- plugin/tests/test_plan_field_fallback.py
- plugin/tests/test_proof_red_on_unfixed.py
- plugin/tests/test_smith_small.py
- plugin/tests/test_smith_tool_detour.py
