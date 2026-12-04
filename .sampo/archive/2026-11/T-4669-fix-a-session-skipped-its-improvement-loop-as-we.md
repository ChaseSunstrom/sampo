---
id: T-4669
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-14T18:00:44Z
updated: 2026-11-15T08:47:26Z
builder_model: haiku
base: 1dff8583dce24ca5b1f97e12ebfe110ce2c2dd48
base_tree: 08d91c93fffdfac14b8f5225564fe8696ef6f257
predict_minutes: 34
predict_attempts: 1
plan0_at: 2026-11-14T18:32:09Z
plan0_scope: []
builder_returned: 2026-11-14T18:41:40Z
lane_stop: merged 2026-11-14T23:33:30Z
lane_verified: a0a98736284fee9c7d562e1d72148cad76094157
verified: strong
---
# FIX: a session skipped its improvement loop as 'weekly usage is past 80%' while its own…
## Raw request
> FIX: a session skipped its improvement loop as 'weekly usage is past 80%' while its own status line showed the week at 0% (JARVIS, 2026-11-14; it sat at 'nothing workable without you' until told to re-read): the lean check reads a usage figure that is stale across the weekly reset. Prove with a fixture whose stored usage predates the reset time: the check must re-read or treat it as unknown, never as over; and an idle end on that reason must name when the figure was read
## Interpretation
Reading 1 (chosen): budget.py's usage_high (near line 343: 'weekly usage 85%' when the newest statusline snapshot is past 80% weekly) and the readers that lean or skip work on it take the newest stored snapshot as true however old it is. Seen 2026-11-14 on another machine's session: it skipped its improvement loop as 'weekly usage is past 80%' and ended 'nothing workable without you' while its status line showed the week at 0% (the week had reset; the stored snapshot was from before the reset). Wanted: a snapshot whose own 'resets' time has passed, or that is older than a stated age, is not evidence of high usage: usage_high returns None for it (unknown is never over), and where a reader does lean, its line names when the figure was read ('weekly usage 85% (read 3 h ago)'). First prove it: a fixture snapshot at 85% whose reset time is in the past; usage_high must be red on the start tree. If it is green there, find which other reader produced the skip (grep for usage_high and the 80 threshold in hooks.py, cost.py, drive code) and prove that one instead. Reading 2 (ruled out): remove the lean; the user set it for other projects. Reading 3 (ruled out): fetch usage live on every check; hooks must stay offline and fast.
## Assumptions (confidence)
## Acceptance criteria
- [x] a usage snapshot from before the weekly reset, or older than the stated age, is unknown and never leans or skips work, and a lean names when its figure was read — verify with `python3 plugin/tests/run.py test_budget`
## Non-goals
No change to the thresholds or to sampo drive --pace; no network call; the rules file is not touched.
## Approach (options → choice → why)
1) use what exists: budget.py's snapshot rows ({ts, used, resets}, see the samples reader near line 267), its tests (find the module with grep usage_high plugin/tests), c.parse_ts. Measure: failing test first, then the budget and hook modules that name usage_high green. Likely outcome: about 20 lines; fails if: snapshots carry no reset time (then use age alone: older than 6 hours is unknown, a constant with a boundary test). 2) age only, ignore the reset time. Likely outcome: simpler; fails if: a fresh snapshot just before a reset keeps a session lean for hours after it. 3) do less: only add 'read N h ago' to the line. Likely outcome: the session could see it is stale; fails if: it still skips. Choice 1 (85%).
## Risks and rollback
Risk: a truly high usage is not acted on while its snapshot is stale (the status line refreshes it each turn, so the window is one turn). Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] the failing test (name the real test module if it is not test_budget and say so); the staleness rule in budget.py; the age in the line; modules naming usage_high green
## Resume here
<!-- auto -->
- 2026-11-14T18:37:20Z steps 1/1 done
- git: worktree-agent-af0794e7b6da60df4; 3 uncommitted: plugin/lib/sampo/budget.py, plugin/native/crates/sampo-fast/src/main.rs, plugin/tests/test_budget.py
- touched since last checkpoint: plugin/tests/test_budget.py, plugin/lib/sampo/budget.py, plugin/native/crates/sampo-fast/src/main.rs
## Docs impact
none: the docstrings of `_limits`, `usage_high` and `subagent_pause` describe the rule
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_budget -k weekly_figure_read` → ✗ exit 1 · Ran 1 tests in 0.8s (1 jobs, 8 at a time; slowest: Budget 0s; cpu 0.6 s) / FAILED (1 classes: test_budget.Budget) [ran] [tree 92c75ebc80c5] [world c30dcdb9a4] (2026-11-14T18:34:18Z)
- (step 2) `python3 plugin/tests/run.py test_budget` → exit 0 · Ran 21 tests in 8.3s (3 jobs, 8 at a time; slowest: SessionStart 4s, Agents 2s, Budget 2s; cpu 11.3 s) / OK [ran] [tree e144bda81f27] [world c30dcdb9a4] (2026-11-14T18:34:45Z)
- (step 1) `python3 plugin/tests/run.py test_budget -k millisecond_reset` → exit 0 · Ran 1 tests in 0.8s (1 jobs, 8 at a time; slowest: Budget 0s; cpu 0.6 s) / OK [ran] [tree d214fd88a3b9] [world c30dcdb9a4] (2026-11-14T18:35:33Z)
- (step 2) `python3 plugin/tests/run.py test_budget` → exit 0 · Ran 21 tests in 9.1s (3 jobs, 8 at a time; slowest: SessionStart 5s, Agents 2s, Budget 2s; cpu 9.8 s) / OK [ran] [tree d214fd88a3b9] [world c30dcdb9a4] (2026-11-14T18:35:46Z)
- (step 2) `python3 plugin/tests/run.py test_budget` → exit 0 · Ran 21 tests in 8.7s (3 jobs, 8 at a time; slowest: SessionStart 4s, Agents 2s, Budget 1s; cpu 9.7 s) / OK [ran] [tree fce479c61628] [world c30dcdb9a4] (2026-11-14T18:39:08Z)
- (step 3) `python3 plugin/tests/run.py test_fast_equiv` → exit 0 · Ran 15 tests in 9.7s (6 jobs, 8 at a time; slowest: Outward.test_schedulers_and_guarded_tools_defer 6s, Reads 3s, Recorded 3s; cpu 15.1 s) / OK [ran] [tree fce479c61628] [world c30dcdb9a4] (2026-11-14T18:39:20Z)
- (step 2) `python3 plugin/tests/run.py test_budget` → exit 0 · Ran 21 tests in 7.8s (3 jobs, 8 at a time; slowest: SessionStart 4s, Agents 2s, Budget 2s; cpu 9.5 s) / OK [ran] [tree 32f322c31d06] [world c30dcdb9a4] (2026-11-14T18:40:29Z)
- (step 3) `python3 plugin/tests/run.py test_fast_equiv` → exit 0 · Ran 15 tests in 9.9s (6 jobs, 8 at a time; slowest: Outward.test_schedulers_and_guarded_tools_defer 6s, Reads 3s, Recorded 3s; cpu 15.1 s) / OK [ran] [tree 32f322c31d06] [world c30dcdb9a4] (2026-11-14T18:40:40Z)
- (audit self) `budget.py diff read from the main checkout: one reader (_limits) returns the windows and when the snapshot was read; a passed reset reads 0 (millisecond epochs normalised), a snapshot older than 6 h is unknown; usage_high and subagent_pause name the read time; the Rust mirror follows with both hashes updated` → pass: test_budget 21 tests green, two new tests red first, test_fast_equiv green [tree 1b85d8da7087] (2026-11-14T18:42:06Z)
- (audit intent) `asked: a reading from before the weekly reset or too old is unknown, never over, and a lean names when its figure was read` → pass with one limit: that the other machine's skip was this case is inferred from the code, not observed there; the box gets the fix at its next sync [tree 1b85d8da7087] (2026-11-14T18:42:06Z)
- (audit edge) `no reset time in the snapshot, millisecond reset, clock skew, reading exactly at the age bound, no snapshot at all` → pass; left for a follow-up: forecast, cost, doctor and cli still read the figure without the age rule [tree 1b85d8da7087] (2026-11-14T18:42:07Z)
- `python3 plugin/tests/run.py test_budget` → ✗ exit 1 · Ran 21 tests in 26.3s (3 jobs, 8 at a time; slowest: SessionStart 7s, Agents 3s, Budget 3s; cpu 13.8 s; waited 10 s of 26 s wall for a slot (40%), 19 s summed over jobs) / FAILED (1 classes: test_budget.Budget) (start tree + this task's tests) [ran] [tree 1a4e46321ae8] [world c30dcdb9a4] (2026-11-15T00:34:39Z)
- `python3 plugin/tests/run.py test_budget` → exit 0 · Ran 2 tests in 14.1s (2 jobs, 8 at a time; slowest: SessionStart 9s, Agents 4s; cpu 10.2 s); 19 more green in the cache / OK [ran] [tree 1a4e46321ae8] [world c30dcdb9a4] (2026-11-15T00:34:39Z)
- (ac 1) `python3 plugin/tests/run.py test_budget` → exit 0 · Ran 2 tests in 9.9s (2 jobs, 8 at a time; slowest: SessionStart 6s, Agents 3s; cpu 9.0 s); 19 more green in the cache / OK [ran] [tree c200a0669884] [world c30dcdb9a4] (2026-11-15T00:48:55Z)
- (audit intent) `merged in train n; diff read before the train (budget._limits, READ_STALE_S 6 h, the Rust mirror); red then green by sampo task prove` → a usage reading older than six hours no longer stops a session's improvement loop as 'weekly usage past 80%' [tree c200a0669884] (2026-11-15T00:48:55Z)
- (audit edge) `merged in train n; diff read before the train (budget._limits, READ_STALE_S 6 h, the Rust mirror); red then green by sampo task prove` → a fresh reading over the line still holds; no reading at all is treated as unknown, not as over [tree c200a0669884] (2026-11-15T00:48:55Z)
- (audit self) `merged in train n; diff read before the train (budget._limits, READ_STALE_S 6 h, the Rust mirror); red then green by sampo task prove` → no findings [tree c200a0669884] (2026-11-15T00:48:55Z)
- (audit intent) `merged in train n; diff read before the train (budget._limits, READ_STALE_S 6 h, the Rust mirror); red then green by sampo task prove` → a usage reading older than six hours no longer stops a session's improvement loop as 'weekly usage past 80%' [tree 505927dde72a] (2026-11-15T01:46:31Z)
- (audit edge) `merged in train n; diff read before the train (budget._limits, READ_STALE_S 6 h, the Rust mirror); red then green by sampo task prove` → a fresh reading over the line still holds; no reading at all is treated as unknown, not as over [tree 505927dde72a] (2026-11-15T01:46:31Z)
- (audit self) `merged in train n; diff read before the train (budget._limits, READ_STALE_S 6 h, the Rust mirror); red then green by sampo task prove` → no findings [tree 505927dde72a] (2026-11-15T01:46:31Z)
## Log
- 2026-11-14T18:00:44Z created
- 2026-11-14T18:31:15Z planned: it has criteria and steps
- 2026-11-14T18:31:16Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4669.builder.md
- 2026-11-14T18:32:09Z focused
- 2026-11-14T18:32:09Z predicted from its closes: 34 min, 1 attempt(s)
- 2026-11-14T18:41:40Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-14T21:57:48Z left out of a merge train: its merge turns the gates red: python3 plugin/tests/run.py on 499 affected test module(s), failing test_migrate.Migrate; blamed: bisection, 1 probe(s) of only test_migrate.Migrate
    
    fm fsck: 2 broken lanes; the rest is left for a person (fm lane list in its project; a torn ledger: fm verify-ledger)
    
    
    ----------------------------------------------------------------------
    Ran 1 test in 4.173s
    
    FAILED (failures=1)
    
      failed class: test_migrate.Migrate.test_moves_links_backs_up_and_the_record_reads_back
      failed class: test_migrate.Migrate.test_a_run_killed_after_the_move_resumes
    
    Ran 8868 tests in 1573.5s (4512 jobs, 8 at a time; slowest: Rendered 121s, Compare 116s, KeptArmPairs 88s; cpu 5576.7 s; waited 1529 s of 1573 s wall for a slot (97%), 3204 s summed over jobs); 1092 more green in the cache
    
    FAILED (2 classes: test_migrate.Migrate.test_moves_links_backs_up_and_the_record_reads_back, test_migrate.Migrate.test_a_run_killed_after_the_move_resumes)
- 2026-11-14T23:33:30Z merged worktree-agent-af0794e7b6da60df4 in merge train
- 2026-11-14T23:34:08Z land: close refused: T-4669 not finished, nothing ran:; no red→green proof: sampo task prove T-4669 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-4669 --run "<test cmd>", both times), or say why there is none (sampo task set T-4669 --section "Regression test" --text "none: <why>"); its lane is kept @ 7fab93f3d26d 44aa312a3 ce877f66e15a
- 2026-11-15T00:07:00Z verified: the full suite is green on f2b4aef03, which contains a0a987362
- 2026-11-15T01:46:35Z done
- 2026-11-15T08:47:26Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-af0794e7b6da60df4
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4152 [FIX M, planned, 3 steps] FIX: the budget gate denied subagents 'while usage is ahead of pace' 9 times against the…
- T-4612 [FIX M, done, 1 steps] A user message that only urges the session on (a sentence meaning keep going, longer… — lesson: When a judgment is left to a rules sentence…
- T-4357 [FIX M, done, 4 steps] Sampo code on local models: loops are still the top failure class after the… — lesson: Before a count drives a plan, open the raw records b…
- decision 2026-11-08: [costly] [confidence: 75%] Pace new subagents to the Wednesday 07:00 UTC horizon (budget set --until 2026-11-11T07:00Z): in-flight builders finish, …
- similar past tasks were M: consider --tier M
## Close fields
CHANGELOG: Usage readings past their reset or older than 6 h are unknown, and a weekly lean names when its figure was read (T-4669)
TITLE: Usage readings past their reset or 6 h old are unknown; leans name the read time (T-4669)
LESSON: A cached reading is only as good as its age. Every consumer that decides on it must check the age, or it acts on yesterday's figure.
NUMBERS: none: a behaviour fix, not a measured metric
DOCS: none: the docstrings of `_limits`, `usage_high` and `subagent_pause` describe the rule
WHY-NOT-CAUGHT: No test covered a snapshot read before its reset, or a millisecond reset. A test for the age rule would have caught it.
## Measurements
none: a behaviour fix, not a measured metric
## Why not caught
no test gave the reader a reading older than the window it describes
## Lessons
- A stored measurement needs its age read with it: a stale figure acted on as current stopped work for a limit that had reset.
## Plan gaps
- failed first: step 1 the failing test (name the real test module if it is not test_budget and say so); the staleness rul…
## Files touched
- plugin/tests/test_budget.py
- plugin/lib/sampo/budget.py
- plugin/native/crates/sampo-fast/src/main.rs
