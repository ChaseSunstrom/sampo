# T-7047 review, round 1 (sampo:fm-reviewer, read-only)

Verdict: changes needed. No CRITICAL or HIGH findings. Four MEDIUM: stage-deadline censoring, selfgate replay starvation, cut verify criteria shown red, unrequested ship default.

## intent
- MEDIUM breaker.py: stopped runs dropped from history, so a stage that is always cut never gets a higher limit. Fix: the run after a stop gets FACTOR x its secs.
- MEDIUM selfgate.py replay: v1 gets remaining() after v0 spent the budget (floor 1 s). Fix: each half gets half the stage limit.
- MEDIUM lanes.py verify cut criteria red with result None (briefed to fix criteria that never ran). Verified: the left <= 0 branch predates this change; captured as T-7085.
- MEDIUM release.py ship default 600 s caps the affected run sized to 1500 s. Fix: default covers AFFECTED_CEIL.
- LOW test_breaker: deadline test calls stop() itself, no real cut through a caller. Captured as T-7086.
- LOW test_breaker: the tail test asserts the n argument, not bytes read.

## adversary
- MEDIUM lanepilot.py _accept: subprocess.run kills only the accept, grandchildren survive. Fix: own session, kill the group (pilotsig._kill_group).
- Destructive sinks cleared (fd-relative deletes, killsafe guards).

## edge
- MEDIUM breaker.py tip(): TimeoutExpired unhandled; recover crashes, resume loses its event. Fix: catch TimeoutExpired and OSError, return None.
- MEDIUM breaker.py check reads only TAIL=5000 lines: a ledger busier than that between recovers under-counts (fail open). Recorded decision (safe direction, no false trip); the criterion names the tail bound.
- LOW breaker.py Deadline uses time.time. Fix: time.monotonic.

## Acceptance criteria (by reading)
- Trip: met. NoFalseTrip: met (usage_limit raises before guard, so EXEMPT_CAUSES is defensive only).
- Deadline: default and p90 met; next-item-goes-on not met for selfgate (refuses; fail-closed decision).

## Noticed
- EXEMPT_CAUSES never reaches the ledger in practice (lanes.py raises before guard). Harmless.
- breaker_trip is logged on every refused recover, so the ledger grows while a loop continues. Bounded by recover calls.
- NUMBERS not in the diff: measured on a 236,835-line ledger, 20 calls each: history(land) 3.64 ms, _recoveries 3.46 ms, tip via git log 2.87 ms.
