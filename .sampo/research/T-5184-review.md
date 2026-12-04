**Verdict:** changes needed. Two MEDIUM findings, no HIGH. I could not run the tests (read-only tools here), so everything below is from reading the code.

## lens: intent: changes needed
- MEDIUM — plugin/lib/sampo/moondraw.py:86 — `log_event` caps top-level lists at 200 (core.py:4216, `cap_payload` 4219-4228, applied at core.py:4295). Picks 201+ are returned but never recorded. Repro: seed 201 kept `new` moons, `draw(p,1,201)` logs 200, then `draw(p,2,201)` returns the unrecorded moon that gen-1 already returned. Fix: write picks in chunks of at most 200 events, or refuse n above the cap. CONFIRMED. siblings: moonscale.py:2018, 2024, 2027 (promote's `draws + spent`; `spent` is unbounded, pre-existing).
- LOW — moondraw.py:24, 83 — a dry run still creates `moons/` and `.draw.lock`, because the lock is taken before the `dry_run` check. Fix: skip makedirs and the lock when `dry_run`. CONFIRMED. siblings: none found.

## lens: edge: changes needed
- MEDIUM — moondraw.py:83 vs moonscale.py:1957, 1969, 2027 — draw holds only draw_lock; promote holds only store_lock. Promote reads `_drawn` at 1969 but logs its picks at 2027, after paid LLM calls. Interleaving: promote reads drawn (M absent), draw picks M and logs gen-N, promote logs M too. M lands in moonshot.md and in gen-N, and `_drawn` keeps the later block. Fix: take draw_lock inside promote's store_lock (draw never takes store_lock, so no cycle) and re-read `_drawn` under it before writing. PLAUSIBLE (interleaving from code, not run). siblings: none found (grepped `moons_drawn`: moondraw.py:86, moonscale.py:2018, 2024, 2027).

## lens: adversary: ok
No subprocess, env, hook or auth surface. The lock path comes from `moonscale._dir`, and no untrusted input reaches a sink.

## Acceptance criteria
- Up to n, new/partial, leads first, tier/wild, grids alternate: met (moondraw.py:50-80; tests Pick, Runout).
- `moons_drawn` with gen-N under draw_lock: met (moondraw.py:83-86).
- Second draw, promote and `_drawn` skip them: not met for n above 200, nor for a concurrent promote (findings above).
- Draw completes while store_lock is held: met by code (no store_lock on the draw path; test Locks).
- Built moon never drawn: met (moondraw.py:58-59; test Eligible).
- Dry run records nothing: met for the ledger; the lock file is still created (LOW).
- `python3 plugin/tests/run.py test_moons_draw`: not verified (not run).

## Implicit decisions
- `new` and `partial` weigh equally; a moon with no grounding row waits until ground runs.
- A moon in no family leads its own; unknown tier ranks last; missing wild counts as 0.
- Titles are cut to 160 characters in the return value only.
- Negative or non-int n/gen raise; bool is refused; n above the pool size is not an error.
- `fmmoondraw` is an fm-prefixed shim under the T-2742 convention, not a new name.

## Not checked
- Tests not run; promote's LLM path; the `--max` CLI path (no caller in the diff); whether `c.plain` strips escape sequences from titles; MASTER.md and map-doc lines beyond the grep at MASTER.md:228.

**Noticed:** moonscale.py:1978-1984: promote's `spent` list is unbounded and shares the 200-entry cap (pre-existing). The builder's lens pass is missing, per the brief.
