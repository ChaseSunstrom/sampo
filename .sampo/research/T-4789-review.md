**Verdict: changes needed.** I found no deadlock or BLOCKER, but there is one MEDIUM logic regression (e), one MEDIUM test-flake risk, and three smaller items.

**Deadlock and starvation walks (run.py:197-245, 494-558).** I found no case where every run declines a free slot.
- **1 gate + 1 builder:** the gate takes while more than one slot is free and leaves the last to a builder holding none. A builder already holding a slot is not "entitled", so the gate takes the last slot.
- **2 gates:** the one holding at least its share refuses only for a waiter below its own share, so the waiter takes. A run holding none never refuses (`held.get(me) < own` returns False).
- **Verify + gate:** the verify holds none and the gate holds none, so the verify defers (:205-207). The gate never defers, so it takes. Once the gate holds one slot, the verify takes its first.
- **Dead waiter:** the marker is removed on the next scan, and `seen`/`stuck` are forgotten.
- **Stuck waiter holding a marker:** `_over_share` stops waiting for it after FAIR_STUCK. The low run's yield is capped by LOW_MAX, and a deferring run by `defer`, as before.

**Findings**

- MEDIUM — run.py:205-207, 286-289 — (e) reopens the T-3614 race. `_holds_a_slot` reads slot files, so a builder whose only slot just ended holds none for that instant.
  - Case: the gate holds 2 and the builder holds 1. The builder's job ends, and its sleeping thread wakes within 250 ms. It sees "holds none", the gate holds some so `_prio_first` is False, and it is not behind. It races the gate for the freed slot.
  - Ten builders with one slot at a time each get that race at every turnover, so the gate gets about 1/(k+1) of freed slots. That is the original T-3614 starvation.
  - Fix: use an in-process held counter that stays "holding" for about 1 s after release. That is also one syscall scan cheaper per pass.
- MEDIUM — test_run_lend.py:726-745 — the Stream tests assert on wall time from real subprocesses, each importing a large `run` module.
  - Thresholds: `longest < 1.5 s`, `lost < 4.0` (observed 0.9–1.8, margin about 2x), and priority `mean > 3.6` (new 3.80–3.96, old up to 3.46). Poll lag and import time under a loaded merge gate eat 0.2 of the mean.
  - Fix: the Gate unit tests already pin the decisions deterministically. Make the scenarios assert on recorded decisions instead. Wrap `_over_share` and `_take` to log (held, free, result), then assert no refusal while the gate holds fewer than ORDINARY-1, and that a waiter's first take comes within N passes. The "off" scenario's `left == "[]"` is deterministic and fine.
- LOW — run.py:208, 218-221, 750-780 — SAMPO_SLOT_FAIR=0 does not restore pre-T-4688 behaviour.
  - Rules (d) and (e) and the `-s` marker stay on. cpu_slot always passes `order, n`, so the "old rule" branch of `_builder_waiting` is dead outside tests.
  - Fix: gate (d)/(e) on `fair_on()`, or say in the docs that the switch covers only the share.
- LOW — run.py:243-244 — the closing counter is asymmetric. LEFT_SHARE counts the whole sleep without rechecking `_free_slot`, while the other two reasons do. Each decline counts about 100 ms even if the waiter took the slot in 1 ms, and the union across threads can read "fair share 120 s of 120 s". Fix: recheck `_free_slot` after the sleep for all reasons, or count passes.
- LOW — run.py:271-277 — `merged_spans` never shrinks when spans are disjoint, which is always the case for one waiting thread (each `began` comes after the previous end). Past 2048 spans, every append re-sorts the whole list and the list keeps growing. Fix: coalesce on append when `start - last_end < 0.5 s`.
- LOW — test_run.py:764-766 — `test_the_summary_line_carries_it` greps the source text instead of exercising the line. Fix: format a summary with a fake `left`.

**Item 2.** A prio gate holding 1 with a builder holding none and one free slot is refused at :534-540. This is deliberate; the docstring keeps the half-pool share only against a priority waiter. The refusal is bounded by the FAIR_MAX 120 s window, then FAIR_COOL 300 s (:213, 421-434), so the gate is kept low at most about 29% of the time.

**Item 3.** Holders come from real flocks, so stale pid files don't count. Own threads are excluded by pid at :506 and :767. `_prio_first` does not exclude the caller, but it is only called by non-prio runs, which hold no prio marker.

**Acceptance criteria.** (a), (b), (c), (e) and (f)'s structure are met per the Gate and LeftNote unit tests and the code reading. (d) is met in code. The scenario numbers (429 s to 88 s and the others) are not verifiable from reading. Off-switch exactness is not met.

**Implicit decisions:**
- A gate also means a non-priority full-suite holder with a second suite queued.
- Small runs are identified by the `-s` marker suffix, set by the process's first waiting class.
- A pass that fails to take after a decline is billed for the whole sleep.

**Not checked:** docs/map/files-lib-5.md, test_slots.py, and the numbers from any run.

**Noticed:**
- `_waiter_pids`, `_holds_a_slot`, `_prio_first` and `_free_slot` each rescan all n+2 slot files per pass per waiting thread. Take one snapshot per pass.
- Each cpu_slot call restarts `defer`, so a persistently marked prio waiter holding none can hold every non-prio class for 300 s each time.
