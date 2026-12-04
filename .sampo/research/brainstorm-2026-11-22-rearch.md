# Brainstorm 2026-11-22: re-architecture for speed, cost, one-shot lanes (T-6036)

Request (verbatim): "run a brainstorm on how we can improve speed, performance, quality, less turns/reviews, more one shots, and super cheap, but for ideas that would require re-architecting, instead of minor improvements to the current system, if they're actually better"

Run: sampo ideas, 8 lenses (approaches, bold bets, simplicity, performance, reliability, blind spots, one-shot lanes, cost floor) x 2 rounds + 3 deepen (land, scheduling, review) → 240 distinct ideas (research/brainstorm-20261122-182420/ideas.md). Clustered into 17 re-architecture clusters; each grounded by an fm-recon read of MASTER.md and the code (file:line in the task log).

Baseline (measured 2026-11-22): tokens per landed lane lead 465k, builder 778k, reviewer 293k; lead 4,686 turns/24 h at 180k cache read each; 1.64 review rounds/lane; done→landed 67.5 min; no push to main for 2 days; briefs ≤8k land first-time 93%, >16k 48%.

| # | Cluster | Grounding (what exists) | Value | Effort | Risk | Mark |
|---|---|---|---|---|---|---|
| H | No-lead pipeline: Sampo launches builders headless; pilot runs review → fix → re-review → accept; lead wakes only on exceptions | pilotsig.spawn/returned + lanepilot.pilot already review and accept without the lead; changes → a line to the lead (pilotsig.py:365); headless runner pilotsig._headless capped 2 live; fix round T-5707 in a lane | 5 | L | med (spend loops: $ and round caps) | BUILD (slate 5) |
| E2 | One reviewer child returns all lenses over one cached diff | auditrun.run: one claude -p per lens, PARALLEL=3, each re-reads brief + up to 40k diff | 5 | M | med (lens independence) | BUILD (slate 4, after D, kill test first) |
| D | Typed child protocol: replies through one schema (prompt text + parser generated), regex only as counted fallback | callcards._model_step already schema-validates local replies; reviewers return markdown parsed by auditrun.parse regex while the format lives in cli._REVIEW_OUT (the T-6028 drift) | 4 | M | low | BUILD (slate 2) |
| E1 | Pilot picks lenses by DEPTH_LENSES + touched paths; verdict cache by diff hash + lens + prompt version | lanepilot.lenses_for ignores lanes.DEPTH_LENSES; no verdict cache | 4 | S | low | BUILD (slate 3) |
| U | Self-detection: no-verdict is an exception, verdict_rate check, unshipped files a task; later a heartbeat lane | selfcheck.CHECKS level-triggered with unshipped (SHIP_H 2 h) that only tells the lead; lanepilot.py:154 turns a missing verdict into "changes needed", hiding parse loss | 4 | S | low | BUILD (slate 1) |
| G | Brief size as a type: refuse >8k builder briefs at plan time, print the split | lanes.py:5372 only warns | 3 | S | low | BUILD (slate 6) |
| S | Push hold: behaviour diff per commit, timing once over the range | selfgate.gate already diffs guard verdicts; the hold benches per commit (_push_hold:415) | 3 | S | low | BUILD (slate 7, after T-6031) |
| M | Evidence-based stage deletion: join gate refusals and findings to outcomes, cry-wolf table | backtest.py, outcomes.calibration_rows exist; no gate→outcome join, no per-stage holdout | 3 | M | low (read-only first) | BUILD (slate 8) |
| A | Two refs (hot/cert) and a timer push of the newest certified sha | push already a ref move of a verified sha (T-3666, T-5938); the 66 min was 20 direct commits re-judged, fixed by T-6031 | 2 | M-L | med | SKIP: T-6031 removes the measured cause |
| B | One resource broker with priorities and progress leases | suite slot is a plain flock; T-6032 adds preemption | 3 | L | high (5 pipelines' locks) | DEFER: only if inversions recur after T-6032 |
| C | Test certificates keyed by dependency closure | premise false: run cache already keys classes by observed read footprint (runcover) | 2 | S | low | DEFER: measure per-class misses by origin first |
| K | New merge model (bare trunk + pre-receive, speculative queue, AST merge driver) | live landing already merges at once, verifies behind; conflicts were not today's measured pain | 2 | L | high | SKIP |
| P | Full suite on the LAN box | nothing remote today; cache is local | 2 | L | med | DEFER: after C shows CPU is irreducible |
| F | Separate actor writes red acceptance tests for every lane | fm-reproducer exists for FIX only | 3 | L | med (brittle tests, bakes in half-requests) | DEFER: after D/E show intent misses come from criteria |
| T | Trivial-lane `sampo patch` path | no verb; small S tasks already batch (lanes.py:4206) | 2 | M | med (gate hole) | SKIP: few trivial lanes |
| R | Builder context precompute (sibling exemplar, repo oracle, warm sessions) | cards and outline exist; exploration share of 778k unmeasured | 3 | L | med | DEFER: measure exploration share first |
| I | Resident hook/CLI daemon | Rust sampo-fast already answers silent PreToolUse calls; p95 29-42 ms | 2 | L | high (guard fail mode) | DEFER: measure Python fall-through share first |
| O | One SQLite state store | ledger is hash-chained JSONL, briefs are state; T-5791 is unrelated | 1 | L | high | SKIP: measured pain is lead turns, not store contention |

Slate in value-for-effort order: U, D, E1, E2, H, G, S, M (one L: H).
Expected effect if the slate lands: lead relay turns per lane → near 0 (H), reviewer tokens per lane roughly halved (E1+E2, gated by the recall kill test), no silent verdict loss (U, D), fewer >8k briefs failing first time (G), ship hold minutes not an hour (S with T-6031), gates that never change an outcome named for removal (M).
