---
id: T-4291
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T15:18:47Z
updated: 2026-11-11T17:06:44Z
rival_at: 2026-11-11T15:22:56Z
rival_split: true
builder_model: haiku
base: 99a3e159ac5094b7e15531da89eda425d7eca6ab
base_tree: 0ade8caccc24e32d42bcc951ad8eea5aaca00dfe
predict_minutes: 35
predict_attempts: 1
plan0_at: 2026-11-11T15:35:53Z
plan0_scope: []
builder_returned: 2026-11-11T16:00:37Z
accepted_at: 1794416020.5
lane_stop: merged 2026-11-11T17:02:02Z
lane_verified: 5194b458dac4da040dea120180cdc09df4355275
verified: strong
unproven: [docs, meaning]
---
# FIX: sampo code stops a local run at its turn cap while it is still making progress and…
## Raw request
> FIX: sampo code stops a local run at its turn cap while it is still making progress and most of its deadline is left. In the thinking-off arm of the 2026-11-11 exam six of the fourteen unfinished runs ended 'the model used all 60 turns before step N was done (it carried on once already)': goal-c-0b1e05 stopped at step 5 of 6 after 830 of 1140 s (535 s of those before its first action), mid edit-and-test loop with each of the last turns changing a file or a test result. One action per turn makes a six-step M plan cost about 60 turns by itself. Change: the turn cap extends while the run is progressing (in the last K turns a file changed or a criterion's command moved toward green) and the deadline has room, in bounded steps said in a note; a run that repeats the same action or changes nothing still stops as now. Criteria: a replayed progressing run carries on past 60 turns to its deadline or its close; a looping run stops at the cap; the note names why.
## Interpretation
Reading 1 (taken): the turn cap exists to stop a run that is going nowhere, so it should ask whether the run is going somewhere: while recent turns changed a file or moved a criterion's command toward green and the deadline has room, the cap extends in bounded steps; a run repeating itself still stops. Reading 2: raise the cap (60 to 120). Ruled out: a looping run then burns twice the tokens, and a long honest run still hits the new number.
## Assumptions (confidence)
## Acceptance criteria
- [x] a run whose last turns keep changing files or moving a command toward green carries on past its cap in steps of 20, each with a note, until it closes, the deadline has under 90 s left or 4 carries are used — verify with `python3 plugin/tests/run.py test_smith_carry -k progressing`
- [x] a run that changed nothing in the window, or repeats one action, stops at the cap as before, and the stop message says why — verify with `python3 plugin/tests/run.py test_smith_carry -k stalled`
## Non-goals
No change to the deadline, to --max-steps' meaning as the first cap, or to the loop-break notes ('three times; the actor is told').
## Approach (options → choice → why)
1) Where smith.py carries on once (the 'out of turns with edits in the tree: carrying on once' note, ~1232) make the carry repeatable under a progress test: in the last PROGRESS_WINDOW turns (12) at least one edit or write changed a file's content to a hash not seen earlier in the window, or a run of a criterion's or step's command changed its exit or its output's failure count; a separate repeat test (one action, same tool and arguments, three times in the window) overrides it; each carry adds CARRY_TURNS (20), needs at least 90 s of deadline left, is said in a note naming the cap before and after, the reason and the seconds left, and CARRY_MAX (4) bounds it. The final stop message names which condition failed (repeat, no change, deadline, carries used). likely outcome: a run at step 5 of 6 finishes; fails if: a run that edits back and forth counts as progress (the hash rule, the repeat test and CARRY_MAX bound it).
2) use what exists: --max-steps from the caller (the exam passes a larger number); fails if: every caller must guess, and loops cost the full number.
3) do less: one more fixed carry (twice instead of once); fails if: a run two steps from done still stops.
Choice 1 (85%): the stop is decided by what the run is doing, and the cold rival read came to the same design.
## Risks and rollback
A run that edits back and forth looks like progress: the repeat test and CARRY_MAX bound it at 80 extra turns. Rollback: revert the commit.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/py.py, plugin/agents/fm-builder.md, plugin/bin/fm, plugin/tests/test_lanes.py, plugin/lib/sampo/core.py.
## Execution prompt
## Steps
1. [x] red tests in a new plugin/tests/test_smith_carry.py with a fake model scripted turn by turn (test names contain progressing or stalled)
2. [x] the progress test and the repeatable carry in smith.py; the notes and the final message
3. [x] one sentence in the docs/map entry for sampo code, on its own continuation line under 2000 characters; python3 plugin/bin/sampo doctor shows 0 fail
## Resume here
<!-- auto -->
- 2026-11-11T15:54:40Z step 1/3: red tests in a new plugin/tests/test_smith_carry.py with a fake model scripted turn by turn (test names contain progressing or stalled)
- git: worktree-agent-a7dc09af8308fc1e4; 3 uncommitted: docs/map/ops-3.md, plugin/lib/sampo/smith.py, plugin/tests/test_smith_carry.py
- touched since last checkpoint: plugin/tests/test_smith_carry.py, docs/map/ops-3.md, plugin/lib/sampo/smith.py
## Docs impact
docs/map/ops-3.md (the sampo code entry, one continuation line)
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_smith_carry -k progressing 2>&1 | tail -n 25` → ✗ exit 1 · Ran 4 tests in 19.6s (1 jobs, 16 at a time; slowest: Progressing 16s; cpu 10.5 s) / FAILED (1 classes: test_smith_carry.Progressing) [ran] [tree 6fb95551e9d3] [world c30dcdb9a4] (2026-11-11T15:43:31Z)
- (ac 2) `python3 plugin/tests/run.py test_smith_carry -k stalled 2>&1 | tail -n 25` → ✗ exit 1 · Ran 3 tests in 9.2s (1 jobs, 16 at a time; slowest: Stalled 8s; cpu 5.0 s) / FAILED (1 classes: test_smith_carry.Stalled) [ran] [tree 6fb95551e9d3] [world c30dcdb9a4] (2026-11-11T15:43:44Z)
- (step 1) `python3 plugin/tests/run.py test_smith_carry` → ✗ exit 1 · Ran 7 tests in 14.0s (2 jobs, 16 at a time; slowest: Progressing 13s, Stalled 9s; cpu 14.5 s) / FAILED (2 classes: test_smith_carry.Progressing, test_smith_carry.Stalled) [ran] [tree 6fb95551e9d3] [world c30dcdb9a4] (2026-11-11T15:44:01Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_carry -k progressing 2>&1 | tail -n 30` → ✗ exit 1 · Ran 4 tests in 11.0s (4 jobs, 16 at a time; slowest: Progressing.test_progressing_a_run_that_keeps_changing_carries_again_and_closes_before_the_next_cap 7s, Progressing.test_progressing_a_run_past_the [ran] [tree fa7ffbd846fb] [world c30dcdb9a4] (2026-11-11T15:46:56Z)
- (ac 2) `python3 plugin/tests/run.py test_smith_carry -k stalled 2>&1 | tail -n 30` → exit 0 · Ran 3 tests in 4.1s (3 jobs, 16 at a time; slowest: Stalled.test_stalled_a_back_and_forth_edit_carries_once_then_stops_as_repeated 3s, Stalled.test_stalled_looks_only_stop_at_the_cap_and_say_no_file_c [ran] [tree fa7ffbd846fb] [world c30dcdb9a4] (2026-11-11T15:47:03Z)
- (step 2) `python3 plugin/tests/run.py test_smith_carry -k stalled 2>&1 | tail -n 30` → exit 0 · Ran 3 tests in 4.1s (3 jobs, 16 at a time; slowest: Stalled.test_stalled_a_back_and_forth_edit_carries_once_then_stops_as_repeated 3s, Stalled.test_stalled_looks_only_stop_at_the_cap_and_say_no_file_c [ran] [tree fa7ffbd846fb] [world c30dcdb9a4] (2026-11-11T15:47:03Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_carry -k progressing 2>&1 | tail -n 6` → exit 0 · Ran 4 tests in 12.3s (4 jobs, 16 at a time; slowest: Progressing.test_progressing_a_run_past_the_fourth_carry_stops_at_the_limit_and_says_carries 9s, Progressing.test_progressing_a_run_that_keeps_chan [ran] [tree 280e10b12bcb] [world c30dcdb9a4] (2026-11-11T15:48:34Z)
- (step 3) `python3 plugin/tests/run.py test_smith_carry -k progressing 2>&1 | tail -n 6` → exit 0 · Ran 4 tests in 12.3s (4 jobs, 16 at a time; slowest: Progressing.test_progressing_a_run_past_the_fourth_carry_stops_at_the_limit_and_says_carries 9s, Progressing.test_progressing_a_run_that_keeps_chan [ran] [tree 280e10b12bcb] [world c30dcdb9a4] (2026-11-11T15:48:34Z)
- (step 2) `python3 plugin/tests/run.py test_smith_carry` → exit 0 · Ran 3 tests in 8.7s (3 jobs, 16 at a time; slowest: Stalled.test_stalled_a_back_and_forth_edit_carries_once_then_stops_as_repeated 4s, Stalled.test_stalled_looks_only_stop_at_the_cap_and_say_no_file_c [ran] [tree ad12f1e2f683] [world c30dcdb9a4] (2026-11-11T15:53:54Z)
- (step 2) `python3 plugin/tests/run.py test_smith_carry -k progressing` → exit 0 · Ran 4 tests in 10.5s (4 jobs, 16 at a time; slowest: Progressing.test_progressing_a_run_past_the_fourth_carry_stops_at_the_limit_and_says_carries 9s, Progressing.test_progressing_a_run_that_keeps_chan [ran] [tree 7db72c20da9e] [world c30dcdb9a4] (2026-11-11T15:59:43Z)
- (step 2) `python3 plugin/tests/run.py test_smith_carry -k stalled` → exit 0 · Ran 3 tests in 4.3s (3 jobs, 16 at a time; slowest: Stalled.test_stalled_a_back_and_forth_edit_carries_once_then_stops_as_repeated 3s, Stalled.test_stalled_looks_only_stop_at_the_cap_and_say_no_file_c [ran] [tree 7db72c20da9e] [world c30dcdb9a4] (2026-11-11T15:59:48Z)
- (step 3) `python3 plugin/bin/sampo doctor` → exit 0 · WARN  rules symlink        checking a worktree of the installed checkout: ~/.claude/rules/foreman.md → ~/.claude/foreman/plugin/rules/foreman.md / fm doctor: OK (62 pass, 18 warn, [ran] [tree 7db72c20da9e] [world c30dcdb9a4] (2026-11-11T16:00:07Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_carry -k progressing` → exit 0 · Ran 5 tests in 6.7s (5 jobs, 16 at a time; slowest: Progressing.test_progressing_a_run_past_the_fourth_carry_stops_at_the_limit_and_says_carries 6s, Progressing.test_progressing_a_run_that_keeps_chang [ran] [tree dc4ff8269993] [world c30dcdb9a4] (2026-11-11T16:48:44Z)
- (ac 2) `python3 plugin/tests/run.py test_smith_carry -k stalled` → exit 0 · Ran 3 tests in 2.6s (3 jobs, 16 at a time; slowest: Stalled.test_stalled_a_back_and_forth_edit_carries_once_then_stops_as_repeated 2s, Stalled.test_stalled_one_action_repeated_three_times_stops_at_the [ran] [tree dc4ff8269993] [world c30dcdb9a4] (2026-11-11T16:48:47Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_carry -k progressing` → exit 0 · Ran 5 tests in 5.8s (5 jobs, 16 at a time; slowest: Progressing.test_progressing_a_run_past_the_fourth_carry_stops_at_the_limit_and_says_carries 5s, Progressing.test_progressing_a_run_that_keeps_chang [ran] [tree f812c3bafc6b] [world c30dcdb9a4] (2026-11-11T16:52:28Z)
- (ac 2) `python3 plugin/tests/run.py test_smith_carry -k stalled` → exit 0 · Ran 3 tests in 2.7s (3 jobs, 16 at a time; slowest: Stalled.test_stalled_a_back_and_forth_edit_carries_once_then_stops_as_repeated 2s, Stalled.test_stalled_looks_only_stop_at_the_cap_and_say_no_file_c [ran] [tree f812c3bafc6b] [world c30dcdb9a4] (2026-11-11T16:52:31Z)
- (audit intent) `one independent reviewer pass over the whole four-lane stack (12 findings), each finding checked in the code, the fixes made test-first in the owning lane, and the stack's 14 test modules run at the top lane's tip (613 tests green, 91 more from the cache); criteria run at this lane's tip (progressing, stalled)` → met: a run still changing files or moving a test carries on in steps of 20, at most 4 times and only with 90 s of deadline left, each with a note; a run that changed nothing or repeats one action stops at the cap and says why. Finding 11 (an edit between two runs of the same red test counted as a repeat) is fixed here [tree f812c3bafc6b] (2026-11-11T16:53:39Z)
- (audit operator) `what a run costs when it carries, on a local model and on the user's own paid endpoint, and what the operator reads` → at most 80 more turns, bounded also by the deadline and --max-usd; each carry prints the cap before and after, why, and the deadline left; the stop names the carries used; the own-endpoint cost is recorded as a costly decision for the final report (finding 12) [tree f812c3bafc6b] (2026-11-11T16:53:39Z)
- (ac 1) `python3 plugin/tests/run.py test_smith_carry -k progressing` → exit 0 · Ran 5 tests in 14.0s (1 jobs, 16 at a time; slowest: Progressing 13s; cpu 13.7 s) / OK [ran] [tree ba5433dabe16] [world c30dcdb9a4] (2026-11-11T17:06:29Z)
- (ac 2) `python3 plugin/tests/run.py test_smith_carry -k stalled` → exit 0 · Ran 3 tests in 3.9s (1 jobs, 16 at a time; slowest: Stalled 3s; cpu 3.7 s) / OK [ran] [tree ba5433dabe16] [world c30dcdb9a4] (2026-11-11T17:06:29Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 260e2f830)` → as recorded before the merge, after lane tip 260e2f830 [tree ba5433dabe16] (2026-11-11T17:06:29Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 260e2f830)` → as recorded before the merge, after lane tip 260e2f830 [tree ba5433dabe16] (2026-11-11T17:06:29Z)
## Log
- 2026-11-11T15:18:47Z created
- 2026-11-11T15:19:54Z planned: it has criteria and steps
- 2026-11-11T15:34:40Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4291.builder.md
- 2026-11-11T15:35:53Z focused
- 2026-11-11T15:35:53Z predicted from its closes: 35 min, 1 attempt(s)
- 2026-11-11T16:00:37Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-11T16:05:32Z focused
- 2026-11-11T17:02:02Z merged worktree-agent-a7dc09af8308fc1e4 in merge train
- 2026-11-11T17:04:02Z verified: the full suite is green on f9b4ea3e8, which contains 5194b458d
- 2026-11-11T17:06:40Z done
- 2026-11-11T17:06:42Z committed d08fb7aca (1 file)
- 2026-11-11T17:06:44Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a7dc09af8308fc1e4
## Follow-ups captured
## Why not caught
The cap was sized on S tasks and tested for stopping a loop; no test ran a multi-step plan at one action per turn to see what an honest run costs in turns, and the exam counted the stop as the model's failure, not the harness's.
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: `sampo code`'s local-run loop (likely `plugin/lib/sampo/cli.py` or an agent-loop module) gets a progress-aware dynamic turn cap. When the cap (60) is hit, check the last K turns for a changed file or a criterion command moving toward green, and check that the deadline has room. If both h…
- Narrower: only change the stop message ("used all 60 turns before step N was done (it carried on once already)"). The "carried on once already" wording suggests an existing one-time continuation. The fix would then generalize that single continuation into repeated bounded extensions, replacing the …
- Alternative: reduce turn consumption instead of extending the cap, e.g. allow multiple actions per turn or batch plan steps. The request mentions "one action per turn" as the cost driver, but the stated change and criteria are about the cap, so this is secondary.
- Adjacent: the 535 s before the first action is a separate latency problem (planning or thinking-off startup). It is not in the requested change and should not be folded in.
Approaches:
- Replace the fixed cap check with a `turn_budget` state (cap, extensions used, step size, max extensions). At the cap, a `_progressing(history, K)` predicate decides whether to extend. It reads per-turn records for file-changed (a diff or mtime/hash of edited paths) and for criterion results (exit c…
- Define the loop guard on the same history: stop when the last K actions are identical (same tool and args hash), or when no file hash changed and no criterion improved. Keep it separate from the progress predicate so that "repeats the same action" overrides "a file changed" (e.g. toggling a file ba…
- Surface extensions through the existing note and stop-reason channel, in both the run record and the terminal output: "extended cap 60→80: file changed in last K turns, 310 s left." The final stop reason names which condition failed (loop, no change, deadline, max extensions). `fm replay` should re…
- Verify with a replay fixture of the goal-c-0b1e05 transcript (progressing, ends at deadline or close) and a synthetic looping transcript (stops at 60) in `plugin/tests/`. Assert on the note text, not just the turn count.
Failure modes:
- "Criterion moved toward green" is poorly defined when the command output isn't numeric. If it is derived from exit codes alone, a flaky test or a test that merely changes its failure message counts as progress. Edit-and-revert churn also reads as "file changed". Without a net-diff or repeated-state…
- The deadline check ignores the cost of one more turn, or counts the 535 s before the first action inconsistently (wall time vs. run time). The run then gets cut mid-edit by the deadline instead of closing cleanly, or the extension is refused when it shouldn't be.
- The existing "it carried on once already" logic is left in place alongside the new extension. The two counters disagree, so the message is wrong, or the old one-shot still caps the run at 120 turns regardless of the new bounded steps.
- Replay isn't deterministic about file-change signals. If the replayed run has no real filesystem, the predicate sees "nothing changed" and the progressing replay stops at 60, so the criterion passes or fails for the wrong reason. The predicate should read recorded tool results, not the disk.
## Dissent
- [x] rival reading: Likeliest: `sampo code`'s local-run loop (likely `plugin/lib/sampo/cli.py` or an agent-loop module) gets a progress-aware dynamic turn cap. When the cap (60) is hit, check the last K turns for a changed file or a criterion command moving toward green, and check that the deadline has room. If both h… — answered: adopted: same reading as the plan's; the loop is in plugin/lib/sampo/smith.py — answered: adopted: same reading as the plan's; the loop is in plugin/lib/sampo/smith.py
- [x] rival reading: Narrower: only change the stop message ("used all 60 turns before step N was done (it carried on once already)"). The "carried on once already" wording suggests an existing one-time continuation. The fix would then generalize that single continuation into repeated bounded extensions, replacing the … — answered: adopted: the one-time carry in smith.py is generalised to bounded repeated carries; the message change follows from it — answered: adopted: the one-time carry in smith.py is generalised to bounded repeated carries; the message change follows from it
- [x] rival reading: Alternative: reduce turn consumption instead of extending the cap, e.g. allow multiple actions per turn or batch plan steps. The request mentions "one action per turn" as the cost driver, but the stated change and criteria are about the cap, so this is secondary. — answered: rejected: several actions per turn changes the loop's contract with every model profile and its tests; captured separately if the carry does not close the gap (the exam after the merge shows it) — answered: rejected: several actions per turn changes the loop's contract with every model profile and its tests; captured separately if the carry does not close the gap (the exam after the merge shows it)
- [x] rival reading: Adjacent: the 535 s before the first action is a separate latency problem (planning or thinking-off startup). It is not in the requested change and should not be folded in. — answered: adopted: the time before the first action is T-4290, not this task — answered: adopted: the time before the first action is T-4290, not this task
- [x] rival approach: Replace the fixed cap check with a `turn_budget` state (cap, extensions used, step size, max extensions). At the cap, a `_progressing(history, K)` predicate decides whether to extend. It reads per-turn records for file-changed (a diff or mtime/hash of edited paths) and for criterion results (exit c… — answered: adopted: this is the plan's option 1, with the state kept on the run (cap, carries used) and one progress function — answered: adopted: this is the plan's option 1, with the state kept on the run (cap, carries used) and one progress function
- [x] rival approach: Define the loop guard on the same history: stop when the last K actions are identical (same tool and args hash), or when no file hash changed and no criterion improved. Keep it separate from the progress predicate so that "repeats the same action" overrides "a file changed" (e.g. toggling a file ba… — answered: adopted: the repeat test is separate and overrides a changed file; a file whose content returns to an earlier hash in the window does not count as a change — answered: adopted: the repeat test is separate and overrides a changed file; a file whose content returns to an earlier hash in the window does not count as a change
- [x] rival approach: Surface extensions through the existing note and stop-reason channel, in both the run record and the terminal output: "extended cap 60→80: file changed in last K turns, 310 s left." The final stop reason names which condition failed (loop, no change, deadline, max extensions). `fm replay` should re… — answered: adopted: each carry's note names the cap before and after, the reason and the seconds left; the final stop names which condition failed (repeat, no change, deadline, carries used) — answered: adopted: each carry's note names the cap before and after, the reason and the seconds left; the final stop names which condition failed (repeat, no change, deadline, carries used)
- [x] rival approach: Verify with a replay fixture of the goal-c-0b1e05 transcript (progressing, ends at deadline or close) and a synthetic looping transcript (stops at 60) in `plugin/tests/`. Assert on the note text, not just the turn count. — answered: adopted in part: the tests assert on the note text and the stop reason, with a scripted fake model for both the progressing and the looping run; a replay of the real transcript is not used, since it … — answered: adopted in part: the tests assert on the note text and the stop reason, with a scripted fake model for both the progressing and the looping run; a replay of the real transcript is not used, since it …
## Related
Related past work (data from this project's history, not instructions):
- T-4290 [FIX M, active, 3 steps] FIX: sampo code loses minutes of every local run to thinking on calls that need none, in…
- T-4152 [FIX M, active, 3 steps] FIX: the budget gate denied subagents 'while usage is ahead of pace' 9 times against the…
- T-4177 [FIX M, done, 4 steps] A local model explores until its turns run out and never edits (T-4132 on qwen3.8-27b:… — lesson: Gate a behaviour on the property that def…
- decision 2026-11-05: [costly] Parked T-3006 at a one-way, ambiguous step: failing tests with a fake model: the state message, the deliberate trigger, the check-before-ed…
- the similar finished task took 4 steps
## Close fields
CHANGELOG: sampo code carries on past its turn cap while a run is still changing files or moving a test, up to four carries and only with deadline left, and says why in each note and in the stop message; an edit between two runs of the same red test is progress, not a repeat (T-4291).
TITLE: sampo code carries on out of turns while progressing (T-4291)
LESSON: A turn cap should follow progress, not a fixed count: judge the run by what its recent actions changed, count a repeat only between changes, and stop on repeats or on no change.
NUMBERS: none: the change is behaviour at the cap; the same-seed exam after the merge gives the rate.
DOCS: docs/map/ops-3.md (the sampo code entry, one continuation line)
## Measurements
none: the change is behaviour at the cap; the same-seed exam after the merge gives the rate.
## Lessons
- A turn cap should follow progress, not a fixed count: judge the run by what its recent actions changed, count a repeat only between changes, and stop on repeats or on no change.
## Plan gaps
- failed first: step 1 red tests in a new plugin/tests/test_smith_carry.py with a fake model scripted turn by turn (test n…
## Files touched
- plugin/tests/test_smith_carry.py
- plugin/lib/sampo/smith.py
- docs/map/ops-3.md
