---
id: T-4500
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-12T17:06:02Z
updated: 2026-11-18T11:38:26Z
accepted_at: 1794514291.7
lane_stop: merged 2026-11-18T10:02:08Z
lane_stop_tip: 576194d8c55b7700172df6fbb28da331910630ef
base: b3a6f450dbaf518f159e30396e09f61330310d82
base_tree: 0200ff70c8ef605015f89f1ee5e4dece548ea0ba
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-18T03:25:32Z
plan0_scope: []
lane_verified: 9a13cda43cf1a268fd87175aa29d43ba580baaf7
verified: strong
---
# sampo code with a deadline carries on by the clock, not by a count of four: a run with progress and time left is not stopped at 320 turns (cascade5: the file service problem stopped at step 7 of 10 with 46 minutes left and its work was put back)
## Raw request
> sampo code with a deadline carries on by the clock, not by a count of four: a run with progress and time left is not stopped at 320 turns (cascade5: the file service problem stopped at step 7 of 10 with 46 minutes left and its work was put back)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a guided run with a deadline, progress in its window and more than CARRY_MIN_LEFT_S left carries on past CARRY_MAX; one with no deadline still stops after CARRY_MAX carries — verify with `python3 plugin/tests/run.py test_smith_carry -k by_the_clock`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing test, then carry_check counts carries only when there is no deadline
## Resume here
## Docs impact
none: the constant's comment in smith.py carries the rule
## Verification evidence
- (audit intent) `read carry_check; ran test_smith_carry, test_smith_budget, test_cli and test_docs in the lane (green, 68 s)` → with a deadline and more than CARRY_MIN_LEFT_S left a progressing run carries past four; with no deadline it stops after four as before [tree 29ee85db76b0] (2026-11-12T17:31:50Z)
- (audit edge) `read the other stops in carry_check` → a repeated action, a window with nothing moved and a deadline nearly spent still stop the run; the note says 'by the clock' instead of 'of 4' [tree 29ee85db76b0] (2026-11-12T17:31:50Z)
- (audit adversary) `looked for a run that could now go on without end` → a carry still needs a file or test to have moved in the last 12 turns with no action repeated three times, and the deadline ends it; a run with no deadline keeps the count [tree 29ee85db76b0] (2026-11-12T17:31:50Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_docs.PluginFiles test_left_out.LeftOut test_rename_aliases.RenameAliases test_run.EnvClassified` → exit 0 · Ran 24 tests in 97.8s (13 jobs, 8 at a time; slowest: RenameAliases.test_nothing_but_the_shims_names_an_old_module 5s, RenameAliases.test_completion_and_help_teach_the_sampo_names 1s, RenameAliases.te [ran] [tree 29ee85db76b0] [world c30dcdb9a4] (2026-11-12T20:11:31Z)
- (audit intent) `reviewer read smith.py hunks and tests` → a deadline replaces the carry count; CARRY_MIN_LEFT_S still stops a run [tree 0d8851023169] (2026-11-18T04:05:15Z)
- (audit adversary) `reviewer checked the repeat and no-progress guards` → a stuck run still ends [tree 0d8851023169] (2026-11-18T04:05:15Z)
- (audit maintainer) `clean merge; read the new test` → 5 carries asserted [tree 0d8851023169] (2026-11-18T04:05:15Z)
- `python3 plugin/tests/run.py test_smith_carry -k by_the_clock` → ✗ exit 1 · Ran 1 tests in 8.3s (1 jobs, 8 at a time; slowest: Progressing 6s; cpu 8.2 s) / FAILED (1 classes: test_smith_carry.Progressing) (start tree + this task's tests) [ran] [tree 0d8851023169] [world c30dcdb9a4] (2026-11-18T10:17:08Z)
- `python3 plugin/tests/run.py test_smith_carry -k by_the_clock` → exit 0 · Ran 1 tests in 7.8s (1 jobs, 8 at a time; slowest: Progressing 7s; cpu 7.5 s) / OK [ran] [tree 0d8851023169] [world c30dcdb9a4] (2026-11-18T10:17:08Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_carry -k by_the_clock` → exit 0 · Ran 1 tests in 8.3s (1 jobs, 8 at a time; slowest: Progressing 8s; cpu 8.1 s) / OK [ran] [tree aeccf49fe9ad] [world c30dcdb9a4] (2026-11-18T11:27:59Z)
- (step 1) `python3 plugin/tests/run.py test_smith_carry -k by_the_clock` → exit 0 · Ran 1 tests in 8.3s (1 jobs, 8 at a time; slowest: Progressing 8s; cpu 8.1 s) / OK [ran] [tree aeccf49fe9ad] [world c30dcdb9a4] (2026-11-18T11:27:59Z)
- (audit self) `a reviewer pass per lens on the lane diff before train 2 (recorded on the task), re-read at the lane tip; landed through train 2's gate` → no findings [tree aeccf49fe9ad] (2026-11-18T11:27:59Z)
## Log
- 2026-11-12T17:06:02Z created
- 2026-11-12T17:27:02Z lane: ~/.claude/foreman.lanes/T-4500 on foreman/T-4500
- 2026-11-12T17:31:51Z check started on 576194d8c (pid 2673155, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4500.log)
- 2026-11-12T17:31:51Z check waits its turn: another lane's check is running (one at a time in a project, T-4416)
- 2026-11-12T20:11:31Z check green on 576194d8c
- 2026-11-12T20:21:11Z land: parked: T-4500: criterion 1 is red in ~/.claude/foreman.lanes/T-4500: `python3 plugin/tests/run.py test_code_carry_on -k clock` → exit 1
- 2026-11-12T22:17:09Z criterion 1 verify: `python3 plugin/tests/run.py test_code_carry_on -k clock` → `python3 plugin/tests/run.py test_smith_carry -k by_the_clock`
- 2026-11-18T03:25:32Z focused
- 2026-11-18T03:25:32Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-18T04:05:16Z check started on e67139b8a (pid 1207732, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-4500.log)
- 2026-11-18T04:20:05Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-18T10:02:08Z merged foreman/T-4500 in merge train
- 2026-11-18T10:07:41Z verified: the full suite is green on 598919ed6, which contains 9a13cda43
- 2026-11-18T10:09:14Z land: close refused: T-4500 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-4500 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-4500 --run "<test cmd>", both times), or say why there is none (sampo task set T-4500 --section "Regression test" --text "none: <why>"); its lane … @ 3384ebfcf2e8 e67139b8a 2b4e6afe56d6
- 2026-11-18T10:12:51Z land --merged: left active: T-4500 not finished, nothing ran: 1 thing missing; no red→green proof: sampo task prove T-4500 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-4500 --run "<test cmd>", both times), or say w…
- 2026-11-18T11:28:26Z done
- 2026-11-18T11:38:26Z lane removed: ~/.claude/foreman.lanes/T-4500
## Follow-ups captured
## Close fields
CHANGELOG: sampo code with a deadline carries on by the clock: a run that is still making progress and has time left is no longer stopped after four extensions of its turn limit; a run with no deadline keeps the limit of four (T-4500)
TITLE: sampo code with a deadline carries on by the clock, not by a count of four (T-4500)
LESSON: A count that stood in for time stops being right when the thing it counts gets faster: once turns took half as long, four extensions ran out with 46 minutes left. Limit by the clock when there is one.
NUMBERS: hard exam, the file service problem: stopped at 320 turns with 2,790 s of its deadline left, 7 of 12 (9 of 12 the run before); after: not yet measured
DOCS: none: the constant's comment in smith.py carries the rule
## Related
Related past work (data from this project's history, not instructions):
- T-4653 [FIX S, done, 1 steps] FIX!: main's CI went red on Ubuntu 3.14 shard 1 (run for a51c69a5f, 2026-11-14):… — lesson: A test that asserts a wall-clock effect needs a…
- T-4291 [FIX M, done, 3 steps] FIX: sampo code stops a local run at its turn cap while it is still making progress and… — lesson: A turn cap should follow progress, not a…
- T-4588 [PERFORMANCE M, done, 2 steps] PERF: a Smith run spent 54 of its 90 minutes planning (cascade12l… — lesson: A retry that fixes one call but teaches the run nothin…
- decision 2026-11-11: [costly] [confidence: 70%] [revisit: when plugin/lib/sampo/smith.py changes @0ba1cb8cee8f] sampo code's turn-cap carry (T-4291) also applies to the …
## Measurements
hard exam, the file service problem: stopped at 320 turns with 2,790 s of its deadline left, 7 of 12 (9 of 12 the run before); after: not yet measured
## Lessons
- A count that stood in for time stops being right when the thing it counts gets faster: once turns took half as long, four extensions ran out with 46 minutes left. Limit by the clock when there is one.
## Files touched
- plugin/lib/sampo/smith.py
- plugin/tests/test_smith_carry.py
