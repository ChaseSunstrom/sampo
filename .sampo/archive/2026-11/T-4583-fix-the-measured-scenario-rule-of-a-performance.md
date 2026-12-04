---
id: T-4583
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-13T19:02:15Z
updated: 2026-11-14T07:14:44Z
inferred_deps: [T-4579]
inferred_why: T-4579: named in its request
builder_model: haiku
base: 85d8dbf127e46ddb6928d51a319e750c21ca67ac
base_tree: 9900f27310679b7718e73197b21ce4779cfd8806
predict_minutes: 40
predict_attempts: 1
plan0_at: 2026-11-14T04:21:08Z
plan0_scope: []
builder_returned: 2026-11-14T04:41:31Z
lane_stop: merged 2026-11-14T07:12:23Z
verified: strong
unproven: [docs]
lane_verified: 274884e52a2a81976011abff29f1d09eed3b0989
---
# FIX: the measured-scenario rule of a PERFORMANCE plan (T-4579) matches the scenario…
## Raw request
> FIX: the measured-scenario rule of a PERFORMANCE plan (T-4579) matches the scenario command as a substring of the first criterion's verify, so a verify that only echoes it passes; require the command to run as its own step of the verify
## Interpretation
Reading 1 (chosen): for a PERFORMANCE plan Smith (plugin/lib/sampo/smith.py, T-4579) requires the measured scenario's command in the first criterion's verify, and checks it as a substring. A verify that only mentions the command (echo '<cmd>', a comment, a string argument to another program) passes the rule without running the scenario. Wanted: the rule holds only when the scenario command is run by the verify as a command of its own: the verify, split into its shell steps by the shell-aware splitter Sampo already has, has one step whose words are the scenario command's words (allowing a leading env assignment, time or timeout wrapper the measure itself used). Reading 2 (ruled out): run the verify and watch for the process; costly and racy. Reading 3 (ruled out): exact string equality of the whole verify; a verify may add an assertion step after the scenario.
## Assumptions (confidence)
## Acceptance criteria
- [x] a PERFORMANCE plan whose first criterion's verify only mentions the measured scenario's command (echoed or quoted as an argument) is refused, and one that runs it as its own step (alone, before an assertion step, or under a timeout wrapper) is accepted — verify with `python3 plugin/tests/run.py test_perf_scenario_step`
## Non-goals
No extra model call; no running of the verify at plan time; non-PERFORMANCE plans untouched.
## Approach (options → choice → why)
1) use what exists: the T-4579 gate in smith.py, and the command splitter the guard and the piped-gate rule already use (find it: fmguard / core's shell step splitting with shlex); compare step word lists, not substrings. Measure: tests: echo of the command refused; the command inside quotes as an argument refused; the command as its own step accepted; with && assertion after accepted; with timeout N prefix accepted. Likely outcome: the gate cannot be passed by mention; fails if: the scenario is itself a compound line (then every step of it must appear in order). 2) require the verify to equal the scenario exactly. Likely outcome: strict; fails if: a real plan adds an assertion. 3) do less: reject verifies starting with echo. Likely outcome: this shape only; fails if: any other mention. Choice 1 (85%).
## Risks and rollback
Risk: a valid verify written with a wrapper the rule does not know is refused; the refusal names the step it looked for so the planner's next reply can fix it. Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] read T-4579's gate and the existing shell step splitter; failing tests in plugin/tests/test_perf_scenario_step.py; the step comparison; the refusal text naming the step; map note in a docs/map shard
## Resume here
## Docs impact
docs/map/ops-3.md, one clause added to the T-4579 measure-first line.
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_perf_scenario_step` → exit 0 · Ran 8 tests in 10.2s (1 jobs, 8 at a time; slowest: ScenarioStep 3s; cpu 5.9 s) / OK [ran] [tree 293a66591b45] [world c30dcdb9a4] (2026-11-14T04:25:24Z)
- (audit intent) `review of the rule and report: the scenario's steps must appear among the verify's parsed steps in order, using the guard's tokenizer and wrapper stripper; refused: echo, comment, quoted argument, extra flag; accepted: bare, timeout, time, env assignment, redirect, assertion step before or after; fallback to the old substring test if the reader raises` → held: test_perf_scenario_step green red-first; known and accepted: a step under || counts, bash -c wrapping is refused with a message naming what is wanted; no new parser, no prompt growth [tree c4b3b89e37a6] (2026-11-14T04:41:33Z)
- (audit edge) `review of the rule and report: the scenario's steps must appear among the verify's parsed steps in order, using the guard's tokenizer and wrapper stripper; refused: echo, comment, quoted argument, extra flag; accepted: bare, timeout, time, env assignment, redirect, assertion step before or after; fallback to the old substring test if the reader raises` → held: test_perf_scenario_step green red-first; known and accepted: a step under || counts, bash -c wrapping is refused with a message naming what is wanted; no new parser, no prompt growth [tree c4b3b89e37a6] (2026-11-14T04:41:33Z)
- (audit adversary) `review of the rule and report: the scenario's steps must appear among the verify's parsed steps in order, using the guard's tokenizer and wrapper stripper; refused: echo, comment, quoted argument, extra flag; accepted: bare, timeout, time, env assignment, redirect, assertion step before or after; fallback to the old substring test if the reader raises` → held: test_perf_scenario_step green red-first; known and accepted: a step under || counts, bash -c wrapping is refused with a message naming what is wanted; no new parser, no prompt growth [tree c4b3b89e37a6] (2026-11-14T04:41:34Z)
- `python3 plugin/tests/run.py test_perf_scenario_step` → ✗ exit 1 · Ran 8 tests in 16.0s (1 jobs, 8 at a time; slowest: ScenarioStep 3s; cpu 7.1 s) / FAILED (1 classes: test_perf_scenario_step.ScenarioStep) (start tree + this task's tests) [ran] [tree 293a66591b45] [world c30dcdb9a4] (2026-11-14T04:42:01Z)
- `python3 plugin/tests/run.py test_perf_scenario_step` → exit 0 · Ran 0 tests in 4.5s (0 jobs, 8 at a time; slowest: ; cpu 2.5 s); 8 more green in the cache / OK [ran] [tree 293a66591b45] [world c30dcdb9a4] (2026-11-14T04:42:01Z)
- (audit intent) `re-read at the lane tip after merging the trunk (T-4595's plan_says kept beside the T-4583 step check in smith.py; T-4606 carries T-4583's commits because its worktree was cut from that lane)` → held: test_perf_scenario_step, test_smith_speed_up_plan, test_perf_measure_first, test_task_verbs_in_lane green on the merged tip [tree 9900f2731067] (2026-11-14T06:27:04Z)
- (audit edge) `re-read at the lane tip after merging the trunk (T-4595's plan_says kept beside the T-4583 step check in smith.py; T-4606 carries T-4583's commits because its worktree was cut from that lane)` → held: test_perf_scenario_step, test_smith_speed_up_plan, test_perf_measure_first, test_task_verbs_in_lane green on the merged tip [tree 9900f2731067] (2026-11-14T06:27:04Z)
- (audit adversary) `re-read at the lane tip after merging the trunk (T-4595's plan_says kept beside the T-4583 step check in smith.py; T-4606 carries T-4583's commits because its worktree was cut from that lane)` → held: test_perf_scenario_step, test_smith_speed_up_plan, test_perf_measure_first, test_task_verbs_in_lane green on the merged tip [tree 9900f2731067] (2026-11-14T06:27:05Z)
- (ac 1) `python3 plugin/tests/run.py test_perf_scenario_step` → exit 0 · Ran 0 tests in 1.8s (0 jobs, 8 at a time; slowest: ; cpu 1.6 s); 8 more green in the cache / OK [ran] [tree 1a58a12c1e7e] [world c30dcdb9a4] (2026-11-14T07:12:30Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip dddb8f425)` → as recorded before the merge, after lane tip dddb8f425 [tree 1a58a12c1e7e] (2026-11-14T07:12:30Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip dddb8f425)` → as recorded before the merge, after lane tip dddb8f425 [tree 1a58a12c1e7e] (2026-11-14T07:12:30Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip dddb8f425)` → as recorded before the merge, after lane tip dddb8f425 [tree 1a58a12c1e7e] (2026-11-14T07:12:30Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip dddb8f425)` → as recorded before the merge, after lane tip dddb8f425 [tree 1a58a12c1e7e] (2026-11-14T07:12:30Z)
## Log
- 2026-11-13T19:02:15Z created
- 2026-11-14T04:20:31Z planned: it has criteria and steps
- 2026-11-14T04:20:35Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4583.builder.md
- 2026-11-14T04:21:08Z focused
- 2026-11-14T04:21:08Z predicted from its closes: 40 min, 1 attempt(s)
- 2026-11-14T04:41:28Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-14T04:41:31Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-14T07:12:23Z merged worktree-agent-a10150430824954b0 in merge train
- 2026-11-14T07:12:42Z done
- 2026-11-14T07:12:55Z committed ee1939a4c (1 file)
- 2026-11-14T07:13:00Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a10150430824954b0
- 2026-11-14T07:14:44Z verified: the full suite is green on 05fd7de58, which contains 274884e52
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4357 [FIX M, done, 4 steps] Sampo code on local models: loops are still the top failure class after the… — lesson: Before a count drives a plan, open the raw records b…
- T-4579 [FIX M, done, 2 steps] FIX: on a PERFORMANCE request Smith plans from the user's guessed cause without… — lesson: A request that names a cause is a hypothesis; fo…
- T-2807 [CLEAN M, done, 3 steps] The foreman-ui mod says Sampo on screen: pane, band, toasts, README and tools text (T-2742 step 5) — lesson: Merge overlapping renames by…
- decision 2026-11-04: Recommendation: build Sampo's own model family generic across every Sampo project in this order — the training lake (T-2974), a retrieval baseline d…
## Close fields
CHANGELOG: A PERFORMANCE plan's first criterion must now run the measured scenario's command as a step of its own, not just mention it in an echo, a comment or a quoted argument (T-4583).
TITLE: Require the measured scenario to run as its own step of the first verify (T-4583)
LESSON: A gate that matches a command by substring accepts any mention of it; compare parsed steps from the shell-aware reader the guard already uses.
NUMBERS: none: a correctness fix with no speed or size measure.
DOCS: docs/map/ops-3.md, one clause added to the T-4579 measure-first line.
WHY-NOT-CAUGHT: The T-4579 tests only covered a timed part versus the whole scenario, never a verify that merely echoes or quotes the command, so the substring test passed every mention.
## Measurements
none: a correctness fix with no speed or size measure.
## Why not caught
The T-4579 tests only covered a timed part versus the whole scenario, never a verify that merely echoes or quotes the command, so the substring test passed every mention.
## Lessons
- A gate that matches a command by substring accepts any mention of it; compare parsed steps from the shell-aware reader the guard already uses.
## Files touched
- plugin/tests/test_perf_scenario_step.py
- plugin/lib/sampo/smith.py
- docs/map/ops-3.md
- CHANGELOG.md
- docs/map/files-lib-4.md
- docs/map/ops-2.md
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/train.py
- plugin/tests/test_land_empty_lane.py
- plugin/tests/test_smith_speed_up_plan.py
