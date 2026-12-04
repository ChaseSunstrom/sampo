---
id: T-4015
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-09T00:05:08Z
updated: 2026-11-09T04:51:12Z
inferred_deps: [T-4008]
inferred_why: T-4008: named in its request
base: 980336296966bf312809873c05726cbf6c800dbe
verified: strong
unproven: [red]
base_tree: e133b6f89949ef844e47a8ef4d118929c846a57e
lane_stop: merged 2026-11-09T04:48:14Z
lane_verified: 479aad24dd80ee3564b798fe6cc2ff0f2149c1f0
---
# In T-4008's demo (a 2-file Python repo, FIX tier S), the session's close ends with 'The…
## Raw request
> In T-4008's demo (a 2-file Python repo, FIX tier S), the session's close ends with 'The Sampo full gates were still running in the background when I stopped, so I haven't seen their result', and it relays two nags: a criterion of its own per claim ('returns -1') and a why-not-caught note Sampo only requires for M/L: on a repo that small the close should wait for its gates (seconds), and an S close shouldn't ask for what it doesn't require
## Interpretation
Three fixes to what an S close says: (1) the full gates run after a close in the background and the close says they are still running, so on a repo whose gates take seconds the session reports an unseen result; wait a bounded time for them when they are quick and print the verdict. (2) An S FIX close prints a why-not-caught nudge that only M/L require: drop it. (3) The close's meaning-unproven lines list a request clause that only restates the task's title (the demo's 'calc.add(2, 3) returns -1'), which the plan gate already treats as the summary, not a separate ask: skip those there too.
## Assumptions (confidence)
## Acceptance criteria
- [x] a close waits up to 20 s for full gates whose last run was that quick and prints green or red; slower gates stay in the background — verify with `python3 plugin/tests/run.py test_close_gates`
- [x] an S fix close prints no why-not-caught nudge and no meaning-unproven line for a request that only restates its title — verify with `python3 plugin/tests/run.py test_proof`
## Non-goals
## Approach (options → choice → why)
Gates: (a) wait up to SENTINEL_WAIT_S (20 s) on the background run when the last full run took no longer (or none is on record), then print green or red; a slower run is left in the background as now. (b) run inline when the repo has few tracked files: a guess about size, not a measure of gate time. (c) always background and point to sampo check --last: the session still can't report a verdict. Choice (a): measured by the project's own last run, bounded, and a big repo pays nothing. Nags: delete the S-only nudge (M/L already refuse without it); meaning_unproven drops clauses whose words the title covers, as unchecked_clauses does (one rule for plan and close).
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing tests for both
2. [x] the sentinel waits on quick gates; the close prints the verdict; the S nudge goes; meaning_unproven skips title-only clauses
## Resume here
## Docs impact
none: close output only; no doc names these lines
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_close_gates.CloseGates.test_quick_gates_are_waited_for_and_slow_ones_left_running test_proof.Meaning.test_an_s_fix_close_asks_for_nothing_it_does_not_require` → ✗ exit 1 · Ran 2 tests in 72.3s (2 jobs, 16 at a time; slowest: Meaning 1s, CloseGates 0s; cpu 5.5 s) / FAILED (2 classes: test_close_gates.CloseGates, test_proof.Meaning) [ran] [tree 980f6f4e2144] [world 3c28630d6b] (2026-11-09T03:21:12Z)
- (step 2) `python3 plugin/tests/run.py test_close_gates test_proof test_code test_recall` → ✗ exit 1 · Ran 433 tests in 109.2s (153 jobs, 16 at a time; slowest: CodeFakes 41s, OutcomeEscalation 31s, State 29s; cpu 401.6 s); 194 more green in the cache / FAILED (1 classes: test_close_gates.CloseGates) [ran] [tree 64182469c2b6] [world 3c28630d6b] (2026-11-09T03:23:33Z)
- (step 2) `python3 plugin/tests/run.py test_close_gates test_proof test_code test_recall test_backlog test_close_affected test_ambient` → exit 0 · Ran 158 tests in 20.3s (84 jobs, 16 at a time; slowest: Ambient 16s, Reverify 10s, CloseAffectedReuse 10s; cpu 84.9 s); 524 more green in the cache / OK [ran] [tree 4881355d45a3] [world 3c28630d6b] (2026-11-09T03:24:09Z)
- (step 2) `python3 plugin/tests/run.py test_close_gates test_proof test_code test_recall test_backlog test_close_affected test_ambient` → exit 0 · Ran 470 tests in 43.1s (385 jobs, 16 at a time; slowest: Worker.test_a_hanging_worker_is_killed_at_the_timeout 10s, CodeFakes.test_tty_prompt 10s, CodeFakes.test_hang 10s; cpu 432.6 s); 208 more green [ran] [tree 4948188d6429] [world 3c28630d6b] (2026-11-09T03:25:27Z)
- (ac 1) `python3 plugin/tests/run.py test_close_gates` → exit 0 · Ran 21 tests in 4.7s (21 jobs, 16 at a time; slowest: CloseGates.test_a_slow_close_names_its_slowest_run 2s, CloseGates.test_a_close_starts_a_full_run_when_the_last_one_is_old 2s, CloseGates.test_a_fa [ran] [tree 4948188d6429] [world 3c28630d6b] (2026-11-09T03:25:32Z)
- (ac 2) `python3 plugin/tests/run.py test_proof` → exit 0 · Ran 5 tests in 3.9s (4 jobs, 16 at a time; slowest: Stop 1s, Palette 0s, ProofPage 0s; cpu 3.7 s); 38 more green in the cache / OK [ran] [tree 4948188d6429] [world 3c28630d6b] (2026-11-09T03:25:37Z)
- `python3 plugin/tests/run.py test_close_gates.CloseGates.test_quick_gates_are_waited_for_and_slow_ones_left_running test_proof.Meaning.test_an_s_fix_close_asks_for_nothing_it_does_not_require` → ✗ exit 1 · Ran 2 tests in 3.7s (2 jobs, 16 at a time; slowest: Meaning 1s, CloseGates 0s; cpu 3.6 s) / FAILED (2 classes: test_close_gates.CloseGates, test_proof.Meaning) (start tree + this task's tests) [ran] [tree 4948188d6429] [world 3c28630d6b] (2026-11-09T03:25:49Z)
- `python3 plugin/tests/run.py test_close_gates.CloseGates.test_quick_gates_are_waited_for_and_slow_ones_left_running test_proof.Meaning.test_an_s_fix_close_asks_for_nothing_it_does_not_require` → exit 0 · Ran 0 tests in 1.8s (0 jobs, 16 at a time; slowest: ; cpu 1.5 s); 26 more green in the cache / OK [ran] [tree 4948188d6429] [world 3c28630d6b] (2026-11-09T03:25:49Z)
- (ac 1) `python3 plugin/tests/run.py test_close_gates` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T03:25:32Z [ran] [tree 4948188d6429] [world 3c28630d6b] (2026-11-09T03:26:06Z)
- (ac 2) `python3 plugin/tests/run.py test_proof` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T03:25:37Z [ran] [tree 4948188d6429] [world 3c28630d6b] (2026-11-09T03:26:06Z)
- (audit intent) `self: read the diff: the sentinel times the newest full sampo check (a train's affected-only check_run and lane_verified carry no full timing, so they are skipped), waits on its own process only when that took 20 s or less or nothing is timed, and leaves it running on a timeout; the sh wrapper now passes check's exit code; the close prints green or red from it; the S nudge line is gone; meaning_unproven drops a clause whose words, tag aside, the title holds` → the demo's 2-file repo now waits for its gates (seconds) and prints the verdict; this repo's full gates (600-1100 s) are never waited on; neither nag shows on an S fix close [tree 4948188d6429] (2026-11-09T03:26:06Z)
- (audit edge) `self: read the diff: the sentinel times the newest full sampo check (a train's affected-only check_run and lane_verified carry no full timing, so they are skipped), waits on its own process only when that took 20 s or less or nothing is timed, and leaves it running on a timeout; the sh wrapper now passes check's exit code; the close prints green or red from it; the S nudge line is gone; meaning_unproven drops a clause whose words, tag aside, the title holds` → a first close in a big repo with no timed run waits 20 s once, then carries on; a red waited run still files its baseline task (cmd_check does that under FOREMAN_SENTINEL_RUN); a clause adding words beyond the title, like the digest ask in test_proof, is still listed [tree 4948188d6429] (2026-11-09T03:26:06Z)
- (audit adversary) `self: read the diff: the sentinel times the newest full sampo check (a train's affected-only check_run and lane_verified carry no full timing, so they are skipped), waits on its own process only when that took 20 s or less or nothing is timed, and leaves it running on a timeout; the sh wrapper now passes check's exit code; the close prints green or red from it; the S nudge line is gone; meaning_unproven drops a clause whose words, tag aside, the title holds` → no input or exec change; the wait is bounded by a constant [tree 4948188d6429] (2026-11-09T03:26:06Z)
## Log
- 2026-11-09T00:05:08Z created
- 2026-11-09T03:18:58Z lane: ~/.claude/foreman.lanes/T-4015 on foreman/T-4015
- 2026-11-09T03:19:58Z planned: it has criteria and steps
- 2026-11-09T03:21:12Z start point recorded late (no focus had kept one): its diff starts at afbe9be
- 2026-11-09T03:26:02Z scope: cli.py (sentinel wait, close lines, S nudge), recall.py (meaning_unproven), test_close_gates.py, test_proof.py
- 2026-11-09T03:31:29Z done
- 2026-11-09T03:31:35Z committed 7b8464c19 (5 files)
- 2026-11-09T04:48:14Z merged foreman/T-4015 in merge train
- 2026-11-09T04:48:16Z lane removed: ~/.claude/foreman.lanes/T-4015
- 2026-11-09T04:51:12Z verified: the full suite is green on ce048ca6f, which contains 479aad24d
## Follow-ups captured
## Close fields
CHANGELOG: a close waits up to 20 s for full gates whose last timed run was that quick and prints green or red, so a small repo's session reports the result instead of 'still running'; an S fix close no longer nudges for --why-not-caught, and a request clause that only restates the title is no longer listed as meaning unproven (T-4015).
## Why not caught
none: the demo recording was the first close on a seconds-fast repo anyone read; this repo's closes always had slow gates
## Lessons
- a close that hands a result to the background must know how long the background takes: the project's own last timed run says whether waiting is cheap
## Plan gaps
- failed first: step 1 failing tests for both
- failed first: step 2 the sentinel waits on quick gates; the close prints the verdict; the S nudge goes; meaning_unproven…
## Files touched
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/recall.py
- plugin/tests/test_close_gates.py
- plugin/tests/test_proof.py
