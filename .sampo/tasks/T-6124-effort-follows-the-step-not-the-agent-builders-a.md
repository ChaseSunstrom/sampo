---
id: T-6124
type: FEATURE
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-23T03:32:06Z
updated: 2026-11-23T04:32:48Z
asked: verbatim
builder_model: haiku
base: 24d07327254b74f8ad1e8fe5668b947ee09ec79a
base_tree: 352da69b647cd165e2de66cf4cac75813213c1b1
predict_minutes: 40
predict_attempts: 1
plan0_at: 2026-11-23T03:49:07Z
plan0_scope: []
base_note: Calibration: this plan states Choice 75% where FEATURE M closes (858) held on the first finish 96% of the time: 21 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
pilot_for: 2026-11-23T04:16:06Z
pilot_done_for: 2026-11-23T04:16:06Z
pilot_done_tip: 553c18b33498562e7642071678f28c0340aefd78
pilot_outcome: exception
builder_returned: 2026-11-23T04:16:06Z
reviewed_tip: 553c18b33498562e7642071678f28c0340aefd78
ptier: normal
ptier_why: agent-driving prose: plugin/agents/fm-builder.md, plugin/skills/intake/references/delegate.md
accepted_tip: 553c18b33498562e7642071678f28c0340aefd78
accepted_at: 1795407378.6
lane_stop: merged 2026-11-23T04:23:08Z
verified: strong
unproven: [docs]
---
# Effort follows the step, not the agent. Builders and reviewers launch at a lower…
## Raw request
> FEATURE!: Effort follows the step, not the agent. Builders and reviewers launch at a lower reasoning effort: low for S tier and trivial depth, medium otherwise, set through Sampo's agent definitions and headless child flags. They escalate one level on a failed fix round or a reviewer's HIGH finding, and each escalation is logged with its reason. Measure per role and effort on real lanes, not benchmarks: thinking share of output, first-pass rate and rounds. A class whose first-pass rate drops more than 5 points under 20 lanes goes back up automatically. Thinking is about 30% of a Haiku builder's cost today.
> CONTEXT: the user (2026-11-22): "I don't want to just integrate headroom, but remake its features in sampo if it would actually be useful… that's what I mean when I say decrease cost and token spend… genuinely groundbreaking ideas". Measured over 48 h of this project's transcripts by scratchpad tokmeasure.py. Cost is in input-token equivalents: cache read 0.1, cache write 1.25 (5 m) or 2 (1 h), output 5.
> DONE-WHEN: an S lane's builder and its lenses launch at low effort and an M lane's at medium; a failed round escalates one level; the per-effort record and the auto-revert work against stub records :: python3 plugin/tests/run.py test_lanes -k EffortByStep
## Interpretation
Thinking is about 30% of a Haiku builder's cost and 66-81% of a reviewer's output (48 h measured). Today's efforts are: builders medium for S and high for M (lanes.py near line 5728); a light process tier is medium (light_model); the fm-builder and fm-reviewer agent files say high; and the pilot's headless claude -p reviewers and fixer pass no --effort, so they inherit the user's default (high, xhigh in this repo). Reading 1 (chosen): one effort table in lanes.py. Builder: low for a trivial/small process tier or an S brief, medium for M. Each failed review round on the task, or a CRITICAL/HIGH reviewer finding on its last round, raises the next builder or fixer one level (capped at high), logged on the task as 'effort raised to X: <why>'. The pilot's reviewers get --effort from the review depth: low for trivial/small, medium for normal, high for risky, full or a sensitive adversary. The pilot's fixer starts at medium and goes to high after a failed fix round. Each launch writes a lane_effort ledger event (role, effort, class). A per-class gate in the shape of workset.gate compares first-pass rates (outcomes._first_finish): once a class (type/tier) has 20 or more lanes at the lowered effort and its first-pass rate is more than 5 points under that class's earlier lanes, it goes back up one level, logged once. sampo cost --by-effort shows, per role and effort: lanes, thinking share of output, first-pass rate and rounds. FOREMAN_EFFORT=off restores today's mapping. Reading 2: one fixed lower effort for every role, with no gate. Ruled out: the request asks for escalation and an automatic revert.
## Assumptions (confidence)
## Acceptance criteria
- [x] effort follows the step, not the agent: lane brief prints effort low for an S brief and a light process tier and medium for an M brief; after one failed review round, or a HIGH finding on the last round, the next brief is one level up and the task log says why; FOREMAN_EFFORT=off gives today's medium/high — verify with `python3 plugin/tests/run.py test_lanes -k EffortByStep`
- [x] the pilot's reviewer argv carries --effort low for a trivial/small lane, medium for normal and high for risky, full or a sensitive adversary; the fix argv is medium, then high after a failed fix round; each launch writes a lane_effort event — verify with `python3 plugin/tests/run.py test_lanepilot -k EffortByStep`
- [x] the class gate: 20 lowered-effort lanes of a class first-passing more than 5 points under that class's earlier lanes put it back up one level, logged once; 19 lanes, or a smaller drop, change nothing — verify with `python3 plugin/tests/run.py test_lanes -k EffortGate`
- [x] sampo cost --by-effort prints per role and effort the lanes, thinking share of output, first-pass rate and rounds, from stub lane transcripts and events — verify with `python3 plugin/tests/run.py test_cost -k ByEffort`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: the effort line in lanes.py's builder_brief and light_model, escalation() and failed_rounds() (T-6101), the per-class first-pass gate in workset.gate/class_gate with outcomes._first_finish, ledger events, lanepilot's claude -p argv builders, and cost.py's per-session readers. It fails if a lower effort raises rounds enough to cost more overall; the gate compares first-pass rates and the readout shows rounds, so a class whose rounds rise is visible and reverts. 2) A bandit that learns the best effort per class. It fails because it needs hundreds of lanes per class to converge and hides why a level was picked. 3) Do less: lower only the builders. It fails because the reviewers' thinking, 66-81% of their output, stays. Choice 1 (75%).
## Risks and rollback
A lower effort can raise review rounds and cost more overall; the per-class gate reverts a class whose first-pass rate drops more than 5 points, and the --by-effort readout shows rounds. Rollback: FOREMAN_EFFORT=off restores today's mapping with no code change.
## Execution prompt
## Steps
1. [x] test-first: EffortByStep (test_lanes, test_lanepilot), EffortGate and ByEffort, red on trunk
2. [x] lanes.py effort table, escalation by failed round or HIGH finding with the log line, lane_effort events, class gate, FOREMAN_EFFORT=off
3. [x] lanepilot reviewer and fixer --effort; cost.py --by-effort readout; docs/map line and the agent files' effort comments
## Resume here
<!-- auto -->
- 2026-11-23T04:07:35Z step 1/3: test-first: EffortByStep (test_lanes, test_lanepilot), EffortGate and ByEffort, red on trunk
- git: worktree-agent-a0c061cfd39485bc9; 12 uncommitted: docs/map/files-lib-5.md, plugin/agents/fm-builder.md, plugin/lib/sampo/auditrun.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/cost.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/skills/intake/references/delegate.md, plugin/tests/test_cost.py, plugin/tests/test_lanepilot.py
- touched since last checkpoint: plugin/lib/sampo/auditrun.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cost.py, plugin/lib/sampo/cli.py, plugin/tests/test_lanepilot.py, plugin/skills/intake/references/delegate.md, plugin/agents/fm-builder.md, docs/map/files-lib-5.md
## Docs impact
plugin/agents/fm-builder.md, plugin/skills/intake/references/delegate.md, docs/map/files-lib-5.md
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanes -k EffortByStep` → ✗ exit 1 · Ran 7 tests in 7.7s (1 jobs, 16 at a time; slowest: EffortByStep 3s; cpu 6.7 s) / FAILED (1 classes: test_lanes.EffortByStep) [ran] [tree 81e6b01723fb] [world c30dcdb9a4] (2026-11-23T03:54:07Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot -k EffortByStep` → ✗ exit 1 · Ran 4 tests in 3.6s (1 jobs, 16 at a time; slowest: EffortByStep 2s; cpu 2.9 s) / FAILED (1 classes: test_lanepilot.EffortByStep) [ran] [tree 81e6b01723fb] [world c30dcdb9a4] (2026-11-23T03:54:15Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k EffortGate` → ✗ exit 1 · Ran 6 tests in 1.2s (1 jobs, 16 at a time; slowest: EffortGate 0s; cpu 1.0 s) / FAILED (1 classes: test_lanes.EffortGate) [ran] [tree 81e6b01723fb] [world c30dcdb9a4] (2026-11-23T03:54:18Z)
- (step 1) `python3 plugin/tests/run.py test_cost -k ByEffort` → ✗ exit 1 · Ran 18 tests in 3.1s (1 jobs, 16 at a time; slowest: ByEffort 2s; cpu 2.5 s) / FAILED (1 classes: test_cost.ByEffort) [ran] [tree 81e6b01723fb] [world c30dcdb9a4] (2026-11-23T03:54:24Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k EffortByStep` → exit 0 · Ran 7 tests in 3.0s (1 jobs, 16 at a time; slowest: EffortByStep 2s; cpu 2.7 s) / OK [ran] [tree d10cac33f003] [world c30dcdb9a4] (2026-11-23T03:56:26Z)
- (step 2) `python3 plugin/tests/run.py test_lanes -k EffortGate` → exit 0 · Ran 6 tests in 1.4s (1 jobs, 16 at a time; slowest: EffortGate 0s; cpu 1.1 s) / OK [ran] [tree d10cac33f003] [world c30dcdb9a4] (2026-11-23T03:56:30Z)
- (step 2) `python3 plugin/tests/run.py test_ptier_plan_gate` → exit 0 · Ran 0 tests in 3.9s (0 jobs, 16 at a time; slowest: ; cpu 3.1 s); 23 more green in the cache / OK [ran] [tree d10cac33f003] [world c30dcdb9a4] (2026-11-23T03:57:05Z)
- (step 3) `python3 plugin/tests/run.py test_lanepilot -k EffortByStep` → exit 0 · Ran 4 tests in 3.5s (1 jobs, 16 at a time; slowest: EffortByStep 2s; cpu 2.9 s) / OK [ran] [tree 1ec2ddc998fd] [world c30dcdb9a4] (2026-11-23T03:58:43Z)
- (step 3) `python3 plugin/tests/run.py test_cost -k ByEffort` → exit 0 · Ran 18 tests in 3.4s (1 jobs, 16 at a time; slowest: ByEffort 2s; cpu 2.7 s) / OK [ran] [tree 7b1ba101f359] [world c30dcdb9a4] (2026-11-23T04:00:13Z)
- (step 3) `python3 plugin/tests/run.py test_run -k EnvClassified` → exit 0 · Ran 1 tests in 1.1s (1 jobs, 16 at a time; slowest: EnvClassified 0s; cpu 0.9 s) / OK [ran] [tree b369ece85067] [world c30dcdb9a4] (2026-11-23T04:08:08Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k EffortByStep` → exit 0 · Ran 7 tests in 4.1s (1 jobs, 16 at a time; slowest: EffortByStep 3s; cpu 3.5 s) / OK [ran] [tree b369ece85067] [world c30dcdb9a4] (2026-11-23T04:08:32Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k EffortByStep` → exit 0 · Ran 4 tests in 3.2s (1 jobs, 16 at a time; slowest: EffortByStep 2s; cpu 2.5 s) / OK [ran] [tree b369ece85067] [world c30dcdb9a4] (2026-11-23T04:08:36Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k EffortGate` → exit 0 · Ran 6 tests in 1.3s (1 jobs, 16 at a time; slowest: EffortGate 0s; cpu 1.0 s) / OK [ran] [tree b369ece85067] [world c30dcdb9a4] (2026-11-23T04:08:38Z)
- (ac 4) `python3 plugin/tests/run.py test_cost -k ByEffort` → exit 0 · Ran 18 tests in 3.4s (1 jobs, 16 at a time; slowest: ByEffort 2s; cpu 2.5 s) / OK [ran] [tree b369ece85067] [world c30dcdb9a4] (2026-11-23T04:08:42Z)
- (step 3) `python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 27 tests in 13.9s (8 jobs, 16 at a time; slowest: DocsProof 3s, TaskLifecycle 1s, DocTrace 0s; cpu 14.5 s); 115 more green in the cache / OK [ran] [tree b369ece85067] [world c30dcdb9a4] (2026-11-23T04:09:00Z)
- (ac 4) `python3 plugin/tests/run.py test_cost -k ByEffort` → ✗ exit 1 · Ran 19 tests in 2.3s (1 jobs, 16 at a time; slowest: ByEffort 2s; cpu 2.0 s) / FAILED (1 classes: test_cost.ByEffort) [ran] [tree 26a1b8931e5e] [world c30dcdb9a4] (2026-11-23T04:12:04Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k EffortByStep` → exit 0 · Ran 7 tests in 3.5s (1 jobs, 16 at a time; slowest: EffortByStep 2s; cpu 3.1 s) / OK [ran] [tree 9f42cd42b68e] [world c30dcdb9a4] (2026-11-23T04:12:42Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k EffortByStep` → exit 0 · Ran 4 tests in 2.9s (1 jobs, 16 at a time; slowest: EffortByStep 2s; cpu 2.4 s) / OK [ran] [tree 9f42cd42b68e] [world c30dcdb9a4] (2026-11-23T04:12:45Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k EffortGate` → exit 0 · Ran 6 tests in 1.2s (1 jobs, 16 at a time; slowest: EffortGate 0s; cpu 1.0 s) / OK [ran] [tree 9f42cd42b68e] [world c30dcdb9a4] (2026-11-23T04:12:47Z)
- (ac 4) `python3 plugin/tests/run.py test_cost -k ByEffort` → exit 0 · Ran 19 tests in 2.8s (1 jobs, 16 at a time; slowest: ByEffort 2s; cpu 2.3 s) / OK [ran] [tree 9f42cd42b68e] [world c30dcdb9a4] (2026-11-23T04:12:50Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k EffortOrder` → exit 0 · Ran 1 tests in 2.8s (1 jobs, 16 at a time; slowest: EffortOrder 0s; cpu 1.3 s) / OK [ran] [tree 9f42cd42b68e] [world c30dcdb9a4] (2026-11-23T04:15:37Z)
- (step 3) `python3 plugin/tests/run.py test_lanepilot -k VerdictCache` → exit 0 · Ran 14 tests in 10.8s (14 jobs, 16 at a time; slowest: VerdictCache.test_the_store_is_bounded 2s, VerdictCache.test_a_changed_prompt_version_misses 1s, VerdictCache.test_an_unparsed_lens_is_never_kept 1s; cpu 12.5 s; waited 8 s of 11 s wall for a slot (75%), 53 s summed over jobs; left free slots to others: a priority run 1 s of 11 s wall) / OK [ran] [tree 9f42cd42b68e] [world c30dcdb9a4] (2026-11-23T04:15:49Z)
- (step 3) `python3 plugin/tests/run.py test_cost -k ByEffort` → exit 0 · Ran 19 tests in 4.0s (1 jobs, 16 at a time; slowest: ByEffort 3s; cpu 2.8 s) / OK [ran] [tree 9f42cd42b68e] [world c30dcdb9a4] (2026-11-23T04:15:54Z)
- (audit intent) `read the effort table, raise-on-failed-round/HIGH with log, lane_effort events, class gate in landing order, pilot reviewer/fixer --effort, verdict cache keyed on effort, cost --by-effort launched vs landed` → all four criteria plus the review round [tree 9f42cd42b68e] (2026-11-23T04:16:16Z)
- (audit adversary) `--effort values come only from fixed tables; no task or finding text reaches argv; FOREMAN_EFFORT=off restores the old mapping and keys` → no injection path [tree 9f42cd42b68e] (2026-11-23T04:16:16Z)
- (audit edge) `missing ledger leaves the mapped effort and logs no lift; gate needs 20 lowered lanes and >5 points` → covered by EffortGate and EffortOrder [tree 9f42cd42b68e] (2026-11-23T04:16:16Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k EffortByStep` → exit 0 · Ran 7 tests in 5.9s (1 jobs, 16 at a time; slowest: EffortByStep 4s; cpu 3.8 s) / OK [ran] [tree 7c93bf8b21ae] [world c30dcdb9a4] (2026-11-23T04:24:51Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k EffortByStep` → exit 0 · Ran 4 tests in 6.0s (1 jobs, 16 at a time; slowest: EffortByStep 4s; cpu 3.2 s) / OK [ran] [tree 7c93bf8b21ae] [world c30dcdb9a4] (2026-11-23T04:24:51Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes -k EffortGate` → exit 0 · Ran 6 tests in 2.0s (1 jobs, 16 at a time; slowest: EffortGate 0s; cpu 1.2 s) / OK [ran] [tree 7c93bf8b21ae] [world c30dcdb9a4] (2026-11-23T04:24:51Z)
- (ac 4) `python3 plugin/tests/run.py test_cost -k ByEffort` → exit 0 · Ran 19 tests in 4.6s (1 jobs, 16 at a time; slowest: ByEffort 3s; cpu 2.8 s) / OK [ran] [tree 7c93bf8b21ae] [world c30dcdb9a4] (2026-11-23T04:24:51Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 553c18b33)` → as recorded before the merge, after lane tip 553c18b33 [tree 7c93bf8b21ae] (2026-11-23T04:24:51Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 553c18b33)` → as recorded before the merge, after lane tip 553c18b33 [tree 7c93bf8b21ae] (2026-11-23T04:24:51Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 553c18b33)` → as recorded before the merge, after lane tip 553c18b33 [tree 7c93bf8b21ae] (2026-11-23T04:24:51Z)
## Log
- 2026-11-23T03:32:06Z created
- 2026-11-23T03:48:55Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6124.builder.md
- 2026-11-23T03:49:07Z focused
- 2026-11-23T03:49:07Z predicted from its closes: 40 min, 1 attempt(s)
- 2026-11-23T04:09:23Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-23T04:09:24Z lane pilot: a git attributes file names a driver: .gitattributes sets merge=sampo-map, which the git config defines (git would run it in the pilot's own calls)
- 2026-11-23T04:16:06Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-23T04:16:08Z lane pilot: a git attributes file names a driver: .gitattributes sets merge=sampo-map, which the git config defines (git would run it in the pilot's own calls)
- 2026-11-23T04:23:08Z merged worktree-agent-a0c061cfd39485bc9 in merge train
- 2026-11-23T04:25:12Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T04:25:22Z done
- 2026-11-23T04:25:22Z land: close commit pending
- 2026-11-23T04:32:44Z committed 6b35e2fa2 (1 file)
- 2026-11-23T04:32:48Z land: close committed
- 2026-11-23T04:32:48Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a0c061cfd39485bc9
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6149 [FEATURE M, active, 3 steps] Native output compression: delta reruns, JSON and log shrinkers, fetch saved output by part (Headroom's features remade)
- T-6101 [FEATURE M, done, 2 steps] Haiku is the default Claude model everywhere Sampo picks one: the builder route… — lesson: a default that several readers each spell ou…
- T-5715 [PERFORMANCE M, active, 3 steps] Close and accept audits read the process tier
- decision 2026-11-02: [costly] [cites: user steer 2026-11-02: MOONSHOT.md part A] [check: pending T-2626] Standing rule (MOONSHOT.md part A): the moonshot campaign is que…
- the similar finished task took 2 steps
## Close fields
CHANGELOG: Builders and reviewers launch at effort by step (low for an S or light lane, medium otherwise, one level up per failed review round), FOREMAN_EFFORT=off restores the old mapping, and sampo cost --by-effort shows the result (T-6124)
TITLE: Effort follows the step, not the agent (T-6124)
LESSON: Pick a model's effort from the step's size and the failed rounds it has had, not from the role that runs it, and log each launch's effort so a lift can be measured.
NUMBERS: none: no before/after measured in this lane; sampo cost --by-effort reports the per-effort rows once lanes run.
DOCS: plugin/agents/fm-builder.md, plugin/skills/intake/references/delegate.md, docs/map/files-lib-5.md
LENSES: cost: one `rounds_all` ledger pass per call, last 5000 lines, plus per_lane git work in `--by-effort` only; error: a missing ledger or bad event leaves the mapped effort and logs no lift, fails open to today's mapping; races: effort_gate sticky state depends on load order (see weakest link); test: EffortGate's threshold test fails without the change, since the gate does not exist before it; input: effort values come from fixed tables, no task or finding text reaches argv.
## Measurements
none: no before/after measured in this lane; sampo cost --by-effort reports the per-effort rows once lanes run.
## Lessons
- Pick a model's effort from the step's size and the failed rounds it has had, not from the role that runs it, and log each launch's effort so a lift can be measured.
## Plan gaps
- failed first: step 1 test-first: EffortByStep (test_lanes, test_lanepilot), EffortGate and ByEffort, red on trunk
## Files touched
- plugin/tests/test_lanes.py
- plugin/tests/test_lanepilot.py
- plugin/tests/test_cost.py
- plugin/lib/sampo/lanes.py
- plugin/tests/test_ptier_plan_gate.py
- plugin/lib/sampo/auditrun.py
- plugin/lib/sampo/lanepilot.py
- plugin/lib/sampo/cost.py
- plugin/lib/sampo/cli.py
- plugin/skills/intake/references/delegate.md
- plugin/agents/fm-builder.md
- docs/map/files-lib-5.md
- plugin/tests/run.py
