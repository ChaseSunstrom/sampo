---
id: T-8896
type: FEATURE
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T16:44:21Z
updated: 2026-12-03T06:11:50Z
asked: verbatim
inferred_deps: [T-0217, T-3761, T-6803, T-8376, T-8620]
inferred_why: T-0217: named in its request; T-3761: named in its request; T-6803: named in its request; T-8376: named in its request; T-8620: named in its request
---
# Review order by predicted first-pass probability
## Raw request
> FEATURE: Review order by predicted first-pass probability
> CONTEXT: T-8877, the user 2026-11-30: "research features and things from all top harnesses/plugins, and add wants/needs from them to sampo? in all aspects". Three grounded reports (merge throughput, harnesses, Claude Code plugins) are saved as research note rivals-20261130. Already built and not refiled: best-of-N lane race, messageable background agents, headless auto-approve, sandbox tiers, waves, shape-cull bisection, stacked and live trains, affected-test gate, merge-tree clash prediction, re-review of the fix delta. Duplicates linked, not refiled: review-verdict reuse (T-8620, T-8607, T-8177), a global agent cap (T-7018, T-8376, T-7920), WorktreeCreate/Remove hooks (T-5459, T-5452, T-6803), semantic recall (T-3761), usage-limit failover (T-6403, T-5646), instincts with confidence (T-0217, deferred).
> CONTEXT: Rival: Uber SubmitQueue orders by pass probability. redfirst.py is a switch (WINDOW=20, RED_MIN=10), not a model, and gatemap.py:148 predict has no lane pass rate. Record each lane's first-pass verdict with its features (kind, tier, files, builder model), and order review so lanes likely to pass land first. @plugin/lib/sampo/gatemap.py @plugin/lib/sampo/lanepilot.py
> DONE-WHEN: gatemap predicts a lane's first-pass rate from recorded verdicts, and the review queue puts a likely pass ahead of a likely fail :: python3 plugin/tests/run.py test_gatemap -k pass_rate
## Interpretation
Reading 1 (chosen): gatemap gets pass_rate(feats, rows), a smoothed first-pass probability from recorded verdicts (outcomes._first_finish joined to each brief's kind, tier, file area, builder model), and lanepilot._awaiting orders the lanes awaiting review by it, likely passes first. Reading 2 (ruled out): a trained model or a new ledger event per verdict, because the finish events already hold every verdict, and a count table is enough at this volume. Also not T-8895 (shortest predicted job first): that orders by cost, this by pass odds.
## Assumptions (confidence)
## Acceptance criteria
- [ ] gatemap predicts a lane's first-pass rate from recorded verdicts (a kind and tier that passed more scores higher than one that failed more, no history gives 0.5) — verify with `python3 plugin/tests/run.py test_gatemap -k pass_rate`
- [ ] the review queue (lanepilot._awaiting) lists a likely-pass lane ahead of a likely-fail lane queued earlier, and ties keep brief order — verify with `python3 plugin/tests/run.py test_lanepilot -k pass_order`
## Non-goals
## Approach (options → choice → why)
Option 1: gatemap.first_pass_rows(p) joins briefs to outcomes._first_finish into feature rows; gatemap.pass_rate(feats, rows) averages Laplace-smoothed rates (pass+1)/(n+2) over each matched feature value, prior 0.5; lanepilot._awaiting stable-sorts its result by -pass_rate. likely outcome: a likely pass lands first, no new storage, small. Option 2: use-what-exists: reuse redfirst.WINDOW switch logic; likely outcome: it is a per-class on/off switch with no per-lane score, so it cannot order lanes. Option 3: do-less: only add pass_rate to gatemap predict output without touching the queue; fails if: the review queue still goes in brief order, so DONE-WHEN is unmet. Option 4: logistic regression over features; fails if: too few lanes per feature and heavy code for a count-table gain. Choice 1 (80%): smallest change that meets both halves of DONE-WHEN and uses recorded verdicts directly.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Write red tests: test_gatemap.Gatemap.test_pass_rate_* (seed finish events and briefs of two kinds, one mostly passing and one mostly failing, assert pass_rate order, the 0.5 prior and smoothing) and test_lanepilot test_pass_order_* (two awaiting lanes, the earlier one a likely fail, assert the likely pass is listed first and equal scores keep order); run both red  <- CURRENT
2. [ ] In plugin/lib/sampo/gatemap.py add first_pass_rows(p) (briefs from c.load_briefs joined to outcomes._first_finish, imported lazily; features kind=type, tier, area=first two path parts of the scope or touched files, model=meta model if set) and pass_rate(feats, rows) with Laplace smoothing; keep the module docstring current
3. [ ] In plugin/lib/sampo/lanepilot.py _awaiting: compute rows once, stable-sort out by -gatemap.pass_rate(features of b, rows), guarded so an error in the score leaves brief order; run test_gatemap, test_lanepilot, add a CHANGELOG line, then sampo check --affected
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_gatemap -k pass_rate` → ✗ exit 1 · run.py: no test matches test_gatemap with -k pass_rate [ran] [world c30dcdb9a4] (2026-12-03T06:11:50Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k pass_order` → ✗ exit 1 · run.py: no test matches test_lanepilot with -k pass_order [ran] [world c30dcdb9a4] (2026-12-03T06:11:50Z)
## Log
- 2026-11-30T16:44:21Z created
## Follow-ups captured
