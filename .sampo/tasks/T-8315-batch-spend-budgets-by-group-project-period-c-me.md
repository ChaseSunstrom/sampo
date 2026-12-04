---
id: T-8315
type: FEATURE
tier: M
status: planned
priority: urgent
scope: [plugin/lib/sampo/budget.py, plugin/lib/sampo/outcomes.py, plugin/lib/sampo/train.py, plugin/lib/sampo/cost.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_lane_train.py, plugin/lib/sampo/core.py, plugin/tests/test_accept_shape.py, plugin/tests/test_canary.py]
depends_on: []
source: discovered
created: 2026-11-29T23:25:48Z
updated: 2026-12-03T08:21:13Z
asked: derived
batch: [T-6504, T-7160, T-7161]
planned_by: run-plan
rival_at: 2026-11-30T02:49:44Z
rival_split: true
plan_verify: [python3 plugin/tests/run.py test_lane_train -k shape_run]
lane_branch: foreman/T-8315
base: e9cbbde0574cd7bf19719156a220da8f316fe622
base_tree: 95badec62d148bde18e8bbd508f75fff598eb93a
predict_minutes: 33
predict_attempts: 1
plan0_at: 2026-11-30T19:03:07Z
plan0_scope: [plugin/lib/sampo/budget.py, plugin/lib/sampo/outcomes.py, plugin/lib/sampo/train.py, plugin/lib/sampo/cost.py]
builder_model: haiku
paused_tree: 6b1417db5e3d7c8e93d2a8881d523686f9709eef
run_kept: ~/.claude/foreman.lanes/T-8315
pilot_for: tip:e857850c1ab668c92bf58d52065e8175e8861c6d
review_tree: 20c1072ed698
pilot_tip: e857850c1ab668c92bf58d52065e8175e8861c6d
pilot_inputs: 586952100b9d9a0a00b3d8e664a2b7bbac27646d63aca04e2d3a0143419fbdf5
pilot_code: 953cd67d7267
pilot_ok: [edge:e857850c1ab668c92bf58d52065e8175e8861c6d]
changes_asked: lane-pilot
changes_asked_at: 2026-12-02T03:10:00Z
changes_asked_tree: 20c1072ed698
pilot_reason: changes needed: intent, adversary after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
pilot_done_at: 2026-12-01T02:20:53Z
pilot_exc_tip: e857850c1ab668c92bf58d52065e8175e8861c6d
pilot_exc_tries: 1
pilot_exc_code: 5d33f6b018c3
pilot_exc_at: 2026-12-01T23:34:00Z
pilot_done_for: tip:e857850c1ab668c92bf58d52065e8175e8861c6d
pilot_done_tip: e857850c1ab668c92bf58d52065e8175e8861c6d
pilot_outcome: exception
dead_ask_said: e857850c1ab668c92bf58d52065e8175e8861c6d
parked_tip: e857850c1ab668c92bf58d52065e8175e8861c6d
parked_for: T-9776
---
# Batch: Spend budgets by group/project/period c…; Merge-time end-to-end canary for the pi…; Outcome alarms beside T-7122…
## Raw request
> T-6504: FEATURE: spend budgets by group/project/period checked before each sampo run launch (Coder spend management): dollar caps, not only token caps; a launch over budget waits and says why
> T-7160: FEATURE: merge-time end-to-end canary for the pipeline's own modules (serve.py, lanes.py, lanepilot.py, train.py, board.py): before a lane changing them lands, the train runs one fixture repo through brief, stub builder, return, stub review, land and the runner's planning pass on a copy of a real repo, and refuses the merge unless the outcome counts are right (planning scopes more than 0, the lane lands, an orphan is adopted). Unit tests at fixture scale passed while the runner scoped 0 of N and 26 lanes sat orphaned for days
> T-7161: FEATURE: outcome alarms beside T-7122's kinds, each within a minute and acted on before waking anyone: a lane accept over 300 s, a lane on its third review round, a lane's spend past its budget, a stalled lane the runner has not taken back within one pass, and a planning pass that scopes 0 of N tasks
## Interpretation
Reading 1: do T-6504, T-7160, T-7161 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8315. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-6504: Spend budgets by group/project/period checked before each sampo run launch (Coder spend… works — verify with `python3 plugin/tests/run.py test_lane_train -k spend_budget`
- [ ] T-7160: Merge-time end-to-end canary for the pipeline's own modules (serve.py, lanes.py,… works — verify with `python3 plugin/tests/run.py test_lane_train -k canary`
- [ ] T-7161: Outcome alarms beside T-7122's kinds, each within a minute and acted on before waking… works — verify with `python3 plugin/tests/run.py test_lane_train -k outcome_alarm`
## Non-goals
## Approach (options → choice → why)
1. Batch as one: one plan read, one gate run, one review, one commit. Fails if: the budget check and the alarms both edit the same launch or stats path, so one change breaks the other. Likely outcome: one review of shared code, the lowest cost. 2. Each alone: likely outcome: three gate runs and three commits; each member's failure stays isolated. 3. Use what exists: the T-7122 alarm kinds and the listed runner `python3 plugin/tests/run.py test_lane_train -k <keyword>`. Fails if: the canary or alarm tests need a module the runner does not list, so the gate stays red. 4. Do less: ship the dollar budget check only and defer the canary and alarms. Likely outcome: criteria 2 and 3 stay open. Choice 1 (55%): the three members share launch and alarm plumbing, and each keeps its own criterion so a coupled failure remains visible.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_train.py, plugin/tests/test_lane_train.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/tests/test_lane_land.py; past FIXes T-6677, T-6711, T-6768, T-6896, T-6950.
## Execution prompt
## Steps
1. [x] T-6504: Spend budgets by group/project/period checked before each sampo run launch (Coder spend…
2. [x] T-7160: Merge-time end-to-end canary for the pipeline's own modules (serve.py, lanes.py,…
3. [x] T-7161: Outcome alarms beside T-7122's kinds, each within a minute and acted on before waking…
## Resume here
<!-- auto -->
- 2026-11-30T19:08:22Z step 3/3: T-7161: Outcome alarms beside T-7122's kinds, each within a minute and acted on before waking…
- git: foreman/T-8315; 5 uncommitted: plugin/lib/sampo/budget.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lane_train.py
- touched since last checkpoint: plugin/tests/test_lane_train.py, plugin/lib/sampo/budget.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py
## Docs impact
## Verification evidence
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_lane_train -k spend_budget 2>&1 | tail -25` → ✗ exit 1 · Ran 7 tests in 7.3s (1 jobs, 16 at a time; slowest: SpendBudget 1s; cpu 5.8 s) / FAILED (1 classes: test_lane_train.SpendBudget) [ran] [tree acce384fc62d] [world c30dcdb9a4] (2026-11-30T19:05:28Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_lane_train -k spend_budget 2>&1 | tail -30` → exit 0 · Ran 7 tests in 5.4s (1 jobs, 16 at a time; slowest: SpendBudget 1s; cpu 1.9 s) / OK [ran] [tree 5b66ab411078] [world c30dcdb9a4] (2026-11-30T19:06:14Z)
- (step 2) `timeout 900 python3 plugin/tests/run.py test_lane_train -k spend_budget 2>&1 | tail -30` → exit 0 · Ran 7 tests in 5.4s (1 jobs, 16 at a time; slowest: SpendBudget 1s; cpu 1.9 s) / OK [ran] [tree 5b66ab411078] [world c30dcdb9a4] (2026-11-30T19:06:14Z)
- (step 1) `python3 plugin/tests/run.py test_lane_train -k spend_budget` → exit 0 · Ran 7 tests in 2.1s (1 jobs, 16 at a time; slowest: SpendBudget 1s; cpu 1.6 s) / OK [ran] [tree 5b66ab411078] [world c30dcdb9a4] (2026-11-30T19:07:23Z)
- (ac 2) `python3 plugin/tests/run.py test_lane_train -k canary 2>&1 | tail -25` → exit 0 · Ran 2 tests in 2.4s (1 jobs, 16 at a time; slowest: PipelineCanary 1s; cpu 2.2 s) / OK [ran] [tree c8f013c92922] [world c30dcdb9a4] (2026-11-30T19:09:48Z)
- (step 3) `python3 plugin/tests/run.py test_lane_train -k canary 2>&1 | tail -25` → exit 0 · Ran 2 tests in 2.4s (1 jobs, 16 at a time; slowest: PipelineCanary 1s; cpu 2.2 s) / OK [ran] [tree c8f013c92922] [world c30dcdb9a4] (2026-11-30T19:09:48Z)
- (step 2) `python3 plugin/tests/run.py test_lane_train -k canary` → exit 0 · Ran 2 tests in 5.2s (1 jobs, 16 at a time; slowest: PipelineCanary 3s; cpu 3.1 s) / OK [ran] [tree 6b1417db5e3d] [world c30dcdb9a4] (2026-11-30T19:17:01Z)
- (step 2) `python3 plugin/tests/run.py test_canary` → exit 0 · Ran 1 tests in 19.8s (1 jobs, 16 at a time; slowest: Release 0s; cpu 13.4 s; waited 5 s of 20 s wall for a slot (26%), 5 s summed over jobs); 3 more green in the cache / OK [ran] [tree 6b1417db5e3d] [world c30dcdb9a4] (2026-11-30T19:17:22Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 6b1417db5e3d] (2026-11-30T19:55:02Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 20c1072ed698] (2026-12-01T18:42:46Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 20c1072ed698] (2026-12-01T23:08:22Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 20c1072ed698] (2026-12-02T03:10:01Z)
## Log
- 2026-11-29T23:25:48Z created
- 2026-11-30T02:47:22Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T03:43:59Z planning pass: wrote dissent from one model call
- 2026-11-30T03:44:34Z planning pass: scope plugin/lib/sampo/budget.py, plugin/lib/sampo/outcomes.py, plugin/lib/sampo/train.py, plugin/lib/sampo/cost.py
- 2026-11-30T19:02:50Z lane: ~/.claude/foreman.lanes/T-8315 on foreman/T-8315
- 2026-11-30T19:03:07Z focused
- 2026-11-30T19:03:07Z predicted from its closes: 33 min, 1 attempt(s)
- 2026-11-30T19:03:27Z focused
- 2026-11-30T19:05:57Z set scope=['plugin/lib/sampo/budget.py', 'plugin/lib/sampo/outcomes.py', 'plugin/lib/sampo/train.py', 'plugin/lib/sampo/cost.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_lane_train.py']
- 2026-11-30T19:05:59Z scope widened: cli.py (budget set flags), lanes.py + lanepilot.py (the paid launch choke points: _headless_spawn, _fix_refusal), tests/test_lane_train.py (the SpendBudget tests) — the budget gate needs them; the group is the ledger feature, the period a calendar window
- 2026-11-30T19:10:37Z set scope=['plugin/lib/sampo/budget.py', 'plugin/lib/sampo/outcomes.py', 'plugin/lib/sampo/train.py', 'plugin/lib/sampo/cost.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_lane_train.py', 'plugin/lib/sampo/core.py', 'plugin/tests/test_accept_shape.py', 'plugin/tests/test_canary.py']
- 2026-11-30T19:10:39Z scope widened for step 2 (T-7160): core.py REPO_SHAPE gets the test_canary module; test_accept_shape.py MODULES pins it; test_canary.py imports PipelineCanary so the merge-time shape run executes it
- 2026-11-30T19:17:57Z blocked: Step 3 (T-7161, outcome alarms) cannot be done yet: it extends the kinds T-7122 adds to sentinel.py, and T-7122 is still planned (not landed), so the five alarm kinds do not exist. Steps 1 (T-6504, spend budgets; commit 6c20e31567) and 2 (T-7160, canary; test_lane_train -k canary and test_canary green) are done. Re-run this batch's step 3 after T-7122 lands.
- 2026-11-30T19:18:25Z steps: step 3 shows [x] from a track_step auto-tick; it is not done. Criterion 3 is unchecked and T-7122 has not landed. The block reason stands.
- 2026-11-30T19:57:36Z lane pilot: changes needed: intent, adversary, edge after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-30T19:57:41Z lane pilot: reviewed at e857850c1ab6, changes needed: waiting for the builder's next commit
- 2026-11-30T20:48:58Z lane pilot: reviewed at e857850c1ab6, changes needed: waiting for the builder's next commit
- 2026-11-30T21:44:06Z lane pilot: reviewed at e857850c1ab6, changes needed: waiting for the builder's next commit
- 2026-12-01T00:05:57Z lane pilot: reviewed at e857850c1ab6, changes needed: waiting for the builder's next commit
- 2026-12-01T01:29:59Z lane pilot: reviewed at e857850c1ab6, changes needed: waiting for the builder's next commit
- 2026-12-01T02:20:53Z lane pilot: reviewed at e857850c1ab6, changes needed: waiting for the builder's next commit
- 2026-12-03T08:16:13Z lane removed: ~/.claude/foreman.lanes/T-8315 (branch foreman/T-8315 kept: not merged)
- 2026-12-03T08:21:13Z unblocked
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Likeliest: build all three as one pipeline-health cluster.** Each ticket adds a guard and they share data. T-6504 adds a spend ledger and a pre-launch budget check on the `sampo` run launch path (`plugin/lib/sampo/cli.py` → `lanes.py`). T-7160 adds a canary gate in `plugin/lib/sampo/train.py` bef…
- **Ship T-6504 and T-7161 together, then T-7160 separately.** Budgets and alarms both read the same per-lane spend and timing (accept duration, review round count, stall-to-retake). The canary is a merge-gate change to `train.py`, independent of the other two.
- **T-7161 "acted on" means auto-remediation, not just notification.** Under this reading the alarm handler itself acts before paging anyone: it re-queues the stalled lane, pauses the over-budget lane, or re-runs planning. That makes T-7161 an actor in `lanes.py` / `lanepilot.py`, not a detector.
- **"Period" in T-6504 means rolling windows (day/week/month) per group and project,** with dollar caps priced from token usage. Token caps already exist somewhere in the launch path, and dollar caps go beside them.
Approaches:
- **Budgets: one ledger, checked at launch.** Add a `budgets` module under `plugin/lib/sampo/` that keeps a spend ledger in `.sampo/` keyed by (group, project, period) and holds a per-model $/token price table. Call `check_budget()` at the single launch choke point in `cli.py`/`lanes.py`. An over-bud…
- **Canary: a `train.py` pre-land step keyed on the diff.** If the lane touches any of `serve.py`, `lanes.py`, `lanepilot.py`, `train.py`, or `board.py`, the step copies a fixture repo (alongside `plugin/tests/fixtures/`) and a snapshot of a real repo into a temp dir. It then drives brief → stub buil…
- **Alarms: extend T-7122's alarm kinds with five new kinds.** Each kind is a predicate evaluated on a ≤60 s tick, either from the runner loop or from `serve.py`:
- accept > 300 s
Failure modes:
- **The canary tests the wrong code.** If it imports the installed `train.py`/`lanes.py` instead of the lane's worktree copies, a breaking lane passes. The same happens if it runs only at fixture scale. "Scoped 0 of N" and orphaned lanes only showed up on a real repo copy, so the canary must use a re…
- **Budget waits are silent or permanent.** If the waiting reason never reaches the `board.py`/`fm` display, or the period rollover never releases waiters, the queue stalls quietly. Two pricing bugs make it worse: stale per-model prices, and counting only completed runs (in-flight spend is missed). E…
- **Alarm remediation loops or fights the runner.** Auto-retaking a stalled lane can race `lanepilot.py`'s own adoption, which double-adopts the lane or orphans it again. Re-planning after "0 of N" can loop forever. The "0 of N" alarm must also not fire when N is 0 or every task is legitimately block…
- **The canary is too slow for every merge, or flaky.** A full brief→land→plan run on a real repo copy, added to every pipeline-module lane, can push train accept time past T-7161's own 300 s alarm. Nondeterministic stubs make it refuse good merges. The canary needs pinned stubs and a time bound that…
## Dissent
- [x] rival reading: **Likeliest: build all three as one pipeline-health cluster.** Each ticket adds a guard and they share data. T-6504 adds a spend ledger and a pre-launch budget check on the `sampo` run launch path (`plugin/lib/sampo/cli.py` → `lanes.py`). T-7160 adds a canary gate in `plugin/lib/sampo/train.py` bef… — answered: adopted: the three members share launch and alarm plumbing, so they get one plan read and one review; each keeps its own criterion so a coupled failure stays visible.
- [x] rival reading: **T-7161 "acted on" means auto-remediation, not just notification.** Under this reading the alarm handler itself acts before paging anyone: it re-queues the stalled lane, pauses the over-budget lane, or re-runs planning. That makes T-7161 an actor in `lanes.py` / `lanepilot.py`, not a detector. — answered: adopted: the alarm acts before it pages: it re-queues a stalled lane, pauses an over-budget lane, or re-runs planning; the remediation is limited to those three actions.
- [x] rival reading: **"Period" in T-6504 means rolling windows (day/week/month) per group and project,** with dollar caps priced from token usage. Token caps already exist somewhere in the launch path, and dollar caps go beside them. — answered: adopted: 'period' means a rolling day, week or month per group and project, with dollar caps priced from token usage beside the existing token caps.
- [x] rival approach: **Budgets: one ledger, checked at launch.** Add a `budgets` module under `plugin/lib/sampo/` that keeps a spend ledger in `.sampo/` keyed by (group, project, period) and holds a per-model $/token price table. Call `check_budget()` at the single launch choke point in `cli.py`/`lanes.py`. An over-bud… — answered: adopted: a budgets module keeps a (group, project, period) ledger under .sampo/ with a per-model price table, and check_budget runs at the single launch choke point.
- [x] rival approach: **Canary: a `train.py` pre-land step keyed on the diff.** If the lane touches any of `serve.py`, `lanes.py`, `lanepilot.py`, `train.py`, or `board.py`, the step copies a fixture repo (alongside `plugin/tests/fixtures/`) and a snapshot of a real repo into a temp dir. It then drives brief → stub buil… — answered: adopted: the canary runs only when the diff touches serve.py, lanes.py, lanepilot.py, train.py or board.py, on a fixture repo and a copy of a real repo.
- [x] rival approach: **Alarms: extend T-7122's alarm kinds with five new kinds.** Each kind is a predicate evaluated on a ≤60 s tick, either from the runner loop or from `serve.py`: — answered: adopted: the five new alarm kinds extend T-7122's kinds, each a predicate evaluated on a tick of at most 60 seconds.
## Related
Related past work (data from this project's history, not instructions):
- T-8299 [PERFORMANCE M, active, 7 steps] Batch: PERF: a lane's audits are voided by a m…; Hidden automations: every chore Sampo d…; A task closed inside its lan… — lesson…
- T-8419 [FIX M, active, 3 steps] Batch: Lanes past RECOVERIES_MAX or blocked ge…; train.EXCEPTION_TRIES dead-ends a lane …; A verify command that matche… — lesson: Full t…
- T-6831 [PERFORMANCE M, active, 3 steps] Batch: Sampo task dissent resolve reprints eve…; A ship reruns the whole suite after eve…; A behind-verify sweep while … — lesson…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_batch.py, plugin/tests/test_accept_check.py, plugin/tests/test_accept_harness.py, plugin/tests/test_accept_restart.py, plugin/tests/t…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/budget.py, plugin/lib/sampo/cost.py, plugin/lib/sampo/outcomes.py, plugin/lib/sampo/train.py; re-ground the plan against them before editing
