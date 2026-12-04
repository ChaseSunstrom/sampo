---
id: T-4671
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-14T18:42:08Z
updated: 2026-11-15T08:47:27Z
builder_model: haiku
base: bee9e85f6ca689783f58fbf56513052eccf12ce9
base_tree: aefb130dc797611bb604439b43b90526ac9b023a
predict_minutes: 34
predict_attempts: 1
plan0_at: 2026-11-15T02:31:47Z
plan0_scope: []
builder_returned: 2026-11-15T02:49:37Z
lane_stop: merged 2026-11-15T03:29:20Z
lane_verified: 5e0699c45f2132b8fb55b0793b552c20a36dd854
verified: strong
unproven: [docs, tui-unshot]
---
# T-4669 follow-up: forecast(), cost.py, doctor.py and cli.py still read the statusline…
## Raw request
> T-4669 follow-up: forecast(), cost.py, doctor.py and cli.py still read the statusline usage figure without the age rule (budget._limits); the statusline's until() assumes epoch seconds while the reader now accepts milliseconds; the Rust stale branch has no direct parity test
## Interpretation
Reading 1 (chosen): T-4669 (landed 2026-11-14; read plugin/lib/sampo/budget.py: _limits, READ_STALE_S, and its Rust mirror) made one reader of the statusline's usage figure treat a reading older than six hours as unknown. Its builder named the other readers that still take the figure at any age: forecast(), cost.py, doctor.py and cli.py (grep for the statusline usage file's reader and for every caller that reads 'used' or the weekly percentage without going through budget._limits). Wanted: every reader goes through the one function that applies the age rule (no second copy of the rule), and says 'unknown' (not 0% and not the stale figure) when the reading is too old; the statusline's until() takes the reset time in seconds or milliseconds as the reader now does (one helper for both); and the Rust stale branch gets a parity test that feeds the same stale and fresh readings to both and compares. Reading 2 (ruled out): copy the age check into each reader; four copies drift, which is how this happened. Reading 3 (ruled out): only the parity test; the stale figure would still show in doctor and the forecast.
## Assumptions (confidence)
## Acceptance criteria
- [x] every reader of the statusline usage figure applies the age rule through budget's one function and reports unknown for a reading older than the window, and until() accepts seconds or milliseconds — verify with `python3 plugin/tests/run.py test_budget test_usage_age`
- [x] the Rust stale branch gives the same answer as Python for stale and fresh readings — verify with `python3 plugin/tests/run.py test_usage_age`
## Non-goals
No change to how the statusline writes its file or to the six-hour window; no network call; the rules file is not touched.
## Approach (options → choice → why)
1) use what exists: budget._limits and its tests in test_budget.py, the existing Rust parity harness (grep plugin/tests for how another native mirror is compared with its Python twin). Measure: failing tests first: each named reader given a reading older than READ_STALE_S returns or prints unknown (red today for each that is truly affected; a reader that already goes through _limits is reported as fine with a pin); until() with a millisecond reset time; the Rust stale branch equal to Python on the same inputs. Then test_budget and the modules of the touched readers green. Likely outcome: four call sites moved onto one function, under 50 lines; fails if: a reader needs the raw figure on purpose (then it keeps it and says its age beside it). 2) only doctor and the forecast (what a person reads). Likely outcome: the visible lies gone; fails if: cost.py still budgets on a stale figure. 3) do less: the parity test alone. fails if: stale figures keep being shown. Choice 1 (85%).
## Risks and rollback
Risk: a reader that showed a stale figure now shows unknown where a person expected a number (said in its line with the reading's age). Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] failing tests per reader; readers moved onto the one function; until() helper; Rust parity test; modules green; map note
## Resume here
<!-- auto -->
- 2026-11-15T02:36:48Z step 1/1: failing tests per reader; readers moved onto the one function; until() helper; Rust parity test; modules green; map note
- git: worktree-agent-a65bf88fb69be1e77; 5 uncommitted: plugin/lib/sampo/budget.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/cost.py, plugin/tests/test_usage_age.py
- touched since last checkpoint: plugin/lib/sampo/core.py, plugin/tests/test_usage_age.py, plugin/lib/sampo/budget.py, plugin/lib/sampo/cost.py, plugin/lib/sampo/cli.py
## Docs impact
docs/map/files-lib-1.md
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_budget test_usage_age` → exit 0 · run.py: waiting for a CPU slot, 5 s [ran] [tree e0dae295adb0] [world c30dcdb9a4] (2026-11-15T02:40:44Z)
- (step 1) `python3 plugin/tests/run.py test_budget test_usage_age` → exit 0 · run.py: waiting for a CPU slot, 5 s [ran] [tree e0dae295adb0] [world c30dcdb9a4] (2026-11-15T02:40:44Z)
- (step 1) `python3 plugin/tests/run.py test_budget test_usage_age` → exit 0 · Ran 22 tests in 19.7s (4 jobs, 8 at a time; slowest: SessionStart 8s, Budget 4s, Agents 2s; cpu 12.7 s); 12 more green in the cache / OK [ran] [tree 7bae9b145e20] [world c30dcdb9a4] (2026-11-15T02:43:48Z)
- (audit self) `budget.py diff spot-read from the main checkout: one function (budget.reading) holds the age rule, _windows and _limits go through it, forecast, cost, cli, watch and the statusline's until() call it or core.epoch_seconds` → pass: test_budget and test_usage_age green in the lane (11 reader tests red on the start tree, 9 Rust parity cases), shape modules 430 tests green [tree 431d2a7fc4c7] (2026-11-15T02:49:51Z)
- (audit intent) `asked: every reader through one age rule, unknown with its age for a stale reading, until() in seconds or milliseconds, a Rust parity test` → pass: forecast was the one reader with no rule (it feeds cost --forecast, doctor's burn check and the lane usage wall); watch read the 5 h figure directly and now says unknown [tree 431d2a7fc4c7] (2026-11-15T02:49:52Z)
- (audit edge) `a reset already passed in a stale snapshot; a snapshot file with no mtime; NaN or infinite reset; a host without cargo` → pass with limits: a passed reset reads 0 even when stale (T-4669's rule, mirrored in Rust); a missing mtime counts as fresh; the Rust parity test skips where cargo is absent [tree 431d2a7fc4c7] (2026-11-15T02:49:52Z)
- `python3 plugin/tests/run.py test_usage_age` → ✗ exit 1 · Ran 13 tests in 10.5s (3 jobs, 8 at a time; slowest: RustMirror 2s, Readers 1s, Yield 1s; cpu 10.6 s) / FAILED (1 classes: test_usage_age.Readers) (start tree + this task's tests) [ran] [tree cd0e1ddbc242] [world c30dcdb9a4] (2026-11-15T04:31:23Z)
- `python3 plugin/tests/run.py test_usage_age` → exit 0 · Ran 1 tests in 6.2s (1 jobs, 8 at a time; slowest: Yield 1s; cpu 4.9 s); 12 more green in the cache / OK [ran] [tree cd0e1ddbc242] [world c30dcdb9a4] (2026-11-15T04:31:23Z)
- (ac 1) `python3 plugin/tests/run.py test_budget test_usage_age` → exit 0 · Ran 2 tests in 10.0s (2 jobs, 8 at a time; slowest: SessionStart 5s, RustMirror 2s; cpu 11.2 s); 33 more green in the cache / OK [ran] [tree cd0e1ddbc242] [world c30dcdb9a4] (2026-11-15T04:31:40Z)
- (ac 2) `python3 plugin/tests/run.py test_usage_age` → exit 0 · reused: the same command passed on this tree and world at 2026-11-15T04:31:23Z [ran] [tree cd0e1ddbc242] [world c30dcdb9a4] (2026-11-15T04:31:40Z)
- (audit intent) `merged in train p; budget.py diff spot-read before the train; red then green by sampo task prove` → every reader of the usage figure goes through budget.reading; a reading older than six hours shows as unknown with its age; until() takes seconds or milliseconds; Rust parity tested [tree cd0e1ddbc242] (2026-11-15T04:31:40Z)
- (audit edge) `merged in train p; budget.py diff spot-read before the train; red then green by sampo task prove` → a passed reset reads 0 even when stale (T-4669's rule); a snapshot with no mtime counts as fresh; the Rust parity test skips where cargo is absent [tree cd0e1ddbc242] (2026-11-15T04:31:40Z)
- (audit self) `merged in train p; budget.py diff spot-read before the train; red then green by sampo task prove` → no findings [tree cd0e1ddbc242] (2026-11-15T04:31:40Z)
## Log
- 2026-11-14T18:42:08Z created
- 2026-11-15T00:34:17Z planned: it has criteria and steps
- 2026-11-15T02:31:24Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4671.builder.md
- 2026-11-15T02:31:47Z focused
- 2026-11-15T02:31:47Z predicted from its closes: 34 min, 1 attempt(s)
- 2026-11-15T02:49:37Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-15T03:29:20Z merged worktree-agent-a65bf88fb69be1e77 in merge train
- 2026-11-15T03:29:30Z land: close refused: T-4671 not finished, nothing ran:; no red→green proof: sampo task prove T-4671 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-4671 --run "<test cmd>", both times), or say why there is none (sampo task set T-4671 --section "Regression test" --text "none: <why>"); its lane is kept @ db9379658fa4 34002870d 7c834cd56fa9
- 2026-11-15T04:15:38Z verified: the full suite is green on 5e0699c45, which contains 5e0699c45
- 2026-11-15T04:31:53Z done
- 2026-11-15T08:47:27Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a65bf88fb69be1e77
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4669 [FIX S, done, 1 steps] FIX: a session skipped its improvement loop as 'weekly usage is past 80%' while its own… — lesson: A stored measurement needs its age read …
- research T-0320-review: Approve with nits. Nothing blocks. One MEDIUM and two LOW findings, all in snapshot parsing. I did not run the tests. [stale: plugin/lib/fmbudget…
- T-4635 [CLEAN M, done, 1 steps] One shared helper for a landed task's own change at close: _self_docs_gaps,… — lesson: When several readers must agree on "this task's ch…
- decision 2026-10-23: Usage pace: subagents paused at 75% weekly usage with 27% of the week gone; work continues in the main thread, security items first (T-1751, T-1749)…
## Close fields
CHANGELOG: Every reader of the statusline's usage figure (forecast, cost, doctor, lanes, watch, budget) now goes through one age rule that shows a reading older than six hours as unknown with its age, and the statusline countdown accepts millisecond resets (T-4671).
TITLE: One age rule for every usage reader; stale reads unknown, until() takes ms (T-4671)
LESSON: When a rule is fixed in one reader, find the others by grepping for the data's source, then move them all onto one function and test each reader.
NUMBERS: none: behaviour fix, no metric measured
DOCS: docs/map/files-lib-1.md
WHY-NOT-CAUGHT: none: T-4669 fixed one reader and its tests covered only that reader; no test enumerated all readers of the snapshot.
## Measurements
none: behaviour fix, no metric measured
## Why not caught
T-4669's tests covered only the one reader it fixed; no test enumerated the readers of the snapshot
## Lessons
- When a rule is fixed in one reader, find the others by the data's source, move them onto one function and test each reader.
## Files touched
- plugin/lib/sampo/core.py
- plugin/tests/test_usage_age.py
- plugin/lib/sampo/budget.py
- plugin/lib/sampo/cost.py
- plugin/lib/sampo/cli.py
- plugin/hooks/statusline
- plugin/lib/sampo/watch.py
- docs/map/files-lib-1.md
