---
id: T-4668
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-14T17:22:39Z
updated: 2026-11-15T08:47:25Z
builder_model: haiku
base: cf3688b60525bb00c4bed6f73ed894a3bdeaab18
base_tree: 1b85d8da7087d08b6ee23c1ca47361cc115fcc06
predict_minutes: 34
predict_attempts: 1
plan0_at: 2026-11-14T17:33:31Z
plan0_scope: []
builder_returned: 2026-11-14T17:41:57Z
lane_stop: merged 2026-11-14T19:37:38Z
lane_verified: bae39d072c6c5558ccf2d8597794d1e54ba0ae44
verified: strong
---
# The Stop hook's drive block runs before the concern hold, so any open task silences the…
## Raw request
> The Stop hook's drive block runs before the concern hold, so any open task silences the hold for a message whose concern has no task, proof or answer (noticed by T-4663's builder): order the hold first or let the drive's continuation carry it; test with one open task and one unanswered concern
## Interpretation
Reading 1 (chosen): in the Stop hook (plugin/lib/sampo/hooks.py; find the concern hold with grep for concerns.hold and the drive's continuation block before it) the drive block returns first whenever any task is open, so a message from the user whose concern has no task, proof or answer is never held: the session continues its queue and the user's words wait. First prove it: a fixture project with the drive on, one open planned task and one concern from this turn with no task; the Stop hook's output must name the concern. If the test is green on the start tree the builder's note was wrong: say so, add the test as a pin and change nothing else. If red: the continuation the drive issues must carry the hold's text first (one continuation, not two), so the drive never silences it. Reading 2 (ruled out): move the hold before the drive and return; then the drive's own continuation is lost for that turn. Reading 3 (ruled out): hold on every open concern; the hold is for this turn's message only (its cost bound in test_concerns_hold must stay).
## Assumptions (confidence)
## Acceptance criteria
- [x] with the drive on and an open task, a message whose concern has no task, proof or answer is still held once, inside the drive's continuation — verify with `python3 plugin/tests/run.py test_concerns_hold`
## Non-goals
No change to what counts as a concern or to the hold's once-per-message rule; no model on the hook path; the rules file is not touched.
## Approach (options → choice → why)
1) use what exists: the hold's text builder and the drive's continuation text in hooks.py, test_concerns_hold.py's fixtures and its cost test. Measure: the new test red then green; test_concerns_hold, test_hooks and test_drive (if it exists) green. Likely outcome: about 15 lines; fails if: the two blocks build incompatible outputs (then call the hold first and prepend its lines to the drive's reason). 2) reorder the two blocks. Likely outcome: 2 lines moved; fails if: the drive's continuation is dropped on held turns. 3) do less: the pin test only. Likely outcome: the fault is documented; fails if: it stays. Choice 1 (85%).
## Risks and rollback
Risk: a longer continuation text on held turns. Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] the failing test in plugin/tests/test_concerns_hold.py (or the pin, if green); the hold carried by the drive's continuation; test_hooks green
## Resume here
## Docs impact
none: the docs map line for fmconcerns is at 1950 of 2000 characters and its claim stays true.
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_concerns_hold -k WithTask` → ✗ exit 1 · Ran 1 tests in 9.3s (1 jobs, 8 at a time; slowest: WithTask 2s; cpu 3.6 s) / FAILED (1 classes: test_concerns_hold.WithTask) [ran] [tree 0819d2ff383b] [world c30dcdb9a4] (2026-11-14T17:34:21Z)
- (step 1) `python3 plugin/tests/run.py test_concerns_hold` → exit 0 · Ran 17 tests in 27.8s (5 jobs, 8 at a time; slowest: Hold 3s, Release 2s, Reopen 2s; cpu 11.0 s; waited 14 s of 28 s wall for a slot (52%), 51 s summed over jobs) / OK [ran] [tree b7c5e6646ce7] [world c30dcdb9a4] (2026-11-14T17:34:57Z)
- (step 1) `python3 plugin/tests/run.py test_hooks` → exit 0 · Ran 315 tests in 85.6s (240 jobs, 8 at a time; slowest: NoTaskGateMulti.test_at_stop_the_requests_with_evidence_close_when_every_python_start_takes_0_4_s 10s, SessionStart.test_budget_holds_with_large_queue 9s, PreToolUse.test_a_broken_core_library_keeps_grants_visible_and_protection_on 7s; cpu 160.6 s; waited 70 s of 86 s wall for a slot (81%), 242 s summed over jobs); 19 more green in the cache / OK [ran] [tree b7c5e6646ce7] [world c30dcdb9a4] (2026-11-14T17:36:26Z)
- (step 1) `python3 plugin/tests/run.py test_concerns_hold` → exit 0 · Ran 15 tests in 23.2s (4 jobs, 8 at a time; slowest: Hold 4s, Release 3s, Reopen 2s; cpu 10.9 s; waited 7 s of 23 s wall for a slot (31%), 22 s summed over jobs); 2 more green in the cache / OK [ran] [tree 5254411e2eb3] [world c30dcdb9a4] (2026-11-14T17:39:04Z)
- (step 1) `python3 plugin/tests/run.py test_hooks` → exit 0 · Ran 302 tests in 75.3s (242 jobs, 8 at a time; slowest: NoTaskGateMulti.test_at_stop_the_requests_with_evidence_close_when_every_python_start_takes_0_4_s 11s, SessionStart.test_budget_holds_with_large_queue 8s, NoTaskGateClose.test_at_stop_the_requests_with_evidence_close_together 7s; cpu 163.6 s; waited 56 s of 75 s wall for a slot (75%), 131 s summed over jobs); 23 more green in the cache / OK [ran] [tree 5254411e2eb3] [world c30dcdb9a4] (2026-11-14T17:40:23Z)
- (audit self) `two-line change in hooks.stop read from the main checkout: the concern hold now runs whenever no nudge is set, and its text leads the drive's line in one reason` → pass: the new WithTask test was red on the start tree, green after; test_concerns_hold and test_hooks green in the lane [tree ba2c89e33e76] (2026-11-14T17:43:04Z)
- (audit intent) `asked: prove the fault first, then let the drive's continuation carry the hold once` → pass: fault proved (the Stop output held only the drive line); one continuation, hold first, not repeated at the next Stop [tree ba2c89e33e76] (2026-11-14T17:43:04Z)
- (audit edge) `hold raises (logged, drive line stands), drive off (unchanged), second Stop (no repeat), a held stop is now multi-line` → pass [tree ba2c89e33e76] (2026-11-14T17:43:05Z)
- `python3 plugin/tests/run.py test_concerns_hold -k WithTask` → ✗ exit 1 · Ran 1 tests in 8.6s (1 jobs, 8 at a time; slowest: WithTask 1s; cpu 4.3 s) / FAILED (1 classes: test_concerns_hold.WithTask) (start tree + this task's tests) [ran] [tree f41398fb4e1f] [world c30dcdb9a4] (2026-11-14T19:50:46Z)
- `python3 plugin/tests/run.py test_concerns_hold -k WithTask` → exit 0 · Ran 1 tests in 3.4s (1 jobs, 8 at a time; slowest: WithTask 1s; cpu 1.2 s) / OK [ran] [tree f41398fb4e1f] [world c30dcdb9a4] (2026-11-14T19:50:46Z)
- (ac 1) `python3 plugin/tests/run.py test_concerns_hold` → exit 0 · Ran 0 tests in 5.1s (0 jobs, 8 at a time; slowest: ; cpu 3.4 s); 19 more green in the cache / OK [ran] [tree 1c8b71be7c31] [world c30dcdb9a4] (2026-11-14T20:24:31Z)
- (audit intent) `merged in train l; two-line change in hooks.stop read before the train; the WithTask test proved red on the start tree and green now (sampo task prove)` → the hold rides first in the drive's continuation, once [tree 1c8b71be7c31] (2026-11-14T20:24:31Z)
- (audit edge) `merged in train l; two-line change in hooks.stop read before the train; the WithTask test proved red on the start tree and green now (sampo task prove)` → a raising hold leaves the drive line alone; no repeat at the next Stop; drive off unchanged [tree 1c8b71be7c31] (2026-11-14T20:24:31Z)
- (audit self) `merged in train l; two-line change in hooks.stop read before the train; the WithTask test proved red on the start tree and green now (sampo task prove)` → no findings [tree 1c8b71be7c31] (2026-11-14T20:24:31Z)
## Log
- 2026-11-14T17:22:39Z created
- 2026-11-14T17:33:15Z planned: it has criteria and steps
- 2026-11-14T17:33:16Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4668.builder.md
- 2026-11-14T17:33:31Z focused
- 2026-11-14T17:33:31Z predicted from its closes: 34 min, 1 attempt(s)
- 2026-11-14T17:33:34Z focused
- 2026-11-14T17:41:57Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-14T19:37:38Z merged worktree-agent-a6586aa54bcb0a70c in merge train
- 2026-11-14T19:42:43Z verified: the full suite is green on bae39d072, which contains bae39d072
- 2026-11-14T19:43:17Z land: close refused: T-4668 not finished, nothing ran:; no red→green proof: sampo task prove T-4668 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-4668 --run "<test cmd>", both times), or say why there is none (sampo task set T-4668 --section "Regression test" --text "none: <why>"); its lane is kept @ f59e158795ff 1e84e5ae1 d726bf331669
- 2026-11-14T20:24:49Z done
- 2026-11-15T08:47:25Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a6586aa54bcb0a70c
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4188 [FEATURE L, planned, 4 steps] FEATURE!: the user's side of the state: a concerns ledger that orders the work (from…
- T-2779 [CLEAN M, done, 5 steps] Hook notes and library messages say Sampo (T-2742 step 5a): every user-visible 'Foreman' string in plugin/lib/sampo/*.py, plugin/hooks/co…
- T-4185 [FEATURE L, planned, 4 steps] STEER 2026-11-10 (verbatim): 'and its not just those things either, i want the AI to…
- decision 2026-11-03: [revisited: keep going with everything else] [cites: user steer 2026-11-03: make sure to keep going with everything else when done] [check: python3 …
- similar past tasks were M: consider --tier M
- the similar finished task took 5 steps
## Close fields
CHANGELOG: The Stop hook holds a concern with no task, proof or answer even while a task is open, once, in the drive's continuation (T-4668).
TITLE: The drive's Stop continuation carries the concern hold (T-4668)
LESSON: When two Stop gates both emit a reason, order them so the one that can be silenced by another's output runs first or merges into it; a test with both conditions true catches it.
NUMBERS: none: a single-path ordering fix, measured by the pass/fail of the new test, not a rate.
DOCS: none: the docs map line for fmconcerns is at 1950 of 2000 characters and its claim stays true.
WHY-NOT-CAUGHT: none: the Cost and Hold tests covered the hold alone and the drive alone, never both open; the new WithTask pin is that combined case.
## Measurements
none: a single-path ordering fix, measured by the pass/fail of the new test, not a rate.
## Why not caught
none: the hold and the drive were each tested alone, never with both conditions true; the new WithTask test is that case
## Lessons
- When two Stop gates both emit a reason, test the case where both are true: each was tested alone and one silenced the other.
## Plan gaps
- failed first: step 1 the failing test in plugin/tests/test_concerns_hold.py (or the pin, if green); the hold carried by …
## Files touched
- plugin/tests/test_concerns_hold.py
- plugin/lib/sampo/hooks.py
