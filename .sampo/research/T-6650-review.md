**Verdict:** approve with nits. Two LOW/MEDIUM defects are in code this diff touches; no HIGH or CRITICAL findings. I did not run the tests.

## lens: intent
- MEDIUM — plugin/tests/test_lanes.py (CheckSkip), test_train.py:67 (nested_start), test_close_gates.py (CloseGates), test_serve.py (pane) — the T-3451…T-3674 regression tests were not written red-first, per the logged decision, so none is shown to fail before the fix — write each red on the parent sha, or record the gap as unverified — confidence high — siblings: none found
- LOW — plugin/lib/sampo/*.py (9 hunks) — none of the source hunks touch serve.py, lanes.py or run.py, so the pane and CheckSkip tests cannot be shown to catch the escape they name — name the code path each test guards, or drop the claim — confidence medium — siblings: none found

## lens: adversary
- Destructive sinks cleared: pilotsig.py:289/309/312 and serve.py:1733/1737/1981/2528. killsafe refuses non-int pids, pids ≤1 and pids this process did not start, and _read_handoff checks pid, owner, mode and regular-file type first. A Mock pid of 1 or 0 is refused, so no killpg reaches the user's processes. No findings.

## lens: edge
- ok. run.py:148-150 `_env` reads SAMPO_ then FOREMAN_, so the slot logic (cpu_slot) survives the mirror. nested_start is not traced in full.

## lens: operator
- ok. The added work is a few os.environ lookups per hook call, negligible at any scale. No speed claim is made, so no measurement is needed.

## lens: maintainer
- LOW — plugin/lib/sampo/hooks.py:2346-2361 — `waited` takes the FOREMAN_LOCK_WAIT value when only that is set, and the finally block then writes it to SAMPO_LOCK_WAIT, so a name that was never set now persists in the process env. Repro: set FOREMAN_LOCK_WAIT=10, unset SAMPO_LOCK_WAIT, call hooks._fm_inline, then check "SAMPO_LOCK_WAIT" in os.environ (True after the diff, False before). The test at test_lock_wait.py:126-130 does not catch it. Fix: save and restore each name separately, and add an assertion for the leak. Confidence high. Siblings: none found in the diff's hunks (not swept repo-wide).
- LOW — plugin/tests/test_core.py:2656-2676 — the READ regex is a presence check, so it passes while callcards.py:1860-1883 still reads SAMPO_CARDS and SAMPO_CARD_ORIGIN with no FOREMAN fallback. Fix: assert the read itself, or add the fallback. Confidence high. Siblings: callcards.py:1860, callcards.py:1883.

## Acceptance criteria
- T-3451, T-3453, T-3455, T-3466, T-3497, T-3654, T-3674: not verifiable from the code (tests not run; criterion asks for a red-first test, which the log says was not done).
- T-3472: partly met. The fallbacks are in; the test that checks them is weak (finding above).

## Implicit decisions
- SAMPO_ takes precedence over FOREMAN_ in every fallback.
- The pilotsig default stays "on".
- The FOREMAN name is derived by slicing SWITCH rather than written out.
- The regex test is the guard for the SAMPO_ read class, and it misses reads through constants.

## Not checked
- Test runs; nested_start and cpu_slot not traced in full; pane and CheckSkip bodies not traced; past-findings files and the full touched bodies not swept; no repo-wide sibling grep beyond the summary's.

**Noticed:**
- callcards.py:1860-1883 SAMPO_CARDS / SAMPO_CARD_ORIGIN reads need the FOREMAN fallback (separate task).
- The T-3451…T-3674 batch lacks red-first evidence; a follow-up task could backfill it.
