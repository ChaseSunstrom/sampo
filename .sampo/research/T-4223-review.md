## Verdict: changes needed

I verified everything below by reading code, ledger and task files. I have no shell here, so I did not run any test suite.

## lens: intent

- HIGH — plugin/lib/sampo/bigview.py:71-72 — `time_min` and `turns` are always 0 on a real tree, and 0 is printed where the truth is unknown.
  - Cause: `_tree` sums `k.meta["minutes"]` and `k.meta["attempts"]`, but nothing writes those keys to a brief. `cli.py:996` puts them in `logged`, which `mutate` sends to the ledger event (`cli.py:101`) and `outcomes.record_close` sends to `closes.jsonl` (`outcomes.py:1053`).
  - Evidence: `Grep '^(minutes|attempts):'` over state/projects/foreman-4a056f/tasks finds 0 files. The only brief-meta writer is `predict_minutes` and `predict_attempts` (cli.py:4224). T-4221's frontmatter shows only the predict_* keys.
  - Result: criterion 3 ("time, turns") is not met. `_line` prints "0 min · 0 turns" and `record_close` writes 0 into big.jsonl. The test only asserts that the keys exist (test_big_turn.py, `test_big_status_shows_n_of_m…`).
  - Fix: read `task_done` events' `data.minutes` and `data.attempts` for the child ids, and show "unknown" when there is none.
  - Verified: by grep and reading. Not run.

## lens: edge

- MEDIUM — hooks.py:1487-1493, 1498 — The 8 h budget runs from the first hold and is never reset.
  - `first` persists in `g["big"][id]` in the gate file. After 8 h, every tree change returns "past its time budget: report where it stands once, then stop". The "continue" and "landed" modes can never fire again.
  - A user who returns after the first hold the evening before gets that message on the first state change of the new day.
  - Fix: reset `first` when the tree has been quiet for a while, or measure from the last `big_hold` event.
  - This bears on your first uncertain point: the loop is bounded, one forced turn per distinct hash, but after the budget it is not released.
  - `d` keeps only the last hash, so A→B→A re-reports A.
- MEDIUM (PLAUSIBLE) — hooks.py:1457-1470 — `_big_hold` ignores the `FOREMAN_DRIVE_TASK` scope that `_drive_push` honours (hooks.py:5099).
  - An `sampo run` session scoped to one child of a big task is not a "oneoff" (hooks.py:4679), so the hold can tell it to "take up T-sibling".
  - The `ready` list includes the active child itself, and `ready[0]` is the lowest id, which may be a different child.
  - The marker is project-wide in `g`, so the first session to stop uses up the hold for all of them.
  - Fix: return None when `FOREMAN_DRIVE_TASK` is set, and exclude the active child from `ready`.
- LOW — bigview.py:49 and 174 (`!= "done"`, `== "done"`) disagree with hooks.py:1475 (`CLOSED`). With a dropped child the status says "2/3 · wave 3" and never "all in", while the hook says "every child is done, so finish". Fix: treat `dropped` the same way in both.
- LOW — hooks.py:1472 sorts children by string id, while bigview.py:28 uses `id_num`. T-10000 sorts before T-9999, which affects which child is named as ready.
- LOW — hooks.py:1488: a non-numeric `FOREMAN_BIG_HOLD_S` raises `ValueError` on every Stop. It is caught and written to the error log each time, never surfaced.
- Cycle: `_layers` terminates because a stack check returns 1, and nothing is dropped. A cycle of planned children gives `ready=[]` and the hold returns None silently.

## lens: operator

- MEDIUM — bigview.py:6 — `import hashlib` at module top.
  - `core._big_segment` imports bigview on every `state_dict` call (core.py:5959), including when no big task exists. That adds hashlib and OpenSSL, about 2 ms of CPU per hook, which core.py:47-49 (T-3577) avoids on purpose.
  - Fix: use `c.sha1` as hooks.py does (hooks.py:1481), and skip the bigview import when no brief has a big tier.
- Hook cost with no big task focused: no extra file reads. `_big_hold` returns after `active_brief` plus a dict over the already-loaded briefs (hooks.py:1469). Cheap, but build `byid` after the tier check.
- No hook path reads all briefs fresh or an unbounded file. `forecast_task` takes the loaded `briefs`.
- `cost_known` is true whenever the cache is non-empty. A child newer than the cache shows 0 spend (bigview.py:73).

## lens: maintainer

- LOW — bigview.py:197-205 — `record_close` appends with no `c.lock`, unlike `outcomes.record_close` (outcomes.py:1054). Two simultaneous closes of the same tree can write the row twice. A torn line with no newline would swallow the next row, which contradicts the comment at bigview.py:185. Fix: wrap the check and append in `c.lock(p.dir)`.
- LOW — big.jsonl is write-only. Nothing reads it except the dedupe, yet the docstring says it is "the history the next estimate can read" (`estimate` uses `forecast_task`). The close hook at cli.py:1003 is only tested by calling `record_close` directly (test_big_turn.py:168), not through `sampo task done`.
- LOW — Criterion 2 says the hook "stays inside its time budget", but no test times it. The quiet tests prove the hold string is absent. The paired positive test proves the setup would otherwise hold, so that part is sound.

## Your other questions

- **Hold looping with the drive:** no loop. The hold only runs when `_drive` is silent, and it fires once per hash. While tools keep running, `_drive` repeats and the hold may never get a turn.
- **`-k` filters:** `-k turn` matches the module name, so it runs all 13 tests. The other two filters are narrower, and the criteria still prove what they name.

## Lenses

- Clean: adversary. The hold text contains only ids and counts.
- Changes needed: intent, edge, operator, maintainer.

## Acceptance criteria

1. Hold once per tree state, one report: met in the tests; not run here.
2. Drive off or paused gives no hold, hook inside its time budget: quiet met; time budget not verifiable.
3. Status shows n of m, time, turns, cost against the estimate: **not met** for time and turns.
4. Hook suites stay green: not verifiable, I did not run them.

## Implicit decisions

- The once-per-state marker is project-wide, not per session.
- The budget starts at the first hold.
- Dropped children count as done in the hook but not in status.
- Cost is the cached 90-day figure in tokens.

## Not checked

The tests (no shell); the `sampo task finish` close path; the status line at width.

**Noticed:** none
