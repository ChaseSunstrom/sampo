## Verdict
Changes needed. This is a read-only review, and I could not run any tests.

## lens: adversary
- HIGH — plugin/lib/sampo/smith.py:650 (`_unprovable_why`) with plugin/lib/sampo/recall.py:572 (`failure_signature`) — A model that never did the work can get a criterion waived. The signature drops directories, and the guard only needs a shared program basename plus an unquoted failure line. Input: the criterion is `python3 -m pytest tests/test_new.py` and the model never creates the file. The baseline output says "ERROR: file or directory not found: tests/test_new.py". The probe `python3 -m pytest nope/test_new.py` gives the same signature and shares `pytest`. Its text does not repeat the output line, so the quote check passes. `python3 check.py` against a missing `check.py` works the same way, since the Errno 2 signature matches `python3 /nope/check.py`. — Refuse when the criterion's own failure line names a missing project path or file. Also refuse when the signature matches only after paths are stripped. Better, require the probe to fail on a trivial scratch program that is not the criterion's target. — high
- MEDIUM — smith.py:650 (the quote check) — The quote check only compares the probe's command text. A probe that builds the line at run time (`--echo "AddressSanitizer: failed to mmap shadow$(printf ' memory at 0x7fff8000')"`) or runs a model-written script prints the line without containing it. — Compare the probe's captured output against the criterion's output after execution. Refuse any probe whose program is a file the model wrote this run. — medium
- MEDIUM — plugin/lib/sampo/core.py:3728 (`waive_ac`) and plugin/lib/sampo/cli.py:4366 — `waive_ac` skips `_refuse_failed_run`, which `check_ac` runs (core.py:3558). The CLI action `waive` has no check that it came from fm code, and that restriction exists only in a comment. Any caller can tick a red criterion with typed evidence and no probe. — Require a harness-only token. Alternatively, make `waive_ac` re-validate against the newest ran failure line. — medium
- MEDIUM — smith.py:175 (`_CANT_FAIL`) — The refusal is not complete. A segment is only recognised after the start of the string, `;` or `||`, never after `&&`. These all pass `_cant_fail`: `true && echo ok`, `cd . && echo ok`, `make && true`, `/bin/true`, `test 1`, `[ 1 ]`, `python3 -c pass`. — Add `&&` to the leading alternation. Add `/bin/true`, `test 1`, `[ 1 ]` and `python3 -c pass`. Add tests for each. — high
- Sound: `true`, `echo ok`, `…; exit 0`, `… | tail`, `:` and `|| true` are caught. The exemption for `&& exit N || exit 0` is correct.

## lens: operator
- MEDIUM — plugin/lib/sampo/cli.py:1059 — `own` counts any `[ran]` line, failed ones included. A waived criterion that also has a baseline failed `[ran]` line is therefore left out of fm's own "Not verified" list. The close can then print "Nothing needed from you: each criterion was proved by its own check" (cli.py:1092). Only Smith's own text lists the waiver. — Have `own` ignore criteria whose newest line is a waive record, and add a `waived` entry to `by_hand`. — medium
- LOW — smith.py:9295 (`_load`) — Refused probes are not journaled, so a resume resets the 6-probe `WAIVE_TRIES` budget. The 2-waiver cap resets on `--restart` while the brief keeps the earlier waivers. — Journal `waive_refused` records and replay them. Seed `run.waived` from the brief on a restart. — medium

## Acceptance criteria
1. Waive only after the probe fails the same way, and list it as not verified: partly met. The code path and listing exist, but the probe check is bypassable (see the HIGH finding). Tests not run.
2. A probe that passes or fails differently is refused, and a third waiver is refused: met in code for the cases covered. Not run.
3. The "true" refusal applies to every task type: not met for the `&&` and other forms above.
4. Neighbouring suites green: not verifiable from the code.

## Implicit decisions
- Signature equality ignores directories and numbers.
- A shared program is judged by its basename.
- The limits are 2 waivers, 6 probes and a 60 s timeout.
- The "already waived" reply counts as success.
- `_cant_fail` is applied only in `_piece`.

## Not checked
- test_code_loop_break.py (ForcedEdit tests).
- docs/map/ops-4.md.
- The cost of the `_lacks` prompt line per step.
- No tests were executed.

Noticed: `_cant_fail` runs only on criteria added in `_piece`. The first plan's `check_plan` is a separate path and may not share the same gaps.
