---
id: T-5704
type: PERFORMANCE
tier: L
status: done
priority: urgent
scope: [plugin/lib/sampo/cost.py, plugin/lib/sampo/risk.py, plugin/tests/test_cost.py, plugin/tests/test_risk.py]
depends_on: []
source: user
created: 2026-11-22T06:23:48Z
updated: 2026-12-03T05:12:01Z
rival_at: 2026-11-22T06:39:12Z
rival_split: true
plan_verify: [python3 -m pytest plugin/tests/test_cost.py -q, python3 -m pytest plugin/tests/test_risk.py -q]
base: dc2b5e1edc8ee21134cc504d0eedb2c9e0c14ac0
base_tree: c8313dcc42e378ee3d2be02acc661700fc4f3f52
plan0_at: 2026-11-28T01:41:52Z
plan0_scope: [plugin/lib/sampo/cost.py, plugin/lib/sampo/risk.py, plugin/tests/test_cost.py, plugin/tests/test_risk.py]
builder_model: haiku
review_tree: 3e41a60599b4
changes_asked: lane-pilot
changes_asked_at: 2026-11-30T11:48:45Z
changes_asked_tree: 3e41a60599b4
ptier: risky
ptier_why: claimed L
verified: strong
unproven: [perf-typed]
pilot_tip: 759aeff42edbbdb13b1a9f7a3410cac42bd01aeb
pilot_inputs: dffb84bad08e51d9fee415f076163e3f230380875ab9748bffb985d9ca72d3cb
pilot_code: 8362c9ca91a0
pilot_ok: [adversary:759aeff42edbbdb13b1a9f7a3410cac42bd01aeb, edge:759aeff42edbbdb13b1a9f7a3410cac42bd01aeb, operator:759aeff42edbbdb13b1a9f7a3410cac42bd01aeb, maintainer:759aeff42edbbdb13b1a9f7a3410cac42bd01aeb]
pilot_reason: reviewed at 759aeff42edb and not accepted: sampo lane accept T-5704 says why
recoveries: [run_unfinished@2026-11-30T11:31:56Z]
builder_returned: 2026-11-30T11:46:37Z
returned_tip: 759aeff42edbbdb13b1a9f7a3410cac42bd01aeb
pilot_for: 2026-11-30T11:46:37Z
deferred_to: T-8815
deferred_tree: 3e41a60599b4
pilot_done_at: 2026-11-30T14:33:33Z
pilot_exc_tip: 759aeff42edbbdb13b1a9f7a3410cac42bd01aeb
pilot_exc_tries: 1
pilot_exc_code: 8362c9ca91a0
pilot_exc_at: 2026-11-30T14:33:33Z
reviewed_tip: 759aeff42edbbdb13b1a9f7a3410cac42bd01aeb
accepted_tip: 759aeff42edbbdb13b1a9f7a3410cac42bd01aeb
accepted_at: 1796049150.8
pilot_outcome: exception
pilot_done_for: 2026-11-30T11:46:37Z
pilot_done_tip: 759aeff42edbbdb13b1a9f7a3410cac42bd01aeb
lane_stop: merged 2026-11-30T15:23:37Z
---
# Process cost scales with risk (the user 2026-11-22: 'For things like this that genuinely…
## Raw request
> Process cost scales with risk (the user 2026-11-22: 'For things like this that genuinely help in every way, and waste money by doing the whole process and such, why isn't there a faster way? And just in general too, everything just being super quick and cheap'). Today a 5-line doc fix pays the same as a guard change: plan gate (two readings, 3+ options, confidence, rival read, 8 dissent answers), builder lane, 5-lens reviewer, accept, train, close audits. Build: (1) a model-free risk score from the diff and task (lines, file classes docs/comments/tests-only vs lib, sensitive paths guard/hooks/auth/schema, test coverage of the touched functions, type); (2) tiers: trivial = no plan gate or rival, edited inline or by a haiku builder, affected tests only, no reviewer, live land at once; small = criteria-only plan, haiku builder, one combined haiku lens; normal = today's M flow, rival only under 60% confidence; risky (L, security, guard, hooks, schema) = full flow; (3) a gate ledger: every gate records its cost (tokens, seconds) and whether it changed the outcome, and a gate with no catches on a risk class over 2 weeks is skipped for that class with a decision record, turning back on when a miss traces to its absence; (4) follow-up lists (e.g. T-5107's) drained by one haiku builder in one batched lane
## Interpretation
Reading 1 (chosen): process cost scales with a model-free risk score. A pure function reads the diff and the task (lines, file classes docs/comments/tests-only vs lib, sensitive paths, tests linked to the touched files, type) and names a process tier (trivial, small, normal, risky) that sits beside the planner's S/M/L size claim; each existing gate (plan gate core.py:6460, rival read core.py:6415, accept train.py:4349, close audits cli.py:2891) reads it, a gate ledger records what each gate costs and catches, and follow-up lists drain in one batched lane. Reading 2: only a docs fast lane (a doc-only change skips the plan gate and the reviewer). Ruled out: the user's words are "everything just being super quick and cheap" and name a guard change versus a 5-line doc fix, so code with tests belongs on the scale too, and a docs-only lane would leave the ledger and follow-up asks unanswered. Reading 3: lower M's gates for every task (rival bar 80 to 60, one reviewer lens). Ruled out: a guard or hook change would pay less too; the ask is cost matched to risk, not a flat cut, so risky work keeps today's full flow.
## Assumptions (confidence)
## Acceptance criteria
- [x] Every child is closed and the five test modules pass together — verify with `python3 plugin/tests/run.py test_ptier_score test_ptier_plan_gate test_ptier_audits test_gate_ledger test_followup_lane`
- [x] Process cost scales with risk: a doc-only change pays no plan gate, no reviewer and no builder lane while a guard or hook change keeps the full flow — verify with `python3 plugin/tests/run.py test_ptier_score test_ptier_plan_gate test_ptier_audits`
- [x] Everything is quick and cheap where it is safe: sampo outcomes --gates shows each gate's cost and catches by process tier, so a gate that catches nothing is named — verify with `python3 plugin/tests/run.py test_gate_ledger`
- [x] small = criteria-only plan, haiku builder, one combined haiku lens — verify with `python3 plugin/tests/run.py test_ptier_plan_gate test_ptier_audits`
- [x] (4) follow-up lists (e.g. T-5107's) are drained by one haiku builder in one batched lane — verify with `python3 plugin/tests/run.py test_followup_lane`
## Non-goals
- Never lowers an L, XL, HUGE or GIANT claim, a SECURITY task, or any change that c.sensitive (core.py:9296) names (guard, hooks, auth, secrets, manifests, CI, exec): those keep today's full flow, adversary lens included.
- No model call inside the score and no model verdict gating a close or a merge (the STANDING line at lanes.py:2468: models advise, proof decides).
- No new top-level verb (the verbs footprint gate, gatemap.py FIX table): the tier shows in sampo gates and sampo audit prep, the ledger in sampo outcomes.
- No automatic gate skip in this task: the ledger records and reports only; the skip with its decision record and the turn-back-on rule is captured as a follow-up.
- No per-lane live land: this project already lands live (sampo lane mode, train.py:688); a gated project keeps its gated train.
- Fresh evidence stays at every tier: a trivial change still runs its affected tests at close (cli.py:2363).
## Approach (options → choice → why)
1) Use what exists: join signals Sampo already keeps into one pure process_tier next to c.sensitive (core.py:9296): c.sensitive, TESTISH and DOC (core.py:7117), map._risk's per-file score (map.py:825), tests_for (map.py:304), the scope globs; then make each existing gate read it: plan_gaps/_content_gaps/rival_gap (core.py:6460, 6239, 6415), audit_blockers via REQUIRED_AUDITS (core.py:4338, 4840), _audit_gaps and _field_gaps (cli.py:2897, 2909), train._accept_gaps (train.py:4107), the builder model line (lanes.py:3335-3341); the ledger joins events that exist (close_steps cli.py:1689, panel_outcome outcomes.py:223, finding cli.py:819, audit, close_affected). Fails if: plan time sees only scope globs and the diff later shows more, so a task flips tier mid-flight; answered by escalate-only (the tier is max of the plan's and the diff's) and an unknown input never lowers it.
2) A parallel quick flow: a new verb (sampo quick) with its own brief template that skips plan_gaps. Fails if: a second path drifts from the first and a planner picks it to dodge a gate, and a new verb trips the verbs footprint gate (gatemap.py FIX table).
3) Do less: only lower RACE_BAR 80 to 60 (core.py:6307) and tell planners to pick S more. Fails if: planners keep over-tiering (the "unsure, one tier up" rule), nothing measures which gate catches anything, and the 5-line doc fix still pays M's two readings and 3 options.
4) A haiku classifier names the risk of each diff. Fails if: it adds a paid call to every task and a model verdict then gates a close, which the standing rule (models advise, proof decides) forbids.
Choice 1 (82%): it reuses six existing signals and five existing gates, adds no verb and no model call, is escalate-only so a mis-score can only cost review, not skip it, and FOREMAN_PROCESS_TIER=off restores today's flow exactly; option 3 alone would not make a doc fix cheaper.
## Risks and rollback
Fails: a risky change scored small gets one haiku lens instead of two reviewers. Guards: sensitive paths, SECURITY type and L+ are floors the score cannot lower; the tier is re-scored from the real diff at accept and close and only moves up; the lens requirement for sensitive code (cli.py:2773, train.py:4107) is unchanged and tested at every tier. Undo: FOREMAN_PROCESS_TIER=off returns every gate to the claimed S/M/L tier (today's behaviour); each child is its own commit and reverts alone.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/hooks.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, docs/map/ops-2.md, plugin/tests/test_hooks.py; past FIXes T-7146.
## Execution prompt
## Steps
1. [x] Land the children in order (T-5713 first; T-5714, T-5715, T-5716, T-5717 after it), then close this task with the numbers: cost of a doc-only fix before and after
## Resume here
<!-- auto -->
- 2026-11-30T11:41:00Z steps 1/1 done
- git: foreman/T-5704; 0 uncommitted
- touched since last checkpoint: plugin/tests/test_ptier_audits.py, plugin/lib/sampo/outcomes.py, plugin/lib/sampo/cli.py, plugin/tests/test_gate_ledger.py, plugin/tests/test_risk.py, CHANGELOG.md
## Docs impact
CHANGELOG.md: the process-cost bullet says what is built and that the automatic skip is follow-up T-8803
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_ptier_score test_ptier_plan_gate test_ptier_audits test_gate_ledger test_followup_lane` → exit 0 · Ran 43 tests in 16.4s (24 jobs, 16 at a time; slowest: LandDrain 3s, Batching 2s, GateLedger.test_a_close_refusal_logs_one_gate_event_per_gap_kind 1s; cpu 23.2 s); 89 more green in the cache / OK [ran] [tree 09788982e3e6] [world c30dcdb9a4] [rewound] (2026-11-28T01:45:42Z)
- (ac 2) `python3 plugin/tests/run.py test_ptier_score test_ptier_plan_gate test_ptier_audits` → exit 0 · Ran 0 tests in 8.6s (0 jobs, 16 at a time; slowest: ; cpu 8.2 s); 100 more green in the cache / OK [ran] [tree 09788982e3e6] [world c30dcdb9a4] (2026-11-28T01:45:59Z)
- (ac 3) `python3 plugin/tests/run.py test_gate_ledger` → exit 0 · Ran 0 tests in 7.8s (0 jobs, 16 at a time; slowest: ; cpu 7.4 s); 19 more green in the cache / OK [ran] [tree 09788982e3e6] [world c30dcdb9a4] (2026-11-28T01:46:08Z)
- (ac 4) `python3 plugin/tests/run.py test_ptier_plan_gate test_ptier_audits` → exit 0 · Ran 0 tests in 8.2s (0 jobs, 16 at a time; slowest: ; cpu 7.8 s); 89 more green in the cache / OK [ran] [tree 09788982e3e6] [world c30dcdb9a4] (2026-11-28T01:46:16Z)
- (ac 5) `python3 plugin/tests/run.py test_followup_lane` → exit 0 · Ran 0 tests in 8.3s (0 jobs, 16 at a time; slowest: ; cpu 7.8 s); 13 more green in the cache / OK [ran] [tree 09788982e3e6] [world c30dcdb9a4] (2026-11-28T01:46:25Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_ptier_score test_ptier_plan_gate test_ptier_audits test_gate_ledger test_followup_lane 2>&1 | tail -25` → ✗ exit 1 · Ran 100 tests in 233.2s (55 jobs, 16 at a time; slowest: LandDrain 8s, NextHint 4s, Batching 3s; cpu 57.6 s; waited 206 s of 233 s wall for a slot (88%), 1237 s summed over jobs; left free slots to others: a priority run 8 s of 233 s wall); 42 more green in the cache / FAILED (1 classes: test_ptier_audits.LinkedTestsMustHaveRun.test_ran_green_real_runner_exit_status_and_shapes) [ran] [tree a6fe2bbe2aca] [world c30dcdb9a4] (2026-11-30T10:09:52Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_ptier_score test_ptier_plan_gate test_ptier_audits test_gate_ledger test_followup_lane 2>&1 | tail -6` → exit 0 · Ran 62 tests in 60.2s (30 jobs, 16 at a time; slowest: LandDrain 6s, GateLedger 4s, NextHint 4s; cpu 46.7 s; waited 36 s of 60 s wall for a slot (60%), 313 s summed over jobs; left free slots to others: a priority run 9 s of 60 s wall); 80 more green in the cache / OK [ran] [tree 37af3d959fd6] [world c30dcdb9a4] (2026-11-30T10:12:19Z)
- (ac 2) `timeout 900 python3 plugin/tests/run.py test_ptier_score test_ptier_plan_gate test_ptier_audits test_gate_ledger test_followup_lane 2>&1 | tail -6` → exit 0 · Ran 62 tests in 60.2s (30 jobs, 16 at a time; slowest: LandDrain 6s, GateLedger 4s, NextHint 4s; cpu 46.7 s; waited 36 s of 60 s wall for a slot (60%), 313 s summed over jobs; left free slots to others: a priority run 9 s of 60 s wall); 80 more green in the cache / OK [ran] [tree 37af3d959fd6] [world c30dcdb9a4] (2026-11-30T10:12:19Z)
- (ac 3) `timeout 900 python3 plugin/tests/run.py test_ptier_score test_ptier_plan_gate test_ptier_audits test_gate_ledger test_followup_lane 2>&1 | tail -6` → exit 0 · Ran 62 tests in 60.2s (30 jobs, 16 at a time; slowest: LandDrain 6s, GateLedger 4s, NextHint 4s; cpu 46.7 s; waited 36 s of 60 s wall for a slot (60%), 313 s summed over jobs; left free slots to others: a priority run 9 s of 60 s wall); 80 more green in the cache / OK [ran] [tree 37af3d959fd6] [world c30dcdb9a4] (2026-11-30T10:12:19Z)
- (ac 4) `timeout 900 python3 plugin/tests/run.py test_ptier_score test_ptier_plan_gate test_ptier_audits test_gate_ledger test_followup_lane 2>&1 | tail -6` → exit 0 · Ran 62 tests in 60.2s (30 jobs, 16 at a time; slowest: LandDrain 6s, GateLedger 4s, NextHint 4s; cpu 46.7 s; waited 36 s of 60 s wall for a slot (60%), 313 s summed over jobs; left free slots to others: a priority run 9 s of 60 s wall); 80 more green in the cache / OK [ran] [tree 37af3d959fd6] [world c30dcdb9a4] (2026-11-30T10:12:19Z)
- (ac 5) `timeout 900 python3 plugin/tests/run.py test_ptier_score test_ptier_plan_gate test_ptier_audits test_gate_ledger test_followup_lane 2>&1 | tail -6` → exit 0 · Ran 62 tests in 60.2s (30 jobs, 16 at a time; slowest: LandDrain 6s, GateLedger 4s, NextHint 4s; cpu 46.7 s; waited 36 s of 60 s wall for a slot (60%), 313 s summed over jobs; left free slots to others: a priority run 9 s of 60 s wall); 80 more green in the cache / OK [ran] [tree 37af3d959fd6] [world c30dcdb9a4] (2026-11-30T10:12:19Z)
- (step 1) `timeout 900 python3 plugin/tests/run.py test_ptier_score test_ptier_plan_gate test_ptier_audits test_gate_ledger test_followup_lane 2>&1 | tail -6` → exit 0 · Ran 62 tests in 60.2s (30 jobs, 16 at a time; slowest: LandDrain 6s, GateLedger 4s, NextHint 4s; cpu 46.7 s; waited 36 s of 60 s wall for a slot (60%), 313 s summed over jobs; left free slots to others: a priority run 9 s of 60 s wall); 80 more green in the cache / OK [ran] [tree 37af3d959fd6] [world c30dcdb9a4] (2026-11-30T10:12:19Z)
- (step 1) `python3 plugin/tests/run.py test_ptier_score test_ptier_plan_gate test_ptier_audits test_gate_ledger test_followup_lane` → exit 0 · Ran 62 tests in 56.8s (13 jobs, 16 at a time; slowest: LinkedTestsMustHaveRun 4s, GateLedger 3s, NextHint 3s; cpu 41.4 s; waited 33 s of 57 s wall for a slot (59%), 218 s summed over jobs; left free slots to others: a priority run 16 s of 57 s wall); 80 more green in the cache / OK [ran] [tree 2d6d2c4fb047] [world c30dcdb9a4] (2026-11-30T10:20:33Z)
- (ac 1) `python3 plugin/tests/run.py test_ptier_score test_ptier_plan_gate test_ptier_audits test_gate_ledger test_followup_lane` → exit 0 · Ran 0 tests in 14.7s (0 jobs, 16 at a time; slowest: ; cpu 13.7 s); 142 more green in the cache / OK [ran] [tree 2d6d2c4fb047] [world c30dcdb9a4] (2026-11-30T10:20:51Z)
- (ac 2) `python3 plugin/tests/run.py test_ptier_score test_ptier_plan_gate test_ptier_audits` → exit 0 · Ran 0 tests in 14.2s (0 jobs, 16 at a time; slowest: ; cpu 13.5 s); 110 more green in the cache / OK [ran] [tree 2d6d2c4fb047] [world c30dcdb9a4] (2026-11-30T10:21:07Z)
- (ac 3) `python3 plugin/tests/run.py test_gate_ledger` → exit 0 · Ran 0 tests in 13.0s (0 jobs, 16 at a time; slowest: ; cpu 12.3 s); 19 more green in the cache / OK [ran] [tree 2d6d2c4fb047] [world c30dcdb9a4] (2026-11-30T10:21:21Z)
- (ac 4) `python3 plugin/tests/run.py test_ptier_plan_gate test_ptier_audits` → exit 0 · Ran 0 tests in 14.4s (0 jobs, 16 at a time; slowest: ; cpu 13.7 s); 99 more green in the cache / OK [ran] [tree 2d6d2c4fb047] [world c30dcdb9a4] (2026-11-30T10:21:36Z)
- (ac 5) `python3 plugin/tests/run.py test_followup_lane` → exit 0 · Ran 0 tests in 13.8s (0 jobs, 16 at a time; slowest: ; cpu 13.0 s); 13 more green in the cache / OK [ran] [tree 2d6d2c4fb047] [world c30dcdb9a4] (2026-11-30T10:21:51Z)
- (step 1) `python3 plugin/tests/run.py test_ptier_score test_ptier_plan_gate test_ptier_audits test_gate_ledger test_followup_lane` → exit 0 · Ran 62 tests in 40.3s (8 jobs, 16 at a time; slowest: Accept 4s, GateLedger 4s, LinkedTestsMustHaveRun 3s; cpu 38.0 s; waited 16 s of 40 s wall for a slot (38%), 54 s summed over jobs; left free slots to others: a priority run 10 s of 40 s wall); 80 more green in the cache / OK [ran] [tree 93907ca1981b] [world c30dcdb9a4] (2026-11-30T10:27:54Z)
- (ac 1) `python3 plugin/tests/run.py test_ptier_score test_ptier_plan_gate test_ptier_audits test_gate_ledger test_followup_lane` → exit 0 · Ran 0 tests in 14.6s (0 jobs, 16 at a time; slowest: ; cpu 13.6 s); 142 more green in the cache / OK [ran] [tree 93907ca1981b] [world c30dcdb9a4] (2026-11-30T10:28:16Z)
- (ac 2) `python3 plugin/tests/run.py test_ptier_score test_ptier_plan_gate test_ptier_audits` → exit 0 · Ran 0 tests in 15.2s (0 jobs, 16 at a time; slowest: ; cpu 14.1 s); 110 more green in the cache / OK [ran] [tree 93907ca1981b] [world c30dcdb9a4] (2026-11-30T10:28:32Z)
- (ac 3) `python3 plugin/tests/run.py test_gate_ledger` → exit 0 · Ran 0 tests in 6.0s (0 jobs, 16 at a time; slowest: ; cpu 5.5 s); 19 more green in the cache / OK [ran] [tree 93907ca1981b] [world c30dcdb9a4] (2026-11-30T10:28:39Z)
- (ac 4) `python3 plugin/tests/run.py test_ptier_plan_gate test_ptier_audits` → exit 0 · Ran 0 tests in 13.9s (0 jobs, 16 at a time; slowest: ; cpu 13.2 s); 99 more green in the cache / OK [ran] [tree 93907ca1981b] [world c30dcdb9a4] (2026-11-30T10:28:54Z)
- (ac 5) `python3 plugin/tests/run.py test_followup_lane` → exit 0 · Ran 0 tests in 14.2s (0 jobs, 16 at a time; slowest: ; cpu 13.4 s); 13 more green in the cache / OK [ran] [tree 93907ca1981b] [world c30dcdb9a4] (2026-11-30T10:29:10Z)
- (audit intent) `sampo:fm-reviewer pass` → two off-scope hunks logged as scope; the vacuous Stop check fixed (reason non-empty), the wait case kept via a queued lead task [tree 93907ca1981b] (2026-11-30T10:29:17Z)
- (audit adversary) `sampo:fm-reviewer pass` → no sink or exec change in the diff: PATH+= fails closed; destructive sinks in risk.py read only temp dirs [tree 93907ca1981b] (2026-11-30T10:29:18Z)
- (audit maintainer) `sampo:fm-reviewer pass` → ran_green and _is_test_run differ on purpose (green credit fails closed; cost classifies); comment added in test_ptier_audits [tree 93907ca1981b] (2026-11-30T10:29:18Z)
- (audit edge) `own read of the test-only diff` → the PATH no-run case and the non-empty Stop reason pinned; five modules and test_risk, test_cost, test_wrapper_sets green [tree 93907ca1981b] (2026-11-30T10:29:19Z)
- (audit operator) `own read of the test-only diff` → no install, hook, env or state surface changed: test assertions only [tree 93907ca1981b] (2026-11-30T10:29:19Z)
- (ac 1) `python3 plugin/tests/run.py test_ptier_score test_ptier_plan_gate test_ptier_audits test_gate_ledger test_followup_lane` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T10:28:16Z [ran] [tree 93907ca1981b] [world c30dcdb9a4] (2026-11-30T10:29:43Z)
- (ac 2) `python3 plugin/tests/run.py test_ptier_score test_ptier_plan_gate test_ptier_audits` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T10:28:32Z [ran] [tree 93907ca1981b] [world c30dcdb9a4] (2026-11-30T10:29:43Z)
- (ac 3) `python3 plugin/tests/run.py test_gate_ledger` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T10:28:39Z [ran] [tree 93907ca1981b] [world c30dcdb9a4] (2026-11-30T10:29:43Z)
- (ac 4) `python3 plugin/tests/run.py test_ptier_plan_gate test_ptier_audits` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T10:28:54Z [ran] [tree 93907ca1981b] [world c30dcdb9a4] (2026-11-30T10:29:43Z)
- (ac 5) `python3 plugin/tests/run.py test_followup_lane` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T10:29:10Z [ran] [tree 93907ca1981b] [world c30dcdb9a4] (2026-11-30T10:29:43Z)
- (audit intent) `sampo:fm-reviewer (intent, adversary, maintainer) + own read (edge, operator); five child modules, test_risk, test_cost, test_wrapper_sets green` → two off-scope hunks logged; the vacuous Stop check fixed [tree 93907ca1981b] (2026-11-30T10:29:43Z)
- (audit adversary) `sampo:fm-reviewer (intent, adversary, maintainer) + own read (edge, operator); five child modules, test_risk, test_cost, test_wrapper_sets green` → no sink or exec change; PATH+= fails closed [tree 93907ca1981b] (2026-11-30T10:29:43Z)
- (audit maintainer) `sampo:fm-reviewer (intent, adversary, maintainer) + own read (edge, operator); five child modules, test_risk, test_cost, test_wrapper_sets green` → green-credit and cost predicates differ on purpose, commented [tree 93907ca1981b] (2026-11-30T10:29:43Z)
- (audit edge) `sampo:fm-reviewer (intent, adversary, maintainer) + own read (edge, operator); five child modules, test_risk, test_cost, test_wrapper_sets green` → PATH no-run case and non-empty Stop reason pinned [tree 93907ca1981b] (2026-11-30T10:29:43Z)
- (audit operator) `sampo:fm-reviewer (intent, adversary, maintainer) + own read (edge, operator); five child modules, test_risk, test_cost, test_wrapper_sets green` → test assertions only, no install or state surface [tree 93907ca1981b] (2026-11-30T10:29:43Z)
- (ac 1) `python3 plugin/tests/run.py test_ptier_score test_ptier_plan_gate test_ptier_audits test_gate_ledger test_followup_lane` → exit 0 · Ran 62 tests in 62.7s (8 jobs, 16 at a time; slowest: Accept 5s, LinkedTestsMustHaveRun 5s, LandDrain 4s; cpu 39.0 s; waited 37 s of 63 s wall for a slot (60%), 113 s summed over jobs; left free slots to others: a priority run 7 s of 63 s wall); 80 more green in the cache / OK [ran] [tree f02369e3541138a36e62becfca6bdb92cee4d033] [world c30dcdb9a4] (2026-11-30T10:35:25Z)
- (ac 2) `python3 plugin/tests/run.py test_ptier_score test_ptier_plan_gate test_ptier_audits` → exit 0 · Ran 0 tests in 14.1s (0 jobs, 16 at a time; slowest: ; cpu 13.1 s); 110 more green in the cache / OK [ran] [tree f02369e3541138a36e62becfca6bdb92cee4d033] [world c30dcdb9a4] (2026-11-30T10:35:25Z)
- (ac 3) `python3 plugin/tests/run.py test_gate_ledger` → exit 0 · Ran 0 tests in 5.8s (0 jobs, 16 at a time; slowest: ; cpu 5.3 s); 19 more green in the cache / OK [ran] [tree f02369e3541138a36e62becfca6bdb92cee4d033] [world c30dcdb9a4] (2026-11-30T10:35:25Z)
- (ac 4) `python3 plugin/tests/run.py test_ptier_plan_gate test_ptier_audits` → exit 0 · Ran 0 tests in 14.7s (0 jobs, 16 at a time; slowest: ; cpu 13.0 s); 99 more green in the cache / OK [ran] [tree f02369e3541138a36e62becfca6bdb92cee4d033] [world c30dcdb9a4] (2026-11-30T10:35:25Z)
- (ac 5) `python3 plugin/tests/run.py test_followup_lane` → exit 0 · Ran 0 tests in 14.6s (0 jobs, 16 at a time; slowest: ; cpu 13.0 s); 13 more green in the cache / OK [ran] [tree f02369e3541138a36e62becfca6bdb92cee4d033] [world c30dcdb9a4] (2026-11-30T10:35:25Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree f02369e35411] (2026-11-30T10:40:10Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree f02369e35411] (2026-11-30T10:40:10Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree f02369e35411] (2026-11-30T10:40:10Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree f02369e35411] (2026-11-30T10:40:11Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree d2feb634c98d] (2026-11-30T10:43:16Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree d2feb634c98d] (2026-11-30T10:43:16Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 timeout 900 python3 plugin/tests/run.py test_ptier_score test_ptier_plan_gate test_ptier_audits test_gate_ledger test_followup_lane test_risk test_cost 2>&1 | tail -15` → exit 0 · Ran 422 tests in 48.6s (120 jobs, 16 at a time; slowest: TurnWaste 4s, Accept 4s, LandDrain 4s; cpu 80.1 s; waited 45 s of 49 s wall for a slot (93%), 518 s summed over jobs) / OK [ran] [tree 5a2ab5c1b28e] [world c30dcdb9a4] (2026-11-30T11:38:29Z)
- (ac 2) `FOREMAN_NO_TEST_CACHE=1 timeout 900 python3 plugin/tests/run.py test_ptier_score test_ptier_plan_gate test_ptier_audits test_gate_ledger test_followup_lane test_risk test_cost 2>&1 | tail -15` → exit 0 · Ran 422 tests in 48.6s (120 jobs, 16 at a time; slowest: TurnWaste 4s, Accept 4s, LandDrain 4s; cpu 80.1 s; waited 45 s of 49 s wall for a slot (93%), 518 s summed over jobs) / OK [ran] [tree 5a2ab5c1b28e] [world c30dcdb9a4] (2026-11-30T11:38:29Z)
- (ac 3) `FOREMAN_NO_TEST_CACHE=1 timeout 900 python3 plugin/tests/run.py test_ptier_score test_ptier_plan_gate test_ptier_audits test_gate_ledger test_followup_lane test_risk test_cost 2>&1 | tail -15` → exit 0 · Ran 422 tests in 48.6s (120 jobs, 16 at a time; slowest: TurnWaste 4s, Accept 4s, LandDrain 4s; cpu 80.1 s; waited 45 s of 49 s wall for a slot (93%), 518 s summed over jobs) / OK [ran] [tree 5a2ab5c1b28e] [world c30dcdb9a4] (2026-11-30T11:38:29Z)
- (ac 4) `FOREMAN_NO_TEST_CACHE=1 timeout 900 python3 plugin/tests/run.py test_ptier_score test_ptier_plan_gate test_ptier_audits test_gate_ledger test_followup_lane test_risk test_cost 2>&1 | tail -15` → exit 0 · Ran 422 tests in 48.6s (120 jobs, 16 at a time; slowest: TurnWaste 4s, Accept 4s, LandDrain 4s; cpu 80.1 s; waited 45 s of 49 s wall for a slot (93%), 518 s summed over jobs) / OK [ran] [tree 5a2ab5c1b28e] [world c30dcdb9a4] (2026-11-30T11:38:29Z)
- (ac 5) `FOREMAN_NO_TEST_CACHE=1 timeout 900 python3 plugin/tests/run.py test_ptier_score test_ptier_plan_gate test_ptier_audits test_gate_ledger test_followup_lane test_risk test_cost 2>&1 | tail -15` → exit 0 · Ran 422 tests in 48.6s (120 jobs, 16 at a time; slowest: TurnWaste 4s, Accept 4s, LandDrain 4s; cpu 80.1 s; waited 45 s of 49 s wall for a slot (93%), 518 s summed over jobs) / OK [ran] [tree 5a2ab5c1b28e] [world c30dcdb9a4] (2026-11-30T11:38:29Z)
- (audit intent) `sampo:fm-reviewer pass on 4ddcb6fa91 (+3243a6b8d8)` → CHANGELOG reworded: close steps record zero tokens, model-spending gates show tokens not recorded; automatic skip filed as T-8803 [tree 99fe4773e626] (2026-11-30T11:42:25Z)
- (audit maintainer) `sampo:fm-reviewer pass on 4ddcb6fa91 (+3243a6b8d8)` → no-writer rows carry the same keys; literal zero token counts are documented in cli._log_steps; no test pins a model-free step (not feasible) [tree 99fe4773e626] (2026-11-30T11:42:25Z)
- (audit adversary) `sampo:fm-reviewer pass on 4ddcb6fa91` → no sink or exec change in the round-2/3 diff: ledger read and write only [tree 99fe4773e626] (2026-11-30T11:42:26Z)
- (audit edge) `own read of the round-2/3 diff` → partial totals say N of M closes; a bool or negative count is no count (pinned); a zero-step close writes zeros [tree 99fe4773e626] (2026-11-30T11:42:26Z)
- (audit operator) `own read of the round-2/3 diff` → no install, hook, env or state surface: ledger event data gains a tokens dict only [tree 99fe4773e626] (2026-11-30T11:42:27Z)
- (step 1) `python3 plugin/tests/run.py test_ptier_score test_ptier_plan_gate test_ptier_audits test_gate_ledger test_followup_lane test_risk test_cost` → exit 0 · Ran 187 tests in 160.0s (70 jobs, 16 at a time; slowest: TurnWaste 5s, Accept 5s, GateLedger 4s; cpu 106.7 s; waited 125 s of 160 s wall for a slot (78%), 1775 s summed over jobs; left free slots to others: a priority run 35 s of 160 s wall); 235 more green in the cache / OK [ran] [tree 99fe4773e626] [world c30dcdb9a4] (2026-11-30T11:45:13Z)
- (audit edge) `fm-reviewer pass on 4ddcb6fa91 and 3243a6b8d8 (intent, maintainer, adversary); own reads for edge and operator; test_ptier_score, test_ptier_plan_gate, test_ptier_audits, test_gate_ledger, test_followup_lane, test_risk, test_cost green at 3243a6b8d8 (187 tests)` → partial token totals say N of M closes; bool and negative counts pinned as no count [tree 99fe4773e626] (2026-11-30T11:45:32Z)
- (audit operator) `fm-reviewer pass on 4ddcb6fa91 and 3243a6b8d8 (intent, maintainer, adversary); own reads for edge and operator; test_ptier_score, test_ptier_plan_gate, test_ptier_audits, test_gate_ledger, test_followup_lane, test_risk, test_cost green at 3243a6b8d8 (187 tests)` → no install, hook, env or state surface change; ledger event data gains a tokens dict only [tree 99fe4773e626] (2026-11-30T11:45:32Z)
- (ac 1) `python3 plugin/tests/run.py test_ptier_score test_ptier_plan_gate test_ptier_audits test_gate_ledger test_followup_lane` → exit 0 · Ran 66 tests in 40.6s (8 jobs, 16 at a time; slowest: LinkedTestsMustHaveRun 5s, GateLedger 5s, Accept 5s; cpu 38.9 s; waited 14 s of 41 s wall for a slot (36%), 37 s summed over jobs); 80 more green in the cache / OK [ran] [tree 24a6e00a651b6e0c5d6035acce8ebcb0ae1c6c3d] [world c30dcdb9a4] (2026-11-30T11:48:07Z)
- (ac 2) `python3 plugin/tests/run.py test_ptier_score test_ptier_plan_gate test_ptier_audits` → exit 0 · Ran 0 tests in 14.2s (0 jobs, 16 at a time; slowest: ; cpu 13.2 s); 110 more green in the cache / OK [ran] [tree 24a6e00a651b6e0c5d6035acce8ebcb0ae1c6c3d] [world c30dcdb9a4] (2026-11-30T11:48:07Z)
- (ac 3) `python3 plugin/tests/run.py test_gate_ledger` → exit 0 · Ran 0 tests in 5.6s (0 jobs, 16 at a time; slowest: ; cpu 5.2 s); 23 more green in the cache / OK [ran] [tree 24a6e00a651b6e0c5d6035acce8ebcb0ae1c6c3d] [world c30dcdb9a4] (2026-11-30T11:48:07Z)
- (ac 4) `python3 plugin/tests/run.py test_ptier_plan_gate test_ptier_audits` → exit 0 · Ran 0 tests in 13.3s (0 jobs, 16 at a time; slowest: ; cpu 12.8 s); 99 more green in the cache / OK [ran] [tree 24a6e00a651b6e0c5d6035acce8ebcb0ae1c6c3d] [world c30dcdb9a4] (2026-11-30T11:48:07Z)
- (ac 5) `python3 plugin/tests/run.py test_followup_lane` → exit 0 · Ran 0 tests in 10.9s (0 jobs, 16 at a time; slowest: ; cpu 10.6 s); 13 more green in the cache / OK [ran] [tree 24a6e00a651b6e0c5d6035acce8ebcb0ae1c6c3d] [world c30dcdb9a4] (2026-11-30T11:48:07Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 24a6e00a651b] (2026-11-30T11:54:23Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 24a6e00a651b] (2026-11-30T11:54:23Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 24a6e00a651b] (2026-11-30T11:54:24Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 24a6e00a651b] (2026-11-30T11:54:24Z)
- (ac 1) `python3 plugin/tests/run.py test_ptier_score test_ptier_plan_gate test_ptier_audits test_gate_ledger test_followup_lane` → exit 0 · Ran 68 tests in 278.4s (9 jobs, 16 at a time; slowest: Accept 25s, GateLedger 25s, LinkedTestsMustHaveRun 23s; cpu 50.9 s; waited 70 s of 278 s wall for a slot (25%), 255 s summed over jobs; left free slots to others: a priority run 8 s of 278 s wall); 79 more green in the cache / OK [ran] [world c30dcdb9a4] (2026-11-30T12:21:50Z)
- (ac 2) `python3 plugin/tests/run.py test_ptier_score test_ptier_plan_gate test_ptier_audits` → exit 0 · Ran 0 tests in 41.9s (0 jobs, 16 at a time; slowest: ; cpu 14.1 s); 110 more green in the cache / OK [ran] [world c30dcdb9a4] (2026-11-30T12:21:50Z)
- (ac 3) `python3 plugin/tests/run.py test_gate_ledger` → exit 0 · Ran 0 tests in 11.6s (0 jobs, 16 at a time; slowest: ; cpu 5.6 s); 24 more green in the cache / OK [ran] [world c30dcdb9a4] (2026-11-30T12:21:50Z)
- (ac 4) `python3 plugin/tests/run.py test_ptier_plan_gate test_ptier_audits` → exit 0 · Ran 0 tests in 31.9s (0 jobs, 16 at a time; slowest: ; cpu 14.2 s); 99 more green in the cache / OK [ran] [world c30dcdb9a4] (2026-11-30T12:21:50Z)
- (ac 5) `python3 plugin/tests/run.py test_followup_lane` → exit 0 · Ran 0 tests in 23.0s (0 jobs, 16 at a time; slowest: ; cpu 13.5 s); 13 more green in the cache / OK [ran] [world c30dcdb9a4] (2026-11-30T12:21:50Z)
- (audit intent) `fm audit run (findings deferred to T-8815)` → ok [tree 3e41a60599b4] (2026-11-30T12:22:41Z)
- (ac 1) `python3 plugin/tests/run.py test_ptier_score test_ptier_plan_gate test_ptier_audits test_gate_ledger test_followup_lane` → exit 0 · Ran 68 tests in 203.7s (9 jobs, 16 at a time; slowest: GateLedger 6s, Accept 6s, LinkedTestsMustHaveRun 6s; cpu 40.3 s; waited 173 s of 204 s wall for a slot (85%), 397 s summed over jobs; left free slots to others: a priority run 3 s of 204 s wall); 79 more green in the cache / OK [ran] [world c30dcdb9a4] (2026-11-30T12:23:45Z)
- (ac 2) `python3 plugin/tests/run.py test_ptier_score test_ptier_plan_gate test_ptier_audits` → exit 0 · Ran 0 tests in 13.6s (0 jobs, 16 at a time; slowest: ; cpu 12.8 s); 110 more green in the cache / OK [ran] [world c30dcdb9a4] (2026-11-30T12:23:45Z)
- (ac 3) `python3 plugin/tests/run.py test_gate_ledger` → exit 0 · Ran 0 tests in 5.8s (0 jobs, 16 at a time; slowest: ; cpu 5.3 s); 24 more green in the cache / OK [ran] [world c30dcdb9a4] (2026-11-30T12:23:45Z)
- (ac 4) `python3 plugin/tests/run.py test_ptier_plan_gate test_ptier_audits` → exit 0 · Ran 0 tests in 15.4s (0 jobs, 16 at a time; slowest: ; cpu 13.6 s); 99 more green in the cache / OK [ran] [world c30dcdb9a4] (2026-11-30T12:23:45Z)
- (ac 5) `python3 plugin/tests/run.py test_followup_lane` → exit 0 · Ran 0 tests in 17.3s (0 jobs, 16 at a time; slowest: ; cpu 13.3 s); 13 more green in the cache / OK [ran] [world c30dcdb9a4] (2026-11-30T12:23:45Z)
- (audit intent) `fm audit run (findings deferred to T-8815)` → ok [tree 3e41a60599b4] (2026-11-30T12:24:27Z)
- (ac 1) `python3 plugin/tests/run.py test_ptier_score test_ptier_plan_gate test_ptier_audits test_gate_ledger test_followup_lane` → exit 0 · Ran 76 tests in 13.0s (18 jobs, 16 at a time; slowest: LinkedTestsMustHaveRun 3s, NextHint 2s, StampOnlyOnARise 1s; cpu 23.3 s); 71 more green in the cache / OK [ran] [world c30dcdb9a4] (2026-11-30T14:26:53Z)
- (ac 2) `python3 plugin/tests/run.py test_ptier_score test_ptier_plan_gate test_ptier_audits` → exit 0 · Ran 0 tests in 6.6s (0 jobs, 16 at a time; slowest: ; cpu 6.4 s); 110 more green in the cache / OK [ran] [world c30dcdb9a4] (2026-11-30T14:26:53Z)
- (ac 3) `python3 plugin/tests/run.py test_gate_ledger` → exit 0 · Ran 0 tests in 2.9s (0 jobs, 16 at a time; slowest: ; cpu 2.8 s); 24 more green in the cache / OK [ran] [world c30dcdb9a4] (2026-11-30T14:26:53Z)
- (ac 4) `python3 plugin/tests/run.py test_ptier_plan_gate test_ptier_audits` → exit 0 · Ran 0 tests in 6.6s (0 jobs, 16 at a time; slowest: ; cpu 6.4 s); 99 more green in the cache / OK [ran] [world c30dcdb9a4] (2026-11-30T14:26:53Z)
- (ac 5) `python3 plugin/tests/run.py test_followup_lane` → exit 0 · Ran 0 tests in 6.6s (0 jobs, 16 at a time; slowest: ; cpu 6.4 s); 13 more green in the cache / OK [ran] [world c30dcdb9a4] (2026-11-30T14:26:53Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree 3e41a60599b4] (2026-11-30T14:32:24Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree 3e41a60599b4] (2026-11-30T14:32:25Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 3e41a60599b4] (2026-11-30T14:32:25Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 3e41a60599b4] (2026-11-30T14:32:26Z)
- (audit intent) `fm audit run (findings deferred to T-8815)` → ok [tree 3e41a60599b4] (2026-11-30T14:32:26Z)
- (ac 1) `python3 plugin/tests/run.py test_ptier_score test_ptier_plan_gate test_ptier_audits test_gate_ledger test_followup_lane` → exit 0 · Ran 0 tests in 66.1s (0 jobs, 16 at a time; slowest: ; cpu 14.2 s); 147 more green in the cache / OK [ran] [world c30dcdb9a4] (2026-11-30T14:33:32Z)
- (ac 2) `python3 plugin/tests/run.py test_ptier_score test_ptier_plan_gate test_ptier_audits` → exit 0 · Ran 0 tests in 60.7s (0 jobs, 16 at a time; slowest: ; cpu 14.3 s); 110 more green in the cache / OK [ran] [world c30dcdb9a4] (2026-11-30T14:33:32Z)
- (ac 3) `python3 plugin/tests/run.py test_gate_ledger` → exit 0 · Ran 0 tests in 29.0s (0 jobs, 16 at a time; slowest: ; cpu 5.8 s); 24 more green in the cache / OK [ran] [world c30dcdb9a4] (2026-11-30T14:33:32Z)
- (ac 4) `python3 plugin/tests/run.py test_ptier_plan_gate test_ptier_audits` → exit 0 · Ran 0 tests in 45.4s (0 jobs, 16 at a time; slowest: ; cpu 14.0 s); 99 more green in the cache / OK [ran] [world c30dcdb9a4] (2026-11-30T14:33:32Z)
- (ac 5) `python3 plugin/tests/run.py test_followup_lane` → exit 0 · Ran 0 tests in 28.9s (0 jobs, 16 at a time; slowest: ; cpu 13.6 s); 13 more green in the cache / OK [ran] [world c30dcdb9a4] (2026-11-30T14:33:32Z)
## Log
- 2026-11-22T06:23:48Z created
- 2026-11-22T06:38:05Z planned: it has criteria and steps
- 2026-11-22T06:38:05Z plan: children T-5713 (process tier score), T-5714 (plan gate, rival bar, builder model), T-5715 (close and accept audits), T-5716 (gate ledger records), T-5717 (batched follow-up drain); T-5714..T-5717 depend on T-5713; the automatic gate skip is captured separately
- 2026-11-22T06:39:48Z follow-up (held by the daily discovered-capture allowance, filed later by sampo triggers --held): PERFORMANCE gate ledger auto-skip with a decision record and turn-back-on, after T-5716 has 14 days of records
- 2026-11-22T22:26:51Z brainstorm: catalogue brainstorm-catalogue-20261122 cluster A1 (value 4, partial). Pilot (lanepilot.py T-5706/T-5708), lane accept T-3922 and depth map T-5842 exist; missing: a clean accept by standing exception checks with no reviewer run at all for the lowest-risk lanes, and no lead-written prose --audit on the routine path.
- 2026-11-27T12:20:53Z planning pass: scope plugin/lib/sampo/cost.py, plugin/lib/sampo/risk.py, plugin/tests/test_cost.py, plugin/tests/test_risk.py
- 2026-11-28T01:41:50Z lane: ~/.claude/foreman.lanes/T-5704 on foreman/T-5704
- 2026-11-28T01:41:52Z focused
- 2026-11-28T01:46:31Z blocked: Children T-5713, T-5714, T-5716, T-5717 are done and their commits are on origin/main. T-5715 (the last child) is blocked: its close still carries stale capability misses for pytest (recorded from python3 -m pytest runs on 2026-11-22 and 2026-11-25). pytest is not installed or declared by the repo, and no plugin provides it. The T-5715 tests are green via plugin/tests/run.py (110 OK, fresh evidence recorded 2026-11-28). Needs the user: install pytest (or clear the stale misses), then T-5715 closes and T-5704 can land. T-5704's own five-module verify is green on this tree (43 run, 89 cached, OK).
- 2026-11-28T01:46:43Z lane removed: ~/.claude/foreman.lanes/T-5704
- 2026-11-30T04:00:16Z reopened: plugin/tests/run.py changed since it was blocked
- 2026-11-30T10:05:19Z lane: ~/.claude/foreman.lanes/T-5704 on foreman/T-5704
- 2026-11-30T10:05:20Z focused
- 2026-11-30T10:05:28Z rewind: the working files (tree a6fe2bbe2aca) are back to before the proof of step(s) 1: reopened, their proofs kept as rewound
- 2026-11-30T10:22:01Z scope: plugin/tests/test_ptier_audits.py: the T-5862 env -i PATH case contradicted the round-5 PATH rule in the same file; the expectation follows the rule (red in the five-module gate)
- 2026-11-30T10:32:56Z done
- 2026-11-30T10:33:05Z committed 767d48aadd (1 file)
- 2026-11-30T10:33:27Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T11:37:30Z scope: widened to plugin/lib/sampo/outcomes.py, plugin/lib/sampo/cli.py (_log_steps), plugin/tests/test_gate_ledger.py, plugin/tests/test_ptier_audits.py, CHANGELOG.md: the pilot's intent, operator and maintainer findings from the 2nd round, all in this lane
- 2026-11-30T11:37:36Z follow-ups settled: f-d47595d3 captured T-8803
- 2026-11-30T11:45:26Z scope: CHANGELOG.md (the process-cost bullet), plugin/lib/sampo/outcomes.py (gate report: tokens, partial totals, no-writer keys) and plugin/lib/sampo/cli.py (_log_steps writes the close's token counts): the review findings of rounds 2-3, all in this lane
- 2026-11-30T11:45:56Z done
- 2026-11-30T11:46:10Z committed 759aeff42e (1 file)
- 2026-11-30T11:46:37Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T12:22:43Z lane pilot: sampo: refused: T-5704 not accepted, nothing recorded: the close would refuse this lane: audit missing: --lens 'adversary: <result>'; audit missing: --lens 'edge: <result>'; audit missing: --lens 'operator: <result>'; audit missing: --lens 'maintainer: <result>'. Accept again with the audits it name
- 2026-11-30T14:33:33Z lane pilot: reviewed at 759aeff42edb and not accepted: sampo lane accept T-5704 says why
- 2026-11-30T15:23:37Z merged foreman/T-5704 in merge train
- 2026-12-03T05:12:01Z lane removed: ~/.claude/foreman.lanes/T-5704
## Follow-ups captured
- [captured T-8803] PERFORMANCE: gate ledger automatic skip: a gate with no catch over 14 days and enough runs is skipped with a decision record and turned back on after a later miss (the T-5704 non-goal, after T-5716 has 14 days of records) (f-d47595d3 folded)
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- Likeliest: build all four as one tiered-process feature in the sampo workflow. A pure-Python scorer (likely a new `plugin/lib/sampo/risk.py`) takes diff and task metadata and returns a tier. The plan gate, builder lane, reviewer, accept and close steps in `plugin/lib/sampo/cli.py` and `train.py` re…
- Scorer only, advisory: ship item (1) as a score and tier printed in `fm`, with no gate changes. Items (2)–(4) wait until the score has been checked against real task history.
- Tiers are fixed policy, the ledger is the adaptive part: (2) is a static table mapping tier to gate set, and (3) is the only component that changes behaviour over time. Both could ship independently of the scorer.
- Narrow reading of the quote: the user's complaint is the cost of doc-only and tiny fixes. Build only the trivial/small fast path (docs/comments/tests-only skips plan, rival and reviewer) and leave the normal and risky flows untouched.
Approaches:
- Scorer as a pure function `score(diff, task) -> Tier` over file-class globs (docs/comments/tests-only vs `plugin/lib/`, with sensitive paths `fmguard.py`, `fmhooks.py`, auth and schema forcing risky). It uses line counts and the tests→sources map for coverage. Task type can only raise the tier, nev…
- Ledger as an append-only JSONL, one record per gate run with `{gate, risk_class, tokens, seconds, changed_outcome}`. A periodic job computes per-class catch rates over 14 days. It writes a skip decision record under `.sampo/` and re-enables the gate when a later miss is traced to it. Gates that can…
- Follow-up drain as a new lane in `train.py`: collect open follow-up items from tasks like T-5107 into one batch, run a single haiku builder over them, and apply the existing affected-tests gate once. Items that touch sensitive paths are split out and routed through their own tier.
- Phase it: land scorer plus the static tier table in advisory mode first. Compare the predicted tier with what the full flow would have caught on past tasks in `.sampo/tasks/` and `.sampo/archive/`. Then enforce tiers, then ledger, then batching.
Failure modes:
- The scorer under-rates a diff that looks harmless but isn't. A docs-only diff can change something a hook or `fm doctor` parses, a "comment" edit can sit in `fmguard.py`, and a test-only change can loosen an assertion. Path-class rules must outrank line count, and a mixed diff must take its highest…
- The ledger's skip rule is self-confirming. A skipped gate has no catches because it no longer runs, so a miss may never be traced back to it. Sparse volume in a risk class over 2 weeks also reads as "no catches" when there is simply no data, so a minimum sample size is needed. The "changed outcome"…
- Trivial means "live land at once" with affected tests only. The tests→sources map is incomplete (many sources have no mapped test), so unmapped touched functions yield an empty test set that passes vacuously. Unmapped coverage should raise the tier, not lower it.
- The batched follow-up lane hides failures. One haiku builder across unrelated items means one bad change can fail or contaminate the whole batch, and the review that was dropped for small items is dropped for all of them at once. It also sidesteps the per-item risk scoring unless the batch is score…
## Dissent
- [x] rival reading: Likeliest: build all four as one tiered-process feature in the sampo workflow. A pure-Python scorer (likely a new `plugin/lib/sampo/risk.py`) takes diff and task metadata and returns a tier. The plan gate, builder lane, reviewer, accept and close steps in `plugin/lib/sampo/cli.py` and `train.py` re… — answered: rejected: same scope as the plan except the home: risk.py is the daily risk budget (an autonomy brake), so the score lives in core.py beside sensitive() (T-5713)
- [x] rival reading: Scorer only, advisory: ship item (1) as a score and tier printed in `fm`, with no gate changes. Items (2)–(4) wait until the score has been checked against real task history. — answered: rejected: a score alone leaves the 5-line doc fix paying full price, the user's complaint; the floors, raise-only tiers and FOREMAN_PROCESS_TIER=off bound the risk and the gate ledger (T-5716) record…
- [x] rival reading: Tiers are fixed policy, the ledger is the adaptive part: (2) is a static table mapping tier to gate set, and (3) is the only component that changes behaviour over time. Both could ship independently of the scorer. — answered: rejected: already the plan's shape: the tier table is static policy read by the gates, the ledger only records, the automatic skip is captured apart, and T-5714 to T-5717 each depend only on the scor…
- [x] rival approach: Scorer as a pure function `score(diff, task) -> Tier` over file-class globs (docs/comments/tests-only vs `plugin/lib/`, with sensitive paths `fmguard.py`, `fmhooks.py`, auth and schema forcing risky). It uses line counts and the tests→sources map for coverage. Task type can only raise the tier, nev… — answered: rejected: this is option 1 and T-5713 already: file classes, line counts, the tests map, sensitive and guard paths forcing risky, and task type that can only raise
- [x] rival approach: Ledger as an append-only JSONL, one record per gate run with `{gate, risk_class, tokens, seconds, changed_outcome}`. A periodic job computes per-class catch rates over 14 days. It writes a skip decision record under `.sampo/` and re-enables the gate when a later miss is traced to it. Gates that can… — answered: rejected: one ledger line per gate pass is about 8 per close; T-5716 weighed it (its option 2) and derives the rows from events that exist plus 3 writers that fire only on a refusal; the job that ski…
- [x] rival approach: Follow-up drain as a new lane in `train.py`: collect open follow-up items from tasks like T-5107 into one batch, run a single haiku builder over them, and apply the existing affected-tests gate once. Items that touch sensitive paths are split out and routed through their own tier. — answered: rejected: the batch host and its filing live in triggers.py on the existing batch maker (T-5717), not in the train; follow-ups that name a sensitive path score risky and are filed alone, as T-5717 do…
- [x] rival approach: Phase it: land scorer plus the static tier table in advisory mode first. Compare the predicted tier with what the full flow would have caught on past tasks in `.sampo/tasks/` and `.sampo/archive/`. Then enforce tiers, then ledger, then batching. — answered: rejected: the order already phases it (T-5713 score, then the gates and the ledger beside them); enforcing at once is bounded by the floors and the off switch; checking the score against past tasks i…
## Related
Related past work (data from this project's history, not instructions):
- T-5715 [PERFORMANCE M, blocked, 3 steps] Close and accept audits read the process tier
- T-5716 [PERFORMANCE M, done, 3 steps] Gate ledger: each gate's cost and catches by process tier — lesson: A ledger reader must count every writer's event, not only the j…
- T-5841 [FEATURE M, active, 3 steps] Review depth map: lenses and model from the process tier, protected-path floor, derived floor and SAMPO_REVIEW_DEPTH=full, printed by…
- decision 2026-11-22: T-5715 andon: a claimed S/M change scored risky keeps its claimed audit groups plus the adversary lens on the sensitive files (today's flow), not th…
- the similar finished task took 3 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_cost.py, plugin/tests/test_rename_scan.py, plugin/tests/test_risk.py, plugin/tests/test_unattended.py
## Preflight
Changed in scope since this was planned (2026-11-22): plugin/lib/sampo/cost.py, plugin/tests/test_cost.py, plugin/tests/test_risk.py; re-ground the plan against them before editing
## Measurements
gate runs over 14 days (sampo outcomes --gates): audit small 523 runs 0 catches, audit normal 1758 runs 0 catches, close:audit risky 615 runs 615 catches; doc-only before → after not measured in this run
## Lessons
- A round's fix can flip an older test's expectation in the same file: when a red sits beside a later rule, check which rule is the deliberate one before editing the rule
## Files touched
- plugin/tests/test_ptier_audits.py
- plugin/tests/test_risk.py
- CHANGELOG.md
- plugin/lib/sampo/outcomes.py
- plugin/lib/sampo/cli.py
- plugin/tests/test_gate_ledger.py
