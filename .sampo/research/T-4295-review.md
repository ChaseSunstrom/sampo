**Verdict:** changes needed

## lens: held close / bounds / local models

- HIGH — plugin/lib/sampo/smith.py:4244 (with handlers at 4454-4471) — The gap `_drive` is unguarded. If a gap task's verify still fails after its fix rounds (Blocked), or --max-usd runs out (CodeError), the run emits `blocked`/`error` for the gap task and exits 1. The first task was already committed and closed, and its close went out as `more:true`. The look summary is lost and the gap's partial edits stay in the tree. The last terminal event is now a failure, so smithbench's `verdict()` (smithbench.py:164-178) reads it as a failed seed. `why()` and `last_run_of` do the same. Trigger: any gap whose check can't be made to pass, which is the expected case for a model-written check. Fix: catch Blocked, ModelError and CodeError around the gap `_drive`. Restore the gap's edits, re-run the first task's criteria, flush a final `closed` whose summary names the failed gap, and return 0. — confidence high.
- MEDIUM — smith.py (`_lookback_ask`, before the call) — `check_cap` runs once before the ask, but `complete_retrying` can retry, so --max-usd can overshoot by one call per round. Fix: re-check the cap per attempt, or pass the remaining budget to the retry ladder. — confidence medium.
- MEDIUM — smith.py (`_lookback`, SIGKILL or OOM during the look) — The first close is held in memory and never written. The journal has its `end` line, so `why()` and the TUI report "crashed" for a committed task. SIGTERM, SIGHUP and Ctrl-C are covered by the `finally`. Fix: write the first close at once, with `more:true`, and let the final close supersede it. — confidence medium.
- LOW — smith.py (`_make_task`'s `before()`, around 4849-4882) — The swap flushes the first close as `more:true` before `_hold` runs. A CodeError in `_hold` then leaves no final close. Fix: swap after `_hold` succeeds. — confidence high.
- LOW — smith.py (`_lookback_gap`) — `run_bounded` can raise OSError or ValueError, and neither is caught. The `finally` still flushes the close, then a traceback follows. Fix: catch both and count the gap as untried. — confidence high.
- LOW — smith.py (`_replan`, gap task) — `_replan` raises at once when `plan_msgs` is None. A refused gap task is left open in the task store. Fix: close or block it on that path. — confidence medium.
- LOW — core.py:6848 — A gap text containing " :: " is split by `rpartition(" :: ")`, so the criterion text and verify command are misparsed. Fix: strip or replace " :: " in the gap text and check. — confidence medium.

## Checks that held

- The gap check takes the planner's paths: guard, `core.unrunnable`, stripped env, `confine`, and a 60 s timeout.
- The file must be a regular file inside the tree, not a symlink, and the path can't use `..` or be absolute.
- Thinking is off, and the reply shape is checked per gap. A malformed reply raises CodeError and ends as a failed look.
- A task that failed its own criteria blocks in `_drive` and never reaches the look.
- Eligibility skips match the brief.

## Acceptance criteria

- Look runs before close, gaps become tasks, and the first close is held: met in code.
- Bounds (3 rounds, 3 gaps, 8 examined, 2 tries, 120 s, --max-usd): met on the main path. The retry overshoot above is the exception.
- Close never lost or doubled: not met (HIGH, SIGKILL, `_hold` ordering).
- The suites were not run, so test results are not verifiable.

## Tests

The NoLookTests would pass on the old code, since the old code never looked. PlantedTests prove fencing and field validation, not harm prevention beyond the guard. `test_next_task_a_gap_task_that_cannot_close_ends_the_run_blocked_after_the_first_closed` asserts the HIGH behaviour as intended, so it needs inverting along with the fix.

## Implicit decisions

- The gap task is a FEATURE S task with one criterion per gap.
- Run-wide usd, count and tokens stay cumulative across gap tasks.
- The first close is emitted as `more:true` rather than dropped.
- The look is a single non-thinking call capped at 1024 tokens.
- A failed look leaves the run closed as it was.

## Not checked

- cli.py's `--no-look` hunk and docs/map/ops-3.md.
- The exam grader's and TUI's handling of `more:true`.
- Running the test suites.

**Noticed:**
- `complete_retrying` has no cost check across its retries.
- The gap task's close may mislabel "first_in".
- `unfinished()` and the terminal-event readers (`why`, `last_run_of`, smithbench) don't know about `more:true`.
