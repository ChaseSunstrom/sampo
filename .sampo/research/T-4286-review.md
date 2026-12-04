**Verdict** — changes needed.

## lens: edge
- HIGH — plugin/lib/sampo/train.py:1785 (with cli.py:6497-6506) — A red or cut-off check still records an evidence line (cli.py records it whatever the result), so `_affected_state` returns "fresh". Proof: the check goes red, then `sampo lane accept ID` is run again. State is "fresh", so `_accept_check` is skipped, `accepted_at` is set, the lane is queued first and a land starts, and the output says "queued … trains it first". The land's `sort()` then skips the lane through `_check_hold` (train.py:1259), and the reason reaches only land.log. Tests miss this because `test_accept_check.py` stubs the child and never records evidence. — Have accept read `check_state` at the current tip before `_affected_state`, or have `_affected_state` ignore failing (`✗`) lines. Add a test that uses real evidence recording. — high
- MEDIUM — train.py:1632, 1742, 1822 — `_check_hold` ignores newer green evidence. The remedy it prints ("run sampo check --affected --hold --evidence ID in the lane") leaves `check_state` red or cut_off at the same tip. The land keeps skipping the lane, and accept still says "queued". A flaky red can only be cleared by a new commit. — Let a newer green evidence line at the tip supersede the hold, or add `accept --recheck`. — high
- MEDIUM — train.py:1812, 1632 — If the check dies twice with no result, `st == "running" and tries >= CHECK_TRIES` makes accept refuse, yet `_check_hold` says "sampo lane accept ID starts it again". The lane is wedged and the message is false. — Reset `check_tries` when the pid is dead and report it plainly, or change the message. — high
- LOW — train.py:1726-1729 — A tip that moves mid-check clears `check_state`, `check_tip`, `check_pid` and `check_ticks`. It leaves `check_log`, `check_tries` and `check_failed`, and it never rechecks. A small gap exists before the green `_set_check`. — Clear all the keys and re-run accept for the new tip. — medium

## lens: adversary
- MEDIUM — train.py:1805-1819, 1676-1684 — Nothing locks the check, spawn, set sequence. Two simultaneous accepts both see no running state and both spawn a check in the same worktree. The log is overwritten and interleaved, the first pid is orphaned from meta, and the two green `_queue` calls race. — Claim `check_state=running` inside `cli.mutate` before spawning, or take a per-lane lock. — high
- LOW — train.py:1774-1777 — Repeated accepts append duplicate audit rows. — Skip a row that is already present. — medium
- LOW — `_scrub_env` — It misses the legacy FOREMAN_TEST_RUN_ID. `lane rm` does not kill the child, which runs up to 4 h and is then discarded at the tip compare. A green child may call `_queue` and start a land that dies when a main task is active. — Scrub the legacy variable and kill the check pid in `lane rm`. — medium
- Record corruption between a land and the check: not substantiated, since run ids are unique.

## lens: intent
- MEDIUM — train.py:1768, plugin/agents/fm-builder.md:29 — The brief tells builders to run `sampo check --affected --evidence ID` with no `--hold`. Their runs never name the four classes, so `--no-check` is refused for nearly every builder lane. The message "or drop --no-check: accept starts that check" is false for a fresh lane. Plain accept queues the lane without the classes, so T-4355 stays open for the common case. — Add `--hold` to the builder brief, or treat a fresh run that lacks the classes as stale in accept. — high

## lens: operator
- Cost is bounded: one niced check per tip, at most 2 tries, a 4 h wall. See the wedge findings above for how a lane is told it is held (land.log only).

## lens: maintainer
- LOW — cli.py:6482-6488 — The no-tests early return emits JSON without exit/cut_off/failed, so a failure becomes "red: no failing class recorded". `next_for` swallows errors with `except Exception: pass`. core.py, lanes.py, docs/map and test_macros.py are changed by no step. — Return the same keys and log the swallowed error. — medium

## Acceptance criteria
- 1: met.
- 2: met with stubs. The real red path conflicts (finding 1).
- 3: fresh run is met. `--no-check` is unreachable for builder-brief lanes.
- 4: not verifiable (I did not run the land and lane suites).
- 5: a started check holds the classes, but a fresh run bypasses them.

## Implicit decisions
- `CHECK_TRIES=2`.
- A 4 h wall.
- Flat `check_*` meta keys.
- The log is overwritten on each start.
- Liveness comes from /proc start ticks.
- A merge-commit tip is detected by parent count, and `since` is the meta base.

## Not checked
Test runs, real detached-process behaviour, and the guard/hook interplay.

**Noticed:** add a red-path test that records real evidence; change fm-builder.md:29 to use `--hold`.
