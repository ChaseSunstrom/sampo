---
id: T-8899
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T16:44:21Z
updated: 2026-12-03T06:16:40Z
asked: verbatim
inferred_deps: [T-0217, T-3761, T-6803, T-8376, T-8620]
inferred_why: T-0217: named in its request; T-3761: named in its request; T-6803: named in its request; T-8376: named in its request; T-8620: named in its request
---
# BATCH_CAP follows the recorded batch failure rate
## Raw request
> FEATURE: BATCH_CAP follows the recorded batch failure rate
> CONTEXT: T-8877, the user 2026-11-30: "research features and things from all top harnesses/plugins, and add wants/needs from them to sampo? in all aspects". Three grounded reports (merge throughput, harnesses, Claude Code plugins) are saved as research note rivals-20261130. Already built and not refiled: best-of-N lane race, messageable background agents, headless auto-approve, sandbox tiers, waves, shape-cull bisection, stacked and live trains, affected-test gate, merge-tree clash prediction, re-review of the fix delta. Duplicates linked, not refiled: review-verdict reuse (T-8620, T-8607, T-8177), a global agent cap (T-7018, T-8376, T-7920), WorktreeCreate/Remove hooks (T-5459, T-5452, T-6803), semantic recall (T-3761), usage-limit failover (T-6403, T-5646), instincts with confidence (T-0217, deferred).
> CONTEXT: Rival: Mergify's batch sizing math. lanes.py:6113 BATCH_CAP is fixed at 4. Derive it from the recent train failure rate (larger when trains pass, smaller when they bisect), bounded 1..8. @plugin/lib/sampo/lanes.py
> DONE-WHEN: the cap grows under a low recorded failure rate and shrinks under a high one :: python3 plugin/tests/run.py test_lanes -k batch_cap_rate
## Interpretation
Reading 1 (chosen): lanes.BATCH_CAP (fixed 4, the most related S tasks `brief --ready` puts in one batch host, used in lanes._batch_ready) becomes a cap derived from the recorded failure rate of past batch hosts: a new pure lanes.batch_cap(outcomes) maps the last 20 host outcomes (done = pass, blocked = fail) to 1..8, and lanes.recorded_batch_cap(p) reads them from the briefs that carry meta batch; fewer than 5 recorded hosts keeps BATCH_CAP (4). Reading 2 (ruled out): size the live land train (train._land_trains, --batch) from train bisect rates; ruled out because T-5848 made the live train deliberately uncapped, and lanes.py BATCH_CAP names the host batch, which is what the request points at.
## Assumptions (confidence)
## Acceptance criteria
- [ ] the cap grows under a low recorded batch failure rate and shrinks under a high one, stays 4 with fewer than 5 recorded hosts, and is always 1..8 — verify with `python3 plugin/tests/run.py test_lanes -k batch_cap_rate`
- [ ] _batch_ready groups at most the derived cap of related tasks per host (a cap of 2 makes hosts of 2, not 4) — verify with `python3 plugin/tests/run.py test_lanes -k batch_cap_ready`
## Non-goals
## Approach (options → choice → why)
Option 1: pure batch_cap(outcomes) with linear rule cap = floor(8 - 14*rate) clamped 1..8 (rate 0 gives 8, 0.25 gives 4 as today, 0.5 gives 1), plus recorded_batch_cap(p) over load_briefs hosts, _batch_ready takes the cap as a parameter; likely outcome: small, testable, no ledger change. Option 2: use-what-exists: read land_train/lane_train_shape_cull ledger events as the failure signal; likely outcome: land_train only records landed lanes and the cull events count parked lanes, not host outcomes, so the rate would not describe batch hosts. Option 3: do-less: only add the env override or raise the constant to 6; fails if: it does not follow any recorded rate, so the DONE-WHEN is not met. Option 4: log a new batch_outcome ledger event at each host close and read that; fails if: it needs hooks in close paths (cross-cutting) while the briefs already hold host status. Choice 1 (80%): host brief status is already the record, no new write path, and OWN_CAP in the plan gate still refuses an oversized host.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write failing tests in plugin/tests/test_lanes.py: class BatchCapRate with batch_cap_rate cases on lanes.batch_cap (0 of 20 failed gives 8, 5 of 20 gives 4, 10 of 20 gives 1, 3 outcomes gives 4, clamped 1..8) and a recorded_batch_cap case on a temp project with done and blocked hosts (meta batch); and batch_cap_ready on _batch_ready with a patched cap of 2  <- CURRENT
2. [ ] In plugin/lib/sampo/lanes.py near BATCH_CAP (line ~6673): keep BATCH_CAP = 4 as the no-data default; add batch_cap(outcomes) (pure, last 20, min 5, floor(8 - 14*rate), clamp 1..8) and recorded_batch_cap(p) (load_briefs hosts with meta batch, status done = pass, blocked = fail, newest by updated), fail-safe to BATCH_CAP on any error
3. [ ] Make _batch_ready use recorded_batch_cap(p) once per call instead of the constant; run the new tests and python3 plugin/tests/run.py test_lanes, then sampo check --affected
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes -k batch_cap_rate` → ✗ exit 1 · run.py: no test matches test_lanes with -k batch_cap_rate [ran] [world c30dcdb9a4] (2026-12-03T06:16:40Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k batch_cap_ready` → ✗ exit 1 · run.py: no test matches test_lanes with -k batch_cap_ready [ran] [world c30dcdb9a4] (2026-12-03T06:16:40Z)
## Log
- 2026-11-30T16:44:21Z created
## Follow-ups captured
