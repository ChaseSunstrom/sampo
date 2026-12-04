**Verdict:** approve with nits. No HIGH or MEDIUM finding survives. I did not run the tests (read-only, no shell), so the AC is judged by reading the code and tests.

## lens: self
- LOW — serve.py:1411 — the post-write `_start_cold_read` is not counted against COLD_READS_PER_PASS, so one `_fill_plans` call can start up to 8 reads (4 cold-only via serve.py:1350 plus 4 written heads that still have a cold gap). Batch size is bounded (PLAN_MANY_MAX=8, serve.py:1004), so this is not unbounded, and the path predates this diff. Fix: reword the AC to "at most COLD_READS_PER_PASS cold-only starts", or share one counter. Confidence: medium. Siblings: lanes.py:7243 (_plan_refusal calls _rival_spawn with no cap).

## lens: intent
- LOW — test_serve.py:3288-3397 — the AC checks `_rival_spawn` call counts (internal state), not that a planned task leaves the queue (the user's observable). Fix: add an assertion that the task is no longer held after the read lands, or accept it as is. Siblings: none found.

## lens: adversary
- LOW (PLAUSIBLE) — serve.py:1444-1448 — `_cold_read_heads` counts a False return against the cap. False comes from lanes.py:7209-7210 (OSError on claim) or 7217-7219 (Popen OSError), and False never sets `_COLD_READS`, so the same head retries every pass. Scenario: the first 4 heads hit a persistent claim OSError, and cold-only heads 5-6 never start. Reproducer (not run): stub `second.claim_mark` to raise OSError for the first four ids, then count `_rival_spawn` calls for ids 5-6 (expect 0). Fix: count only True returns. Siblings: lanes.py:7243.

**Destructive sinks, cleared:**
- serve.py:1779, 1783 (`c.kill_group` in `_start_in_lane`): a Mock, None, 0, 1, -1 or "" fails `safe()` (killsafe.py:29), so nothing is signalled and only `proc.kill()` on the stub runs. A real Popen pid is signalled only if recorded or a child (killsafe.py:70-79). Our own pid and group are refused (killsafe.py:94-96, 120). Residual: a recorded pid reused after reap (killsafe.py:24), pre-existing and outside the diff.
- serve.py:2574 (`_stop`): same helper, same clearance.
- serve.py:2027 (`os.unlink` in `_handoff_take`): the path is fixed (serve.py:1972-1973). Removal happens only when `_read_handoff` returned state with pid == getpid (serve.py:1996) or the owner check passed (serve.py:2024). Cleared.
- The brief's line numbers (1772, 1776, 2020, 2567) are stale. The current lines are 1779, 1783, 2027, 2574.

## Acceptance criteria
- AC1 (one read from the fill pass; a second pass within PLAN_RETRY starts none; at most 4 per pass; fillable heads still go to the model call): met by reading, five tests at test_serve.py:3288-3397. Not verified by running `run.py test_serve -k cold_read`.
- The builder's point (uncapped post-write start): not a behaviour defect. It is a wording gap against the AC as literally written (see the self LOW).
- The stale premise: trunk's T-8057 loop in plan_heads is already removed by this diff. The earlier suspected MEDIUM (fill-failed or refused heads lose their cold start) is dismissed: serve.py:1350 passes every non-written head, including the failed and refused ones (1370-1371, 1378-1379, 1408-1409).

## Implicit decisions
- The cap counts failed attempts (serve.py:1447-1448).
- `_COLD_READS` is keyed by (root, task id), and only a True start sets it.
- Reads start before the model call for non-written heads (serve.py:1350).
- The read is local and time-boxed to 240 s (lanes.py:7194).
- Cost at scale: a stuck task starts at most one read per 1800 s. Eighteen stuck tasks means about 864 detached local reads a day per project, if each keeps returning empty. Whether the read falls back to a paid model is unverified.

## Not checked
- Test execution; `_plan_group` and `_plan_backlog` callers (multiple groups per pass would multiply the cap); checklist lines 251-343; `second.claim_mark` internals beyond the cited lines.

**Noticed:** pid reuse in `killsafe._STARTED` after reap (killsafe.py:24) is worth its own task. The T-8057 loop removal means heads planned by plan_heads' own call are not started in that pass; this looks unreachable in practice, since `_written_plan` writes scope only (serve.py:1180).
