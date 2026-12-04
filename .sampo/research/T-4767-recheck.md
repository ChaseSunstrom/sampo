**Verdict:** approve. The three fixes address my earlier findings. I found nothing blocking. I read the code at the new commit but could not run `git diff` or any tests, since I have no Bash tool, so the builder's 551 and 349 passing counts are unverified.

## lens: edge
Your three questions:
- **Readmit cannot add a lane twice, or one that is merged or parked.**
  - A lane is in `held` only when `sort` or `recheck` kept it out of `ready`. `recheck` removes it from `ready` when it adds it to `held`. `sort` discards it from `held` before it appends to `ready` or `parked` (train.py:2023-2035). So a lane is never in `held` and `ready` at once, and never in `held` and `parked`.
  - A lane merged by hand or closed meanwhile is filtered out by the `awaiting_merge(p, now, 0, fresh=True)` intersection (train.py:2062). It stays in `held`, which is harmless.
  - `readmit` runs only when `held` is non-empty and a train has run or a held lane was named. This is at most one `load_briefs` plus a few git calls per train.
- **The tip is re-read, so a moved lane is re-checked, not trusted.**
  - `tip(b)` runs `rev-parse` on each call (train.py:1979), and `readmit` reloads the briefs.
  - A lane that moved since being held fails `_unchecked` as "older than its last commit" or "no run". It stays held, and `sort` re-judges it at the new tip. `tested` is set from the new tip.
- **`check_cut_timeout` cannot be stale.**
  - Its only writer is the cut-off write at train.py:3120. It overwrites the key every time, and `None` removes it.
  - It is in `_CHECK_KEYS`, so the "tip moved" wipe at train.py:3090 clears it too.
  - The hold reads it only when `check_state` is not green, `check_tip` equals the tip, and the state is cut-off.
  - The regex captures digits, optionally with a fraction. The text comes from `cli.deadline_line`, which prints `{bigger:g}`, so nothing unsafe reaches the command line.
  - A lane cut off before this change has no key, and the line falls back to 1200. That equals `deadline_line`'s own advice (`2 * 600`) for a default run, so it names a larger limit.
- **The cut-off held line is accurate.** It names `--timeout N`, says to run it in the background, and notes the 10-minute foreground cap.

## lens: operator
- LOW — train.py:2093-2096 and train.py:1869 — a lane named `--first` that is still held prints `_first_state`'s catch-all, "not a finished lane waiting on a merge here (its state can't be told…)". `_first_state` does not know about `held`. That is misleading, because the held line already said why. Fix: pass the lane's hold line as `why` (for example `why = reason if t in held`), or have it print "held: check not green". Cosmetic. Confidence: high (read from the code).

The accept line now includes `--audit LENS HOW RESULT` (train.py:2730-2731). That closes my earlier LOW.

## lens: maintainer
- LOW — the "named `--first` while held" branch of `readmit` has no test of its own, as the builder said. A test would use `--first T` on a lane held at the start, with its run made clean before the first loop pass.

## Not checked
- I did not run the tests.
- I did not read the new test code at the new commit.
- I did not check for merge conflicts with T-4851 on `_check_hold` and `_run_check`.

## Remaining
No fixes are required. The `_first_state` wording and the missing `--first` test can be nits or a capture.

**Noticed:** `_first_state` has no way to say "held by its check", so any held lane named `--first` gets the generic catch-all line.
