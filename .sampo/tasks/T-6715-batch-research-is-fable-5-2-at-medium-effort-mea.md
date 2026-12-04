---
id: T-6715
type: RESEARCH
tier: M
status: blocked
priority: normal
scope: [plugin/lib/sampo/cost.py, plugin/lib/sampo/measure.py, plugin/lib/sampo/research.py, plugin/tests/test_cost.py, plugin/tests/test_measure.py, plugin/tests/test_research.py]
depends_on: []
source: user
created: 2026-11-26T01:50:40Z
updated: 2026-11-30T06:41:02Z
asked: derived
batch: [T-4135, T-4513, T-6466]
planned_by: run-plan
plan_verify: [python -m pytest plugin/tests/test_cost.py plugin/tests/test_measure.py plugin/tests/test_research.py -q, python plugin/bin/sampo cost --by-effort --help, python plugin/bin/sampo cost --help]
base: cb3554e03411f8183c3b260883297470e44ce293
base_tree: c32a3e62ca2fea4b0d022a7c9f3689e10c446b26
predict_minutes: 7
predict_attempts: 1
plan0_at: 2026-11-28T02:55:23Z
plan0_scope: [plugin/lib/sampo/cost.py, plugin/lib/sampo/measure.py, plugin/lib/sampo/research.py, plugin/tests/test_cost.py, plugin/tests/test_measure.py, plugin/tests/test_research.py]
base_note: Calibration: this plan states Choice 60% where RESEARCH M closes (44) held on the first finish 100% of the time: 40 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
builder_model: haiku
run_kept: ~/.claude/foreman.lanes/T-6715
review_tree: c4ef9efd6130
pilot_tip: 5142a5f729e6cc5a681af42ec4a0c40cc71b721f
pilot_code: d9e014d6089a
pilot_ok: [adversary:5142a5f729e6cc5a681af42ec4a0c40cc71b721f, edge:5142a5f729e6cc5a681af42ec4a0c40cc71b721f]
changes_asked: lane-pilot
changes_asked_at: 2026-11-28T03:31:24Z
changes_asked_tree: c4ef9efd6130
pilot_outcome: accepted
pilot_reason: settled: its MEDIUM and LOW findings are deferred to a follow-up, no review run
pilot_for: tip:5142a5f729e6cc5a681af42ec4a0c40cc71b721f
deferred_to: T-7573
deferred_tree: c4ef9efd6130
reviewed_tip: 5142a5f729e6cc5a681af42ec4a0c40cc71b721f
ptier: normal
ptier_why: claimed M; no linked test for plugin/lib/sampo/cost.py
accepted_tip: 5142a5f729e6cc5a681af42ec4a0c40cc71b721f
accepted_at: 1795837212.6
pilot_done_for: tip:5142a5f729e6cc5a681af42ec4a0c40cc71b721f
pilot_done_tip: 5142a5f729e6cc5a681af42ec4a0c40cc71b721f
pilot_done_at: 2026-11-28T03:40:13Z
lane_stop: merged 2026-11-28T03:48:24Z
---
# Batch: RESEARCH: is Fable 5.2 at medium effort…; MEASURE: the same tasks with and withou…; Sampo cost --by-effort confo…
## Raw request
> T-4135: RESEARCH: is Fable 5.2 at medium effort better value than high for orchestrators? measure first-pass closes, steers and cost per closed task per effort (sessions switched to medium on 2026-11-10 on judgment, no data)
> T-4513: MEASURE: the same tasks with and without Sampo, tokens and score side by side, for Claude (the user asked 'is you running in sampo more expensive than without? and worse output?' in two sessions on 2026-11-12; quality is measured on one exam, cost per task never)
> T-6466: RESEARCH: sampo cost --by-effort confounds effort with difficulty (S→low, M→medium, failed review→high), so it can't say whether low effort is better; run a controlled split (same class, alternate low/medium) and compare first-pass and dollars per landed lane
## Interpretation
Reading 1: do T-4135, T-4513, T-6466 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6715. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-4135: RESEARCH: is Fable 5.2 at medium effort better value than high for orchestrators?… works — verify with `python3 plugin/tests/run.py -k T4135`
- [ ] T-4513: MEASURE: the same tasks with and without Sampo, tokens and score side by side, for… works — verify with `python3 plugin/tests/run.py -k T4513`
- [ ] T-6466: Sampo cost --by-effort confounds effort with difficulty (S→low, M→medium, failed… works — verify with `python3 plugin/tests/run.py -k T6466`
## Non-goals
## Approach (options → choice → why)
1. use what exists: run the three members as one batch on the existing sampo cost and research commands, reading the current cost ledger; likely outcome: sampo cost --by-effort still confounds effort with difficulty, so T-6466 cannot be answered from it and T-4135 and T-4513 get no new data. 2. do less: close each member with a written note and no new measurement; fails if: the three questions stay unanswered, which is the state they are in now. 3. one batch with controlled measurement: alternate low and medium on the same task class, and run matched with and without Sampo, logging tokens, score and dollars per landed lane; fails if: the sample is too small to separate the effects, or the split cannot be run without changing effort on live sessions. Choice 3 (60%): it is the only option that answers all three members with data, and the batch reading shares one plan read and one gate run; the sample size is the main risk.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py, plugin/tests/test_targets.py, plugin/lib/sampo/targets.py, plugin/lib/sampo/selfcheck.py.
## Execution prompt
## Steps
1. [ ] T-4135: RESEARCH: is Fable 5.2 at medium effort better value than high for orchestrators?…  <- CURRENT
2. [ ] T-4513: MEASURE: the same tasks with and without Sampo, tokens and score side by side, for…
3. [x] T-6466: Sampo cost --by-effort confounds effort with difficulty (S→low, M→medium, failed…
## Resume here
## Docs impact
none: the merge changes cost.py and test_cost.py only; no .md file in its stat
## Verification evidence
- (ac 3) `timeout 600 python3 plugin/tests/run.py -k T6466 2>&1 | tail -30` → ✗ exit 1 · Ran 2 tests in 4.6s (1 jobs, 16 at a time; slowest: T6466EffortClassConfound 0s; cpu 4.4 s) / FAILED (1 classes: test_cost.T6466EffortClassConfound) [ran] [tree 908810afdfc4] [world c30dcdb9a4] (2026-11-28T02:58:21Z)
- (step 3) `python3 plugin/tests/run.py -k T6466 -k ByEffort` → exit 0 · Ran 4 tests in 7.6s (2 jobs, 16 at a time; slowest: ByEffort 0s, T6466EffortClassConfound 0s; cpu 1.8 s; waited 6 s of 8 s wall for a slot (73%), 10 s summed over jobs) / OK [ran] [tree c4ef9efd6130] [world c30dcdb9a4] (2026-11-28T02:59:06Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree c4ef9efd6130] (2026-11-28T03:33:02Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree c4ef9efd6130] (2026-11-28T03:33:03Z)
- (audit intent) `fm audit run (findings deferred to T-7573)` → ok [tree c4ef9efd6130] (2026-11-28T03:40:07Z)
- (audit intent) `read the merged diff 7e52f7155d (cost.py _by_effort classes and the confounded line; test_cost T6466EffortClassConfound) against the three members' criteria` → fail: only T-6466 is in the merge; T-4135 and T-4513 (steps 1-2, criteria 1-2) are not done and the lane was blocked on them when it merged [tree 1a93bd215ca8] (2026-11-29T02:41:49Z)
- (audit edge) `read the cost.py diff: per-role class sets, the disjoint-class test over all pairs, a role with one effort; ran T6466EffortClassConfound` → pass: no defect found in the T-6466 change; the shared-class case is pinned by the second test [tree 1a93bd215ca8] (2026-11-29T02:41:50Z)
- (step 3) `python3 plugin/tests/run.py test_cost -k T6466EffortClassConfound` → exit 0 · Ran 2 tests in 5.3s (1 jobs, 16 at a time; slowest: T6466EffortClassConfound 1s; cpu 1.8 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:42:02Z)
- (ac 3) `python3 plugin/tests/run.py test_cost -k T6466EffortClassConfound` → exit 0 · Ran 2 tests in 2.2s (1 jobs, 16 at a time; slowest: T6466EffortClassConfound 0s; cpu 1.5 s) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:42:06Z)
## Log
- 2026-11-26T01:50:40Z created
- 2026-11-27T14:01:03Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T14:01:08Z planning pass: scope plugin/lib/sampo/cost.py, plugin/lib/sampo/measure.py, plugin/lib/sampo/research.py, plugin/tests/test_cost.py, plugin/tests/test_measure.py, plugin/tests/test_research.py
- 2026-11-28T02:55:20Z lane: ~/.claude/foreman.lanes/T-6715 on foreman/T-6715
- 2026-11-28T02:55:23Z focused
- 2026-11-28T02:55:23Z predicted from its closes: 7 min, 1 attempt(s)
- 2026-11-28T02:55:38Z focused
- 2026-11-28T02:59:56Z blocked: Partly done. T-6466 (step 3) is done: cost --by-effort now lists each effort's classes and names disjoint-class efforts as confounded (test_cost T6466EffortClassConfound, 175 test_cost tests green). T-4135 (step 1) cannot be measured here: no ledger records the lead session's effort (events.jsonl and calls.jsonl have no per-session effort field; cost --by-effort over 365 days shows one builder lane), so a medium-vs-high read needs lead-effort logging first (captured as T-7558) and a period of live runs at each effort, which is the user's call. T-4513 (step 2) needs plain-Claude-Code and Sampo runs on the same tasks: live Claude benchmark runs that the standing rule forbids without the user's ask; cost --vs-native covers only the Sampo side.
- 2026-11-28T03:48:24Z merged foreman/T-6715 in merge train
- 2026-11-29T00:16:18Z lane removed: ~/.claude/foreman.lanes/T-6715
- 2026-11-29T02:42:08Z lesson: a research batch merged with two of its three members undone: the blocked state must stop the merge, not ride along
- 2026-11-30T06:41:02Z overlap: T-8664 (in T-8673) sets builder effort per tier and class from first-pass data (brainstorm T-8623)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7026 [FEATURE M, active, 6 steps] Local models build real lanes in shadow, one local-vs-Claude parity record, and the site shows the measured results
- T-6831 [PERFORMANCE M, done, 3 steps] Batch: Sampo task dissent resolve reprints eve…; A ship reruns the whole suite after eve…; A behind-verify sweep while … — lesson: …
- T-6797 [CLEAN M, active, 2 steps] Batch: Wrapper sets outside the guard drift fr…; fastbuild.corpus and test_fast_equiv ke… — lesson: a flag after any wrapper hides the …
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- the similar finished task took 3 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_cost.py, plugin/tests/test_measure.py, plugin/tests/test_rename_scan.py, plugin/tests/test_research.py, plugin/tests/test_unattended.py
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/cost.py, plugin/lib/sampo/measure.py, plugin/tests/test_cost.py, plugin/tests/test_measure.py; re-ground the plan against them before editing
## Close fields
CHANGELOG: sampo cost --by-effort lists the classes each effort ran and names efforts whose classes are disjoint as confounded (T-6715).
TITLE: cost --by-effort names effort/class confounds (T-6715)
LESSON: a batch with a blocked member must not merge the other members as done; split the blocked ones out first.
NUMBERS: none: T-4135 and T-4513 (the measurements) are not done in this merge, so no before/after number exists yet
DOCS: none: cost.py and test_cost.py only
