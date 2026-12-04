**Verdict:** changes needed. AC1 and AC2 are met by the code. The bound's clear-at-unit-end is documented and tested, but no production path calls it, so the tests pass only because they call the helper by hand.

## lens: intent
- MEDIUM — plugin/lib/sampo/lanes.py:9968, 9984-9986, 10008 — `_pm_yield_clear` says "never a unit's end", while the `ship_yield` docstring says the stamp clears at each unit's end. No production caller exists, so once spent the bound persists while ships keep arriving; the verify then runs its units beside ships (the T-4718 cut) until a gap longer than one ship_life. Fix: pick one rule. If clear-at-unit-end, call `_pm_yield_clear` at the unit boundary in `_pm_pass` (lanes.py:10200) and remove the contradicting docstrings. If not, fix the docstring and drop the manual clears. Confidence: CONFIRMED (doc/code mismatch); the runtime effect is PLAUSIBLE. Siblings: test_pm_yield_bound.py:90, 122.
- LOW — plugin/tests/test_pm_yield_bound.py:90-92 — the unit-end clear is asserted via a helper that production never calls, so AC1's "next unit" wording is checked on a path that does not run in production. Fix: drive the clear through `_pm_pass` or a unit-boundary test. Siblings: none found (grepped `_pm_yield_clear`).
- LOW — plugin/lib/sampo/serve.py:1635-1656, 1729, 1934 — the serve.py hunks (pid+ticks identity for `_Adopted`) serve no step in Files vs steps. Release.py and train.py hunks are also unnamed there, though they feed AC2. Fix: map each hunk to a step, or split it out. Siblings: none.

## lens: adversary
- Destructive sinks cleared. release.py:711 `rmtree(tmp)`: `tmp` is a fresh `mkdtemp` 0700 dir, never input-derived. A Mock would make rmtree raise TypeError (nothing deleted); "" gives a swallowed FileNotFoundError. release.py:1951 `reset --hard head`: `head` is commit-tree's hex output, empty on failure; git refuses `""`, the return is unchecked, and `wt` is the ship's scratch tree.
- LOW — plugin/lib/sampo/release.py:1588-1589 (`_phase` via `_claim_phase`) — `suppress(Exception)` on `_claim_phase` leaves a hand ship's claim at "prepare" after a lock timeout, so a testing hand ship is not yielded to. Fix: retry as `_mark_phase_file_retry` does, and log the miss. Siblings: train.py:3714.

## lens: edge
- LOW — plugin/lib/sampo/train.py:3714-3722, 4052 — after three lock failures the phase file stays unnamed, so the ship reads as not testing and the verify runs beside its suite. This is documented fail-open. Fix: log a ledger line when the retry is exhausted. Siblings: none.

## lens: performance
NUMBERS: none: the yield runs in the detached verify, not a hook or request path. Per 5 s poll it adds one locked meta read and write plus one marker and phase-file read. A full wait is about ship_life/5, roughly 4,800 polls at most. No before/after measurement was recorded.

## Acceptance criteria
- AC1 (bound across passes, execv, respawn): met by code (lanes.py:9975-10028, test lines 73-106). Not run: the test command was not executed (read-only).
- AC2 (no yield outside suite/rerun): met by code (train.py:3695-3699, release.py:1596-1606). Test lines 108-115 cover prepare/wait/hold/gates/finish/None. Not run.
- AC3 (single ship waits, existing tests hold): not verifiable from the code; the test command was not run.

## Implicit decisions
- Stamp lives in project meta.json, read and written under the project lock.
- Age uses wall clock; the spent sum uses the monotonic clock and includes lock wait.
- A stamp older than one ship_life is treated as dead.
- A capped store refreshes the stamp, so the bound persists while ships keep arriving.
- A hand claim with no phase counts as testing.
- A train ship with an unnamed phase file reads as not testing.

## Not checked
- Did not run the three test commands or the full suite.
- Did not read the serve.py hunk bodies or `_Adopted.wait` in full.
- Did not read the checklists file.
- Did not check the pre-existing unguarded `read_meta` at lanes.py:10005.

Noticed: the unit-end clear is asserted in test_pm_yield_bound.py but never run in production (this is the MEDIUM above); lanes.py:10005 `c.read_meta(p)` in `contends()` is unguarded, so a CorruptState would propagate into `_pm_pass`.
