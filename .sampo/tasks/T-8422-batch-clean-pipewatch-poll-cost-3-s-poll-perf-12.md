---
id: T-8422
type: PERFORMANCE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/sentinel.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_sentinel.py, plugin/tests/test_lanepilot.py]
depends_on: []
source: followup
created: 2026-11-29T23:27:57Z
updated: 2026-12-03T05:57:25Z
asked: derived
batch: [T-7457, T-7769, T-7880]
planned_by: run-plan
lane_branch: foreman/T-8422
base: d566f9daa953220c3c6026600e0f988f21b8ca41
base_tree: 92d9ea0cbe9dc9d3e87b481af7d8dec124c30a78
lane_born: 2026-12-02T17:25:51Z
predict_minutes: 35
predict_attempts: 1
plan0_at: 2026-12-02T17:26:08Z
plan0_scope: [plugin/lib/sampo/sentinel.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_sentinel.py, plugin/tests/test_lanepilot.py]
builder_model: haiku
recoveries: [run_unfinished@2026-12-02T18:26:22Z]
run_kept: ~/.claude/foreman.lanes/T-8422
review_tree: 63d0002ac4e9
changes_asked: a9b24ae092048ea37
changes_asked_at: 2026-12-02T18:35:37Z
changes_asked_tree: 63d0002ac4e9
builder: 2026-12-03T05:57:25Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# Batch: CLEAN: pipewatch poll cost: 3 s poll = …; PERF: 1277 audit runs on 2026-11-28 alo…; Pilot audits cost USD 144 ov…
## Raw request
> T-7457: CLEAN: pipewatch poll cost: 3 s poll = ~28,800 polls/day, each runs journalctl + systemctl and bus.live(); measure, then back off when healthy or cache lead() (T-7060 operator lens)
> T-7769: PERF: 1277 audit runs on 2026-11-28 alone; measure audits per landed lane and per hour, find the repeat runs (same tip, same lens, same tree) and serve them from the audit cache
> T-7880: PERF: pilot audits cost USD 144 over 1726 runs on 2026-11-28; find repeated reviews of unchanged tips and cut them.
## Interpretation
Reading 1: do T-7457, T-7769, T-7880 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8422. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-7457: CLEAN: pipewatch poll cost: 3 s poll = ~28,800 polls/day, each runs journalctl +… works — verify with `python3 plugin/tests/run.py test_sentinel -k PipewatchPollCost`
- [ ] T-7769: PERF: 1277 audit runs on 2026-11-28 alone; measure audits per landed lane and per hour,… works — verify with `python3 plugin/tests/run.py test_lanepilot -k AuditRepeatServedFromCache`
- [ ] T-7880: Pilot audits cost USD 144 over 1726 runs on 2026-11-28; find repeated reviews of… works — verify with `python3 plugin/tests/run.py test_lanepilot -k RepeatReviewCut`
## Non-goals
## Approach (options → choice → why)
1. use what exists: measure first (poll count and cost per poll for pipewatch in sentinel.py; audits per landed lane and per hour from the lanepilot.py logs), then back off the poll when healthy and serve repeat audits from the audit cache; likely outcome: poll calls drop and repeat audit runs fall on 2026-11-28. fails if: the cache key omits the tip, lens or tree, so a repeat is served a stale result. 2. do less: change only the pipewatch poll (T-7457); fails if: the 1277 and 1726 audit runs still repeat, so T-7769 and T-7880 stay open. 3. one shared cost layer used by sentinel and lanepilot; fails if: it changes both call paths together, so the review and the full gates cover more than the two modules. Choice 1 (65%): the three members touch different functions in the two named modules, and the brief's audit cache lets the repeat fix reuse existing state.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanepilot_fix.py, CHANGELOG.md, plugin/lib/sampo/cli.py, plugin/tests/test_lanes.py, plugin/lib/sampo/pilotsig.py; past FIXes T-6188, T-6239, T-6496, T-6570, T-6836.
## Execution prompt
## Steps
1. [x] T-7457: CLEAN: pipewatch poll cost: 3 s poll = ~28,800 polls/day, each runs journalctl +…
2. [x] T-7769: PERF: 1277 audit runs on 2026-11-28 alone; measure audits per landed lane and per hour,…
3. [x] T-7880: Pilot audits cost USD 144 over 1726 runs on 2026-11-28; find repeated reviews of…
## Resume here
<!-- auto -->
- 2026-12-02T18:49:20Z steps 3/3 done
- git: foreman/T-8422; 4 uncommitted: plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/sentinel.py, plugin/tests/test_lanepilot.py, plugin/tests/test_sentinel.py
- touched since last checkpoint: plugin/tests/test_lanepilot.py, plugin/lib/sampo/lanepilot.py
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_sentinel -k PipewatchPollCost` → exit 0 · Ran 6 tests in 6.0s (1 jobs, 14 at a time; slowest: PipewatchPollCost 1s; cpu 1.4 s) / OK [ran] [tree a80045af3c6a] [world c30dcdb9a4] (2026-12-02T17:36:13Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot -k AuditRepeatServedFromCache` → exit 0 · Ran 2 tests in 7.3s (1 jobs, 14 at a time; slowest: AuditRepeatServedFromCache 4s; cpu 2.7 s) / OK [ran] [tree a429f8d03c52] [world c30dcdb9a4] (2026-12-02T17:38:46Z)
- (step 3) `python3 plugin/tests/run.py test_lanepilot -k RepeatReviewCut` → exit 0 · Ran 3 tests in 8.5s (1 jobs, 14 at a time; slowest: RepeatReviewCut 4s; cpu 2.3 s) / OK [ran] [tree 63d0002ac4e9] [world c30dcdb9a4] (2026-12-02T17:41:07Z)
- (step 1) `python3 plugin/tests/run.py test_sentinel -k PipewatchPollCost` → exit 0 · Ran 6 tests in 7.5s (1 jobs, 14 at a time; slowest: PipewatchPollCost 0s; cpu 1.5 s) / OK [ran] [tree 63d0002ac4e9] [world c30dcdb9a4] (2026-12-02T18:32:01Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot -k AuditRepeatServedFromCache` → exit 0 · Ran 2 tests in 26.4s (1 jobs, 14 at a time; slowest: AuditRepeatServedFromCache 4s; cpu 2.8 s; waited 20 s of 26 s wall for a slot (76%), 20 s summed over jobs) / OK [ran] [tree 63d0002ac4e9] [world c30dcdb9a4] (2026-12-02T18:32:30Z)
- (step 3) `python3 plugin/tests/run.py test_lanepilot -k RepeatReviewCut` → exit 0 · Ran 3 tests in 6.3s (1 jobs, 14 at a time; slowest: RepeatReviewCut 3s; cpu 2.4 s) / OK [ran] [tree 63d0002ac4e9] [world c30dcdb9a4] (2026-12-02T18:32:38Z)
- (ac 1) `timeout 590 python3 plugin/tests/run.py test_sentinel -k PipewatchPollCost 2>&1 | tail -15` → exit 0 · Ran 7 tests in 10.0s (1 jobs, 14 at a time; slowest: PipewatchPollCost 0s; cpu 1.5 s; waited 6 s of 10 s wall for a slot (60%), 6 s summed over jobs) / OK [ran] [tree 4cb791d781a9] [world c30dcdb9a4] (2026-12-02T18:51:12Z)
- (ac 3) `timeout 590 python3 plugin/tests/run.py test_lanepilot -k RepeatReviewCut 2>&1 | tail -40` → ✗ exit 1 · Ran 8 tests in 52.9s (1 jobs, 14 at a time; slowest: RepeatReviewCut 9s; cpu 3.8 s; waited 31 s of 53 s wall for a slot (60%), 31 s summed over jobs) / FAILED (1 classes: test_lanepilot.RepeatReviewCut) [ran] [tree 4cb791d781a9] [world c30dcdb9a4] (2026-12-02T18:52:09Z)
- (ac 3) `timeout 590 python3 plugin/tests/run.py test_lanepilot -k RepeatReviewCut 2>&1 | tail -25` → exit 0 · Ran 8 tests in 19.3s (1 jobs, 14 at a time; slowest: RepeatReviewCut 5s; cpu 3.5 s; waited 12 s of 19 s wall for a slot (63%), 12 s summed over jobs) / OK [ran] [tree 7319ca2a3367] [world c30dcdb9a4] (2026-12-02T18:52:53Z)
- (ac 2) `timeout 590 python3 plugin/tests/run.py test_lanepilot -k AuditRepeatServedFromCache 2>&1 | grep -v "CPU slot" | head -60` → ✗ exit 1 · Ran 2 tests in 58.9s (1 jobs, 14 at a time; slowest: AuditRepeatServedFromCache 6s; cpu 3.1 s; waited 40 s of 59 s wall for a slot (68%), 40 s summed over jobs) / FAILED (1 classes: test_lanepilot.AuditRepeatServedFromCache) [ran] [tree 7319ca2a3367] [world c30dcdb9a4] (2026-12-02T18:55:02Z)
- (ac 2) `timeout 590 python3 plugin/tests/run.py test_lanepilot -k AuditRepeatServedFromCache 2>&1 | grep -v "CPU slot" | tail -4` → exit 0 · Ran 2 tests in 30.1s (1 jobs, 14 at a time; slowest: AuditRepeatServedFromCache 5s; cpu 2.9 s; waited 20 s of 30 s wall for a slot (67%), 20 s summed over jobs) / OK [ran] [tree b1e9a2fcf515] [world c30dcdb9a4] (2026-12-02T18:55:43Z)
## Log
- 2026-11-29T23:27:57Z created
- 2026-12-01T03:22:17Z set scope=['plugin/lib/sampo/sentinel.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_sentinel.py', 'plugin/tests/test_lanepilot.py']
- 2026-12-02T17:20:50Z planning pass: wrote approach, criteria from one model call
- 2026-12-02T17:25:51Z lane: ~/.claude/foreman.lanes/T-8422 on foreman/T-8422
- 2026-12-02T17:26:08Z focused
- 2026-12-02T17:26:08Z predicted from its closes: 35 min, 1 attempt(s)
- 2026-12-02T17:26:34Z focused
- 2026-12-03T05:54:49Z lane removed: ~/.claude/foreman.lanes/T-8422 (branch foreman/T-8422 kept: not merged)
- 2026-12-03T05:57:25Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8422.builder.md
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6846 [FIX M, active, 2 steps] Batch: The pilot's 'tip moved during review' e…; The lane pilot reports 'tip moved X->X'… — lesson: none: the lane's branch carries merge…
- T-7466 [FIX M, blocked, 4 steps] Lane pilot stops stalling: a fix round can edit in a lane with no focused task, and a changes-asked lane does not wait … — lesson: a spe…
- T-6738 [FEATURE M, blocked, 4 steps] Batch: Flaky test classes are read from the ru…; Express lane: perf and safety lanes are…; Flaky under load:…
- decision 2026-11-30: [cites: T-5707 comment at lanepilot.py fix loop; reviewer intent finding (HIGH)] [confidence: 70%] After a fix round, clean lenses keep reading the …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_baseline_close.py, plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py, plugin/tests/test_sentinel.py
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/sentinel.py, plugin/tests/test_lanepilot.py, plugin/tests/test_sentinel.py; re-ground the plan against them before editing
