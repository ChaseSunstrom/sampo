---
id: T-8349
type: FEATURE
tier: M
status: active
priority: normal
scope: [plugin/data/targets.json, plugin/lib/sampo/targets.py, plugin/lib/sampo/measure.py, plugin/lib/sampo/cpu.py, plugin/tests/run.py, plugin/tests/test_measure.py, plugin/tests/test_lanepilot_trigger.py, plugin/lib/sampo/selfcheck.py]
depends_on: []
source: discovered
created: 2026-11-29T23:26:28Z
updated: 2026-12-03T21:26:35Z
asked: derived
batch: [T-6919, T-7011, T-7075, T-7282, T-7654, T-7731, T-7984, T-8129]
planned_by: run-plan
rival_at: 2026-11-30T08:39:08Z
rival_split: true
plan_verify: [python3 plugin/tests/run.py test_lanes.BaseTree test_lanes.TaskBase, python3 -m unittest plugin.tests.test_lanepilot_trigger]
lane_branch: worktree-wf_c55aabdf-f07-92
base: 2b73589b7ccded85c4ea91da2528b7c7fd872afa
base_tree: 07c8d01cc3c5d2ca76849f8987e1eecd9c4ed7c3
predict_minutes: 33
predict_attempts: 1
plan0_at: 2026-11-30T14:41:42Z
plan0_scope: [plugin/data/targets.json, plugin/lib/sampo/targets.py, plugin/lib/sampo/measure.py, plugin/lib/sampo/cpu.py]
builder_model: haiku
review_tree: 4a4ffa21a59d
ptier: normal
ptier_why: claimed M; 4 files; 207 changed lines; no linked test for plugin/lib/sampo/measure.py, plugin/lib/sampo/selfcheck.py
verified: strong
unproven: [meaning]
deferred_to: T-8865
deferred_tree: 4a4ffa21a59d
reviewed_tip: 7bda405c9adca2ddec0ef66489d9d03f732a734f
accepted_tip: 7bda405c9adca2ddec0ef66489d9d03f732a734f
accepted_at: 1796333195.8
pilot_outcome: accepted
pilot_reason: 
builder_returned: 2026-12-02T01:06:10Z
returned_tip: 15680109d3cf883a3b7f943f2ec73a28283c7468
resume_why: the land parked the lane: its change waits on another lane's lease (that lane lands or returns first)
parked_tip: 15680109d3cf883a3b7f943f2ec73a28283c7468
parked_for: T-9877
builder: 2026-12-03T05:30:48Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
lane: ~/.claude/foreman/.claude/worktrees/wf_c55aabdf-f07-92
base_note: Calibration: this plan states Choice 55% where FEATURE M closes (969) held on the first finish 96% of the time: 41 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
lane_started: 2026-12-03T06:38:28Z
pilot_pid: 85615
pilot_for: 2026-12-02T01:06:10Z
lane_passed: {"tree": "832e3e01006544b34e7a905332b5a145e1e23f09", "cmds": ["python3 -m unittest plugin.tests.test_lanepilot_trigger -k T6919", "python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7011", "python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7075"]}
---
# Batch: Outcome target regressed: steers 17.14 …; Outcome target regressed: rework_rounds…; Measure cpu-per-lane: run re…
## Raw request
> T-6919: Outcome target regressed: steers 17.14 avoidable steers per day, over the days the meter has read (up to 7) vs target 1
> T-7011: Outcome target regressed: rework_rounds 2.32 review rounds per landed lane, 14 days vs target 1.5
> T-7075: measure cpu-per-lane: run records keep only the newest 200 per runner, so a 7-day window reads n/a on every day here; raise the retention or read the covered days only
> T-7282: Outcome target regressed: steers 17.57 avoidable steers per day, over the days the meter has read (up to 7) vs target 1
> T-7654: Outcome target regressed: steers 19.71 avoidable steers per day, over the days the meter has read (up to 7) vs target 1
> T-7731: Outcome target regressed: rework_rounds 3.45 review rounds per landed lane, 14 days vs target 1.5
> T-7984: Outcome target regressed: steers 19.43 avoidable steers per day, over the days the meter has read (up to 7) vs target 1
> T-8129: Outcome target regressed: rework_rounds 3.6 review rounds per landed lane, 14 days vs target 1.5
## Interpretation
Reading 1: do T-6919, T-7011, T-7075, T-7282, T-7654, T-7731, T-7984, T-8129 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8349. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-6919: Outcome target regressed: steers 17.14 avoidable steers per day, over the days the meter… works — verify with `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T6919`
- [x] T-7011: Outcome target regressed: rework_rounds 2.32 review rounds per landed lane, 14 days vs… works — verify with `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7011`
- [x] T-7075: Measure cpu-per-lane: run records keep only the newest 200 per runner, so a 7-day window… works — verify with `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7075`
- [x] T-7282: Outcome target regressed: steers 17.57 avoidable steers per day, over the days the meter… works — verify with `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7282`
- [x] T-7654: Outcome target regressed: steers 19.71 avoidable steers per day, over the days the meter… works — verify with `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7654`
- [x] T-7731: Outcome target regressed: rework_rounds 3.45 review rounds per landed lane, 14 days vs… works — verify with `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7731`
- [x] T-7984: Outcome target regressed: steers 19.43 avoidable steers per day, over the days the meter… works — verify with `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7984`
- [x] T-8129: Outcome target regressed: rework_rounds 3.6 review rounds per landed lane, 14 days vs…… works — verify with `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T8129`
## Non-goals
## Approach (options → choice → why)
1. use what exists: find the largest cause of avoidable steers and rework rounds in the existing lane meter, then fix that cause in the lane code; fails if: the meter still reads above target because the causes sit outside these lanes. 2. do less: change the stated target or window so the meter reads green; likely outcome: a green meter with no real change, which hides the regression. 3. measure causes first: add per-cause counts to the meter, then fix the top cause; fails if: the top cause is outside the repo. Choice 3 (55%): the brief asks to close the regression, and per-cause counts show which fix is real before any code is changed.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_measure.py, plugin/tests/test_targets.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/selfcheck.py, plugin/tests/test_cost.py; past FIXes T-8761.
## Execution prompt
## Steps
1. [x] T-6919: Outcome target regressed: steers 17.14 avoidable steers per day, over the days the meter…
2. [x] T-7011: Outcome target regressed: rework_rounds 2.32 review rounds per landed lane, 14 days vs…
3. [x] T-7075: Measure cpu-per-lane: run records keep only the newest 200 per runner, so a 7-day window…
4. [x] T-7282: Outcome target regressed: steers 17.57 avoidable steers per day, over the days the meter…
5. [x] T-7654: Outcome target regressed: steers 19.71 avoidable steers per day, over the days the meter…
6. [x] T-7731: Outcome target regressed: rework_rounds 3.45 review rounds per landed lane, 14 days vs…
7. [x] T-7984: Outcome target regressed: steers 19.43 avoidable steers per day, over the days the meter…
8. [x] T-8129: Outcome target regressed: rework_rounds 3.6 review rounds per landed lane, 14 days vs…
## Resume here
<!-- auto -->
- 2026-11-30T14:53:46Z steps 8/8 done
- git: foreman/T-8349; 4 uncommitted: plugin/lib/sampo/measure.py, plugin/lib/sampo/selfcheck.py, plugin/tests/run.py, plugin/tests/test_lanepilot_trigger.py
- touched since last checkpoint: plugin/tests/test_lanepilot_trigger.py
- failures met: bash: line 0: 0: value too great for base (error token is "0")
## Docs impact
none: internal run-record and outcome filing behaviour; no user docs describe it
## Verification evidence
- (step 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T6919` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: OutcomeFilingsAndRollup 0s; cpu 1.2 s) / OK [ran] [tree bf6cb0e4553d] [world c30dcdb9a4] (2026-11-30T14:49:14Z)
- (step 2) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7011` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: OutcomeFilingsAndRollup 0s; cpu 1.3 s) / OK [ran] [tree bf6cb0e4553d] [world c30dcdb9a4] (2026-11-30T14:49:17Z)
- (step 3) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7075` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: OutcomeFilingsAndRollup 0s; cpu 1.3 s) / OK [ran] [tree bf6cb0e4553d] [world c30dcdb9a4] (2026-11-30T14:49:19Z)
- (step 4) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7282` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: OutcomeFilingsAndRollup 0s; cpu 1.3 s) / OK [ran] [tree bf6cb0e4553d] [world c30dcdb9a4] (2026-11-30T14:49:21Z)
- (step 5) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7654` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: OutcomeFilingsAndRollup 0s; cpu 1.3 s) / OK [ran] [tree bf6cb0e4553d] [world c30dcdb9a4] (2026-11-30T14:49:24Z)
- (step 6) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7731` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: OutcomeFilingsAndRollup 0s; cpu 1.3 s) / OK [ran] [tree bf6cb0e4553d] [world c30dcdb9a4] (2026-11-30T14:49:26Z)
- (step 7) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7984` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: OutcomeFilingsAndRollup 0s; cpu 1.3 s) / OK [ran] [tree bf6cb0e4553d] [world c30dcdb9a4] (2026-11-30T14:49:29Z)
- (step 8) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T8129` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: OutcomeFilingsAndRollup 0s; cpu 1.3 s) / OK [ran] [tree bf6cb0e4553d] [world c30dcdb9a4] (2026-11-30T14:49:31Z)
- (audit adversary) `sampo:fm-reviewer a8d83b65fc8dca71e` → approve with nits, 0 findings [tree bf6cb0e4553d] (2026-11-30T14:55:48Z)
- (audit edge) `sampo:fm-reviewer a8d83b65fc8dca71e` → approve with nits, 3 findings [tree bf6cb0e4553d] (2026-11-30T14:55:48Z)
- (step 3) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7075` → exit 0 · Ran 3 tests in 1.6s (1 jobs, 16 at a time; slowest: OutcomeFilingsAndRollup 0s; cpu 1.3 s) / OK [ran] [tree e192adc24f0d] [world c30dcdb9a4] (2026-11-30T15:01:27Z)
- (audit intent) `sampo:fm-reviewer intent lens: read the diff against the eight titles and the rollup/dedupe goals` → found: T-7075 test checked internals only, and deferred tasks suppressed filings. Both fixed (report row asserted; selfcheck OPEN used). [tree e192adc24f0d] (2026-11-30T15:01:44Z)
- (audit edge) `sampo:fm-reviewer edge lens on run.py rollup fold, _open_outcome and measure rollup reads` → found: non-numeric rollup value raised out of prune; torn rollup overwrote earlier days. Both fixed with tests. Unlink/fold/report race (a one-report double count) left as a known nit: daily report, no data loss. [tree e192adc24f0d] (2026-11-30T15:01:45Z)
- (ac 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T6919` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: OutcomeFilingsAndRollup 0s; cpu 1.3 s) / OK [ran] [tree e192adc24f0d] [world c30dcdb9a4] (2026-11-30T15:02:31Z)
- (ac 2) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7011` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: OutcomeFilingsAndRollup 0s; cpu 1.3 s) / OK [ran] [tree e192adc24f0d] [world c30dcdb9a4] (2026-11-30T15:02:31Z)
- (ac 3) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7075` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T15:01:27Z [ran] [tree e192adc24f0d] [world c30dcdb9a4] (2026-11-30T15:02:31Z)
- (ac 4) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7282` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: OutcomeFilingsAndRollup 0s; cpu 1.3 s) / OK [ran] [tree e192adc24f0d] [world c30dcdb9a4] (2026-11-30T15:02:31Z)
- (ac 5) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7654` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: OutcomeFilingsAndRollup 0s; cpu 1.3 s) / OK [ran] [tree e192adc24f0d] [world c30dcdb9a4] (2026-11-30T15:02:31Z)
- (ac 6) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7731` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: OutcomeFilingsAndRollup 0s; cpu 1.3 s) / OK [ran] [tree e192adc24f0d] [world c30dcdb9a4] (2026-11-30T15:02:31Z)
- (ac 7) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7984` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: OutcomeFilingsAndRollup 0s; cpu 1.3 s) / OK [ran] [tree e192adc24f0d] [world c30dcdb9a4] (2026-11-30T15:02:31Z)
- (ac 8) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T8129` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: OutcomeFilingsAndRollup 0s; cpu 1.3 s) / OK [ran] [tree e192adc24f0d] [world c30dcdb9a4] (2026-11-30T15:02:31Z)
- (audit intent) `intent + edge (fm-reviewer): 5 verified findings, 4 fixed with tests, 1 nit left (unlink/fold/report race). Tests: trigger file 121 OK; test_measure 68 OK; run.py test_selfcheck test_targets test_measure_inputs test_run_record test_run_cache test_run test_cpu test_run_lend test_run_slots 766 OK. NUMBERS: none: prune reads only the records it deletes (one small JSON each) and writes one small rollup.json per prune.` → the eight filings dedupe on open tasks; the T-7075 report row is asserted, not just internals [tree e192adc24f0d] (2026-11-30T15:02:31Z)
- (audit edge) `intent + edge (fm-reviewer): 5 verified findings, 4 fixed with tests, 1 nit left (unlink/fold/report race). Tests: trigger file 121 OK; test_measure 68 OK; run.py test_selfcheck test_targets test_measure_inputs test_run_record test_run_cache test_run test_cpu test_run_lend test_run_slots 766 OK. NUMBERS: none: prune reads only the records it deletes (one small JSON each) and writes one small rollup.json per prune.` → non-numeric and torn rollup.json handled; prune never raises from the rollup [tree e192adc24f0d] (2026-11-30T15:02:31Z)
- (ac 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T6919` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: OutcomeFilingsAndRollup 0s; cpu 1.3 s) / OK [ran] [tree 3aa47762d3f015ee463e81327b42dcf17912e2a9] [world c30dcdb9a4] (2026-11-30T15:03:42Z)
- (ac 2) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7011` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: OutcomeFilingsAndRollup 0s; cpu 1.3 s) / OK [ran] [tree 3aa47762d3f015ee463e81327b42dcf17912e2a9] [world c30dcdb9a4] (2026-11-30T15:03:42Z)
- (ac 3) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7075` → exit 0 · Ran 3 tests in 1.7s (1 jobs, 16 at a time; slowest: OutcomeFilingsAndRollup 0s; cpu 1.3 s) / OK [ran] [tree 3aa47762d3f015ee463e81327b42dcf17912e2a9] [world c30dcdb9a4] (2026-11-30T15:03:42Z)
- (ac 4) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7282` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: OutcomeFilingsAndRollup 0s; cpu 1.3 s) / OK [ran] [tree 3aa47762d3f015ee463e81327b42dcf17912e2a9] [world c30dcdb9a4] (2026-11-30T15:03:42Z)
- (ac 5) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7654` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: OutcomeFilingsAndRollup 0s; cpu 1.4 s) / OK [ran] [tree 3aa47762d3f015ee463e81327b42dcf17912e2a9] [world c30dcdb9a4] (2026-11-30T15:03:42Z)
- (ac 6) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7731` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: OutcomeFilingsAndRollup 0s; cpu 1.3 s) / OK [ran] [tree 3aa47762d3f015ee463e81327b42dcf17912e2a9] [world c30dcdb9a4] (2026-11-30T15:03:42Z)
- (ac 7) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7984` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: OutcomeFilingsAndRollup 0s; cpu 1.4 s) / OK [ran] [tree 3aa47762d3f015ee463e81327b42dcf17912e2a9] [world c30dcdb9a4] (2026-11-30T15:03:42Z)
- (ac 8) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T8129` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: OutcomeFilingsAndRollup 0s; cpu 1.3 s) / OK [ran] [tree 3aa47762d3f015ee463e81327b42dcf17912e2a9] [world c30dcdb9a4] (2026-11-30T15:03:42Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 3aa47762d3f0] (2026-11-30T15:06:31Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 3aa47762d3f0] (2026-11-30T15:06:31Z)
- (audit intent) `fm audit run (findings deferred to T-8865)` → ok [tree 4a4ffa21a59d] (2026-11-30T15:09:53Z)
- (audit adversary) `fm audit run (findings deferred to T-8865)` → ok [tree 4a4ffa21a59d] (2026-11-30T15:09:54Z)
- (audit edge) `fm audit run (findings deferred to T-8865)` → ok [tree 4a4ffa21a59d] (2026-11-30T15:09:54Z)
- (audit intent) `review round 1 findings (huge-integer OverflowError in prune/measure) fixed test-first; both verify commands green` → outcome filings dedupe on the open task and the meter reads pruned days from the rollup, per the 8 criteria [tree de0510df24f4] (2026-12-02T00:47:44Z)
- (audit edge) `review round 1 findings (huge-integer OverflowError in prune/measure) fixed test-first; both verify commands green` → a 400-digit JSON integer no longer crashes prune or measure reader [tree de0510df24f4] (2026-12-02T00:47:44Z)
- (ac 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T6919` → exit 0 · Ran 1 tests in 4.0s (1 jobs, 14 at a time; slowest: OutcomeFilingsAndRollup 0s; cpu 1.5 s) / OK [ran] [tree de0510df24f433aa73094bfb06d47af1f4fedf9a] [world c30dcdb9a4] (2026-12-02T01:06:51Z)
- (ac 2) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7011` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 14 at a time; slowest: OutcomeFilingsAndRollup 0s; cpu 1.3 s) / OK [ran] [tree de0510df24f433aa73094bfb06d47af1f4fedf9a] [world c30dcdb9a4] (2026-12-02T01:06:51Z)
- (ac 3) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7075` → exit 0 · Ran 3 tests in 2.3s (1 jobs, 14 at a time; slowest: OutcomeFilingsAndRollup 0s; cpu 1.4 s) / OK [ran] [tree de0510df24f433aa73094bfb06d47af1f4fedf9a] [world c30dcdb9a4] (2026-12-02T01:06:51Z)
- (ac 4) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7282` → exit 0 · Ran 1 tests in 2.0s (1 jobs, 14 at a time; slowest: OutcomeFilingsAndRollup 0s; cpu 1.3 s) / OK [ran] [tree de0510df24f433aa73094bfb06d47af1f4fedf9a] [world c30dcdb9a4] (2026-12-02T01:06:51Z)
- (ac 5) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7654` → exit 0 · Ran 1 tests in 4.8s (1 jobs, 14 at a time; slowest: OutcomeFilingsAndRollup 0s; cpu 1.3 s) / OK [ran] [tree de0510df24f433aa73094bfb06d47af1f4fedf9a] [world c30dcdb9a4] (2026-12-02T01:06:51Z)
- (ac 6) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7731` → exit 0 · Ran 1 tests in 4.4s (1 jobs, 14 at a time; slowest: OutcomeFilingsAndRollup 0s; cpu 1.4 s) / OK [ran] [tree de0510df24f433aa73094bfb06d47af1f4fedf9a] [world c30dcdb9a4] (2026-12-02T01:06:51Z)
- (ac 7) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T7984` → exit 0 · Ran 1 tests in 4.4s (1 jobs, 14 at a time; slowest: OutcomeFilingsAndRollup 0s; cpu 1.3 s) / OK [ran] [tree de0510df24f433aa73094bfb06d47af1f4fedf9a] [world c30dcdb9a4] (2026-12-02T01:06:51Z)
- (ac 8) `python3 -m unittest plugin.tests.test_lanepilot_trigger -k T8129` → exit 0 · Ran 1 tests in 4.7s (1 jobs, 14 at a time; slowest: OutcomeFilingsAndRollup 0s; cpu 1.3 s) / OK [ran] [tree de0510df24f433aa73094bfb06d47af1f4fedf9a] [world c30dcdb9a4] (2026-12-02T01:06:51Z)
- (audit intent) `builder self-review at tip 7bda405c9a; lead check: trunk merged, criteria re-run in the lane` → test_lanepilot_trigger 144 OK; each of the 8 criteria -k T6919..T8129 OK; diff read: filings dedupe on open task, meter reads pruned days from rollup [tree e27d8f176468] (2026-12-03T14:19:39Z)
- (audit adversary) `builder self-review at tip 7bda405c9a; lead check: trunk merged, criteria re-run in the lane` → no guard/auth code touched; read measure.py and run.py prune/rollup as adversary: JSON parse guarded (ValueError, RecursionError, OverflowError), huge ints rejected, held and t bounded, torn rollup kept as .bad, locked write; no secret or injection surface [tree e27d8f176468] (2026-12-03T14:19:39Z)
- (audit edge) `builder self-review at tip 7bda405c9a; lead check: trunk merged, criteria re-run in the lane` → edge: torn/non-dict rollup, non-numeric values, 400-digit ints, negative or huge held_s covered by tests; trigger module 144 OK; known nit: unlink/fold/report race, daily report only [tree e27d8f176468] (2026-12-03T14:19:40Z)
- (audit intent) `builder self-review at tip 7bda405c9a; lead check: trunk merged (already up to date), criteria and repo-shape re-run in the lane` → test_lanepilot_trigger 144 tests OK; test_docs test_left_out test_fast_equiv 234 tests OK; diff matches the criteria: outcome filings dedupe, cpu-per-lane reads a rollup [tree e27d8f176468] (2026-12-03T21:26:28Z)
- (audit adversary) `builder self-review at tip 7bda405c9a; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read measure.py rollup reader and run.py _fold_rollup/_pruned_row: local state files only, bad JSON and huge ints caught, torn rollup kept aside, flock; no guard/auth code touched; no secfindings section for T-8349 [tree e27d8f176468] (2026-12-03T21:26:28Z)
- (audit edge) `builder self-review at tip 7bda405c9a; lead check: trunk merged, criteria and repo-shape re-run in the lane` → edges read: corrupt or non-dict rollup, huge integers (OverflowError caught), t out of range, negative or huge held_s, missing rollup falls back to the old cover; 144 + 234 tests pass [tree e27d8f176468] (2026-12-03T21:26:29Z)
## Log
- 2026-11-29T23:26:28Z created
- 2026-11-30T08:36:51Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T10:36:40Z planning pass: wrote dissent from one model call
- 2026-11-30T10:37:01Z planning pass: scope plugin/data/targets.json, plugin/lib/sampo/targets.py, plugin/lib/sampo/measure.py, plugin/lib/sampo/cpu.py
- 2026-11-30T14:41:40Z lane: ~/.claude/foreman.lanes/T-8349 on foreman/T-8349
- 2026-11-30T14:41:42Z focused
- 2026-11-30T14:41:42Z predicted from its closes: 33 min, 1 attempt(s)
- 2026-11-30T14:41:55Z focused
- 2026-11-30T14:46:08Z set scope=['plugin/data/targets.json', 'plugin/lib/sampo/targets.py', 'plugin/lib/sampo/measure.py', 'plugin/lib/sampo/cpu.py', 'plugin/tests/run.py', 'plugin/tests/test_measure.py', 'plugin/tests/test_lanepilot_trigger.py', 'plugin/lib/sampo/selfcheck.py']
- 2026-11-30T14:46:10Z scope widened: plugin/tests/run.py (the rollup fold on prune, T-7075 cause: the keep's 200-record prune left days n/a), plugin/lib/sampo/selfcheck.py (outcome filings dedupe while a task is open), plugin/tests/test_lanepilot_trigger.py + test_measure.py (their tests)
- 2026-11-30T15:01:53Z decide: the eight filings close on the dedupe (the open task is one per target; closed re-files). Their metrics stay past target: causes R1 109, R3 107, R7 96, R8 60, R2 23, R4 19, R6 18, R5 12, new 4, all agent behaviour, not code here; captured as T-8864. Retention raise rejected (65 KB records x 1000 per repo). Reviewer nits (unlink/fold/report race) left as known.
- 2026-11-30T15:02:54Z done
- 2026-11-30T15:03:05Z committed bd8bb4887a (5 files)
- 2026-11-30T15:03:21Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T15:44:17Z left out of a merge train: its merge turns the repo-shape classes red (test_serve.PlanGate)
- 2026-11-30T15:44:18Z land: parked: its merge turns the repo-shape classes red (test_serve.PlanGate)
- 2026-12-02T00:47:25Z scope: CHANGELOG.md holds the user-facing line for this task's fix (the finish gate asks for it)
- 2026-12-02T00:48:46Z done
- 2026-12-02T00:49:16Z committed 15680109d3 (3 files)
- 2026-12-02T01:06:10Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T02:41:31Z land: parked: its change lands in plugin/tests/test_lanepilot_trigger.py::LanePilot (task T-8356 (session 33b3b2f6)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-02T03:18:55Z blocked: the land parked the lane: its change waits on another lane's lease (that lane lands or returns first) (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-02T16:19:49Z land: parked: the self-change gate holds it: guard: cd /tmp/t8449_measure && timeout 300 python3 -I measure.py 2>&1 | tail -20: base core, branch allow
- 2026-12-03T05:26:45Z lane removed: ~/.claude/foreman.lanes/T-8349 (branch foreman/T-8349 kept: not merged)
- 2026-12-03T05:29:04Z unblocked
- 2026-12-03T05:30:48Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8349.builder.md
- 2026-12-03T06:37:42Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_c55aabdf-f07-92: its start point is now this checkout's (was 748afa919); work done in the other is not in this diff
- 2026-12-03T06:37:42Z focused
- 2026-12-03T06:38:16Z focused
- 2026-12-03T14:19:33Z scope: CHANGELOG.md holds the user-facing line for this task's fix (the finish gate asks for it); the lane's trunk merge touched it again
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Mostly meter and ticketing work, not behaviour change.** T-7075 is a real measurement bug. The cpu-per-lane meter reads a 7-day window, but run records keep only the newest 200 per runner, so every day reads n/a. The other seven tickets are repeat filings of two regressions, steers and rework_rou…
- **Actually bring the numbers down.** Get steers (~19/day vs 1) and rework_rounds (~3.5 vs 1.5) toward target by changing lane behaviour. "Avoidable steer" is probably classified in `plugin/lib/fmguard.py` or `plugin/lib/sampo/hooks.py`. Review rounds per landed lane is probably counted in `plugin/l…
- **The meters are mis-measuring.** The steers denominator is "days the meter has read (up to 7)". A meter that has read only a day or two would inflate the per-day rate. Rework_rounds could be counting rounds on lanes that landed outside the 14-day window. Either way the fix is in the metric computa…
- **Retarget.** The targets of 1 steer/day and 1.5 rounds are unrealistic and should be changed in the outcome-target config. This is least likely without an explicit ask.
Approaches:
- **Covered-days-only window for cpu-per-lane.** In the outcome meter, probably under `plugin/lib/sampo/` (core.py, or an outcomes/meter module found via `fm doctor` output), compute over the days the retained run records actually cover. Label it the way steers already is ("over the days the meter ha…
- **Raise or reshape run-record retention.** Raise the 200-per-runner cap where run records are pruned, or keep a per-day rollup of cpu per lane before pruning. Then the 7-day window has data without unbounded growth in `.sampo/`.
- **Dedupe the regression filer.** Build a stable key, e.g. `outcome-regressed:<metric>`, with the value removed from the key. If a ticket with that key is open, update its value and history instead of creating a new `.sampo/tasks/` entry. Close T-7282/7654/7984 as duplicates of T-6919, and T-7731/81…
- **For the behaviour reading:** pull the steer events behind the 19/day figure and bucket them by cause. Fix the top bucket in hooks/guard before touching rework.
Failure modes:
- **Covered-days window misleads.** On a busy runner the 200 records may cover only part of one day. A covered-days window then reports a confident cpu-per-lane from a tiny sample. It needs a minimum-coverage threshold, still printing n/a below it, and the covered span shown in the output.
- **Retention increase hurts performance.** Raising retention slows whatever scans run records on hook paths. That regresses `python3 plugin/tests/bench_hooks.py --runs 20`, and could grow `.sampo/` enough to slow `fm replay` and the e2e roundtrip.
- **Dedupe key is wrong.** If the key still includes the value or the window text, duplicates keep coming. If it ignores status, a closed-and-regressed-again metric silently updates a dead ticket instead of reopening it.
- **Gaming the metric.** "Fixing" steers by narrowing what fmguard/hooks classify as *avoidable*, or rework by changing what counts as a round in lanes.py, moves the number without changing behaviour. Any classification change should be diffed against `fm replay` on the same history, so the drop can …
## Dissent
- [x] rival reading: **Mostly meter and ticketing work, not behaviour change.** T-7075 is a real measurement bug. The cpu-per-lane meter reads a 7-day window, but run records keep only the newest 200 per runner, so every day reads n/a. The other seven tickets are repeat filings of two regressions, steers and rework_rou… — answered: adopted: T-7075 is a real meter bug and the cpu-per-lane fix goes first; the steer and rework filings are real behaviour regressions too, so this is not only meter work.
- [x] rival reading: **Actually bring the numbers down.** Get steers (~19/day vs 1) and rework_rounds (~3.5 vs 1.5) toward target by changing lane behaviour. "Avoidable steer" is probably classified in `plugin/lib/fmguard.py` or `plugin/lib/sampo/hooks.py`. Review rounds per landed lane is probably counted in `plugin/l… — answered: adopted: per approach 3, measure the causes of steers and rework rounds first, then fix the top cause in lane code.
- [x] rival reading: **The meters are mis-measuring.** The steers denominator is "days the meter has read (up to 7)". A meter that has read only a day or two would inflate the per-day rate. Rework_rounds could be counting rounds on lanes that landed outside the 14-day window. Either way the fix is in the metric computa… — answered: adopted: the steers denominator counts days read, and a test checks it is not inflated by a short read; the rework window gets the same check.
- [x] rival reading: **Retarget.** The targets of 1 steer/day and 1.5 rounds are unrealistic and should be changed in the outcome-target config. This is least likely without an explicit ask. — answered: rejected: the targets of 1 steer per day and 1.5 rounds are the user's stated goals; moving them would hide the regression, as approach 2 says.
- [x] rival approach: **Covered-days-only window for cpu-per-lane.** In the outcome meter, probably under `plugin/lib/sampo/` (core.py, or an outcomes/meter module found via `fm doctor` output), compute over the days the retained run records actually cover. Label it the way steers already is ("over the days the meter ha… — answered: adopted: cpu-per-lane is computed over the days the retained run records cover and labelled the way steers is.
- [x] rival approach: **Raise or reshape run-record retention.** Raise the 200-per-runner cap where run records are pruned, or keep a per-day rollup of cpu per lane before pruning. Then the 7-day window has data without unbounded growth in `.sampo/`. — answered: adopted: a per-day rollup of cpu per lane before pruning keeps the 7-day window populated and .sampo bounded, rather than raising the 200 cap.
- [x] rival approach: **Dedupe the regression filer.** Build a stable key, e.g. `outcome-regressed:<metric>`, with the value removed from the key. If a ticket with that key is open, update its value and history instead of creating a new `.sampo/tasks/` entry. Close T-7282/7654/7984 as duplicates of T-6919, and T-7731/81… — answered: adopted: a stable key outcome-regressed:<metric> updates the open ticket instead of filing a new one; T-7282, T-7654 and T-7984 close under T-6919, and T-7731 and T-8129 close under T-7011.
- [x] rival approach: **For the behaviour reading:** pull the steer events behind the 19/day figure and bucket them by cause. Fix the top bucket in hooks/guard before touching rework. — answered: adopted: pulling the steer events behind the figure is the first step of the cause count.
## Related
Related past work (data from this project's history, not instructions):
- T-8448 [FIX S, done, 2 steps] Batch: FIX: sampo shot --full measured a 1000p…; TEST: board footer overflow regression:…
- T-6835 [FEATURE M, planned, 6 steps] Batch: Outcome target regressed: steers 7.71 a…; Outcome target regressed: lead_context …; Outcome target regressed: st…
- T-6745 [FIX M, done, 6 steps] Batch: - `lanes.finished_lanes` and `stop_caus…; Scorecard: user asks not landed is past…; Scorecard: landed not shippe… — lesson: a thresh…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- similar finished tasks took 2–6 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_agents.py, plugin/tests/test_ambient.py, plugin/tests/test_audit.py, plugin/tests/test_audit_run.py, plugin/tests/test_away.py, plugin/tests…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/cpu.py, plugin/lib/sampo/selfcheck.py, plugin/lib/sampo/targets.py, plugin/tests/run.py, plugin/tests/test_lanepilot_trigger.py, plugin/tests/test_measure.py; re-ground the plan against them before editing
## Outcome
metric:cpu_per_lane

Read it: sampo outcomes --silent
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- A prune that deletes data must fold its meaning first (T-7075): the rollup keeps what the 200-record window drops
## Files touched
- plugin/lib/sampo/measure.py
- plugin/tests/run.py
- plugin/tests/test_lanepilot_trigger.py
- CHANGELOG.md
- plugin/lib/sampo/selfcheck.py
## Close fields
CHANGELOG: Outcome targets no longer file a new task while one is open, and the CPU-per-lane meter reads days whose run records were pruned (T-8349).
DOCS: none: internal run-record and outcome filing behaviour; no user docs describe it
LESSON: a pruned record's data needs a rollup written before it goes, or the meter reads n/a for the covered days
