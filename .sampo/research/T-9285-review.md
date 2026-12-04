**Verdict:** changes needed. One MEDIUM budget overrun during drain, and a LOW log-line defect. Point (a) is not a defect as stated. Point (b) is real.

**Point (a), carried merge dropped, tid left in `unlanded`:** Not a defect as stated. The next pass prunes the tid at serve.py:2376 unless `finished_lanes` still lists it, and explicit dependents stay held by `open_deps`. A narrow residual is in the LOW finding below.

**Point (b), print before refusal:** Real. The print at serve.py:2118-2119 runs before `_exec_self()` at 2120. A refused exec returns False, so stdout shows "re-exec onto new code" beside the refusal.

## lens: intent: changes needed
- MEDIUM — serve.py:2363 — drain does not subtract `to_merge` from `room`, and the start block is not gated by `draining`; new lanes start while merges are queued and the carry lands them over `--max` — subtract `len(to_merge)` in both `room` formulas and skip starts while draining — PLAUSIBLE (read, not run) — siblings: serve.py:2488. Repro: n=2, max=2; A merging, B finishes into `to_merge`, C starts during drain, handover; the new image lands A, B, C (3 > 2). ReexecDrain (test_serve.py:3157) cannot catch it because n equals the task count.
- LOW — serve.py:2118-2119 — the success line prints before the exec outcome is known, so a refused re-exec still logs "re-exec onto new code" — print after `_exec_self()` returns True, or label the line as an attempt — CONFIRMED (read) — siblings: none found in diff.

## lens: adversary: incomplete
- Sinks cleared: serve.py:2010 (fixed handoff path, owner/pid checks); serve.py:2583 (killsafe refuses non-int and pid ≤1, and foreign pids).
- Not cleared: serve.py:1762 and 1766 (`kill_group` in test-reached paths) were not read.
- No findings in the lines read.

## lens: edge: changes needed
- LOW — serve.py:2464 — if `_reexec_due` flips False after the merges were cancelled (control pin moved back), `to_merge` is never landed or cleared in this image, and the loop breaks at `not live and not merging` — land `to_merge` again when draining clears — PLAUSIBLE — siblings: none found in diff.

**Acceptance criteria:**
- AC1 (ReexecDrain, queued merges cancelled and carried): code present (serve.py:2356-2361, 2464-2473); test not run, so not verifiable.
- AC2 (ReexecIdle): met by reading (handover at 2464 no longer needs live sessions); test not run.
- AC3 (one "re-exec onto new code" line naming sessions and carries): met on the success path (2118-2119); also printed on refusal (see LOW above).
- AC4 (test_serve and test_parallel green): not verifiable; not run.

**Implicit decisions:**
- Re-exec is taken as soon as the change is seen, even with new starts in flight.
- Queued merges are carried, not run, in the old image.
- Idle runs re-exec on a code change.
- `handed` is true when only `to_merge` is non-empty (serve.py:3050).
- `_reexec_due(pin0)` is evaluated on every loop pass (serve.py:2356).

**Not checked:**
- serve.py:1762 and 1766 (sinks).
- No tests run.
- The builder's lens pass is missing, so it is not recorded as clean.
- Second-image interaction with `--max` beyond the trace above.

**Noticed:**
- `_reexec_due` now runs every loop pass, not only with live sessions; check its cost.
- Add a ReexecDrain case where n is smaller than the task count, to catch the budget overrun.
- Clarify what `unlanded` means for carried tids, since they are pruned by timing rather than by a merge.
- Noticed: none beyond these.
