# T-8233 review (sampo:fm-reviewer, haiku, read-only)

Verdict: changes needed (no tool runs; read the brief and diff only).

## intent: changes needed
- MEDIUM: the ship work in the raw request (niced suite, load-aware slot cap, timeout naming unfinished classes, fold T-8208/8189/8159/8209) is not in this diff. Brief's chosen reading 1 covers the red classes only. Lead action: captured as T-8243.
- MEDIUM: criteria omit "fm ship exits 0 and origin/main has foreman/build's head". Lead action: not added here; the ship push is a run-level step (sampo run merges and gates), not a lane criterion. Reported as undone in the final line.
- LOW: MASTER.md fmkillsafe index line dropped the pid guarantee. Fixed: now "signals only int pids >1 it started…" (159 chars).

## adversary: incomplete (reviewer did not read the guard or call sites)
- Destructive sinks models.py:1431/1447/1452, moonscale.py:1787/2085, rune.py:1382: not touched by this diff (src.diff is MASTER, three cards, cardgap.py, tests). Pre-existing; not in scope.
- BASH_ENV: test_guard.py now expects a missing-file BASH_ENV case to be refused as pipe-shell. Lead probe (fmguard.check, scratch dir): every piped variant is still blocked; a file written and sourced via BASH_ENV with no pipe is allowed (None). fmguard.py is unchanged by this diff, and the agent can already run `bash script.sh`, so BASH_ENV adds no capability. Pre-existing behaviour, not introduced here.

## maintainer: changes needed (LOW)
- test_card_kinds drift test is one-way (asserts each EXAM_KINDS entry is in louhi.KINDS). Removing a kind still passes. Decision: accepted as designed (a card may name only kinds fm exam measures; a missing kind is a choice, not drift). The decision text "matches louhi.KINDS" was wrong and is corrected in the task log.

## edge, operator: not checked by reviewer (not required for tier normal with intent + adversary + maintainer).
