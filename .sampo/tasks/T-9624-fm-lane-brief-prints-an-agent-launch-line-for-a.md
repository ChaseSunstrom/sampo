---
id: T-9624
type: FIX
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py]
depends_on: []
source: discovered
created: 2026-12-01T18:25:28Z
updated: 2026-12-03T06:11:22Z
asked: derived
builder_model: local
builder_local: jarvis
lane_branch: foreman/T-9624
base: d566f9daa953220c3c6026600e0f988f21b8ca41
base_tree: 92d9ea0cbe9dc9d3e87b481af7d8dec124c30a78
lane_born: 2026-12-02T17:32:34Z
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-12-02T17:32:41Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py]
recoveries: [run_unfinished@2026-12-02T18:10:57Z]
run_kept: ~/.claude/foreman.lanes/T-9624
review_tree: 9637c9d5dbd7
reviewed_tip: 05352300323396ae5bdc9af4f684aa95a5be6166
ptier: small
ptier_why: claimed S
accepted_tip: 05352300323396ae5bdc9af4f684aa95a5be6166
accepted_at: 1796238854.9
pilot_outcome: accepted
pilot_reason: 
lane_stop: refused 2026-12-02T22:06:02Z
lane_stop_tip: 05352300323396ae5bdc9af4f684aa95a5be6166
builder: 2026-12-03T06:11:22Z
---
# fm lane brief prints an Agent launch line for a lane the runner also starts: T-9619 got a runner builder and my Agent builder, which found the task held and stopped (wasted run)
## Raw request
> fm lane brief prints an Agent launch line for a lane the runner also starts: T-9619 got a runner builder and my Agent builder, which found the task held and stopped (wasted run)
## Interpretation
Reading 1 (chosen): `sampo lane brief` prints an Agent launch line (lanes.py builder_brief, `agent = f'{AGENT_HEAD}...'`, printed as `launch:`) even when a `sampo run` queue runner is live for this project and will start the same lane itself (T-9619 got two builders, the second found the task held and stopped). Fix: with a live project runner, the text says the runner starts the lane and prints no Agent line; the JSON keeps its agent field for callers. Reading 2: the duplicate comes from the lead running the lane's Agent line by hand while the runner also starts it; the brief is right and the fix belongs to the lead's skill text. Ruled out: reading 2 alone, because the brief is what prints the duplicate launch line and the task names it.
## Assumptions (confidence)
## Acceptance criteria
- [ ] with a runner live for the project, lane brief says the runner will start the lane and prints no Agent launch line — verify with `python3 plugin/tests/run.py test_lanes -k BriefRunnerOwns`
## Non-goals
## Approach (options → choice → why)
Use what exists: watchdog.runner_alive() already reads /proc for a live `sampo run` (T-8460/T-8230), and builder_brief already branches on the chosen route (LOCAL prints no Agent line). Choice 1 (70%): in builder_brief, when a runner is live for this project (runner_alive scoped by the process cwd equal to the project root) and the route is a Claude builder, print `launch: none: the runner starts it` in the text and set extra runner_owns true in the JSON, leaving agent for callers. Fails if: runner_alive is machine-wide, so a runner on another project would hide a needed Agent line; the scope check above is the fix. Likely outcome: no duplicate builder; a lane the runner skips for a plan gap would then wait, which is the same wait as today's runner-skipped lanes. Choice 2 (20%): read the lane's own worker record (sampo lane list worker row) and print the Agent line only when no worker is assigned. Fails if: the runner assigns the worker a few seconds after the brief, so the race still prints the line. Choice 3 (10%): leave the line and tell the lead in the skill text to check sampo lane list first. Fails if: the lead is a model and skips the check under load (the T-9619 case). Do less: choice 3 is the do-less; it is rejected because the duplicate already happened.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Failing test BriefRunnerOwns in plugin/tests/test_lanes.py: patch watchdog.runner_alive to return True for this project, call builder_brief on a Claude-routed S brief, assert the text has no 'Agent —' line and says the runner starts it, and the JSON runner_owns is true
2. [x] In plugin/lib/sampo/lanes.py builder_brief (near the agent and extra block, ~line 8117-8140), when the route is not LOCAL and watchdog.runner_alive() is true for this project, print the runner line instead of the launch line; keep the agent key in the JSON
3. [x] Green BriefRunnerOwns and the existing brief tests (test_lanes -k Brief) to confirm the no-runner output is unchanged
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes -k BriefRunnerOwns` → ✗ exit 1 · run.py: no test matches test_lanes with -k BriefRunnerOwns [ran] [world c30dcdb9a4] (2026-12-01T18:27:19Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_lanes -k BriefRunnerOwns 2>&1 | tail -30` → exit 0 · Ran 3 tests in 8.2s (1 jobs, 14 at a time; slowest: BriefRunnerOwns 3s; cpu 2.6 s) / OK [ran] [tree 8a4b5d3a1880] [world c30dcdb9a4] (2026-12-02T17:37:32Z)
- (step 2) `timeout 900 python3 plugin/tests/run.py test_lanes -k BriefRunnerOwns 2>&1 | tail -30` → exit 0 · Ran 3 tests in 8.2s (1 jobs, 14 at a time; slowest: BriefRunnerOwns 3s; cpu 2.6 s) / OK [ran] [tree 8a4b5d3a1880] [world c30dcdb9a4] (2026-12-02T17:37:32Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k BriefRunnerOwns` → exit 0 · Ran 3 tests in 4.6s (1 jobs, 14 at a time; slowest: BriefRunnerOwns 2s; cpu 2.1 s) / OK [ran] [tree 8a4b5d3a1880] [world c30dcdb9a4] (2026-12-02T17:37:45Z)
- (step 3) `python3 plugin/tests/run.py test_lanes -k BriefRunnerOwns` → exit 0 · Ran 3 tests in 25.3s (1 jobs, 14 at a time; slowest: BriefRunnerOwns 1s; cpu 2.2 s; waited 20 s of 25 s wall for a slot (80%), 20 s summed over jobs) / OK [ran] [tree 62883f30bdcd] [world c30dcdb9a4] (2026-12-02T18:12:15Z)
- `python3 plugin/tests/run.py test_lanes -k BriefRunnerOwns` → ✗ exit 1 · Ran 3 tests in 41.5s (1 jobs, 14 at a time; slowest: BriefRunnerOwns 1s; cpu 7.1 s; waited 30 s of 41 s wall for a slot (73%), 30 s summed over jobs) / FAILED (1 classes: test_lanes.BriefRunnerOwns) (start tree + this task's tests) [ran] [tree 62883f30bdcd] [world c30dcdb9a4] (2026-12-02T18:13:14Z)
- `python3 plugin/tests/run.py test_lanes -k BriefRunnerOwns` → exit 0 · Ran 3 tests in 6.1s (1 jobs, 14 at a time; slowest: BriefRunnerOwns 2s; cpu 2.1 s) / OK [ran] [tree 62883f30bdcd] [world c30dcdb9a4] (2026-12-02T18:13:14Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 62883f30bdcd] (2026-12-02T19:12:01Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 9637c9d5dbd7] (2026-12-02T19:14:03Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 9637c9d5dbd7] (2026-12-02T19:14:03Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 9637c9d5dbd7] (2026-12-02T19:14:04Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k BriefRunnerOwns` → ✗ exit 1 · run.py: no test matches test_lanes with -k BriefRunnerOwns [ran] [world c30dcdb9a4] (2026-12-03T06:10:53Z)
## Log
- 2026-12-01T18:25:28Z created
- 2026-12-01T18:27:37Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9624.builder.md
- 2026-12-02T17:32:34Z lane: ~/.claude/foreman.lanes/T-9624 on foreman/T-9624
- 2026-12-02T17:32:41Z focused
- 2026-12-02T17:32:41Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-12-02T17:33:17Z focused
- 2026-12-02T22:05:58Z left out of a merge train: its merge turns the repo-shape classes red (test_lanes.MergeTrain)
- 2026-12-02T22:06:02Z land: parked: its merge turns the repo-shape classes red (test_lanes.MergeTrain)
- 2026-12-03T06:09:06Z lane removed: ~/.claude/foreman.lanes/T-9624 (branch foreman/T-9624 kept: not merged)
- 2026-12-03T06:11:22Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9624.builder.md
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8403 [FIX M, blocked, 8 steps] Batch: Repeated failure: another land running; A parked pipeline fix (it changes the p…; Sampo lane recover leaves meta… — lesson: a loc…
- T-7060 [FEATURE M, done, 4 steps] Sentinel: the lead knows of a pipeline breakage within seconds, at no token cost while healthy — lesson: Test fixtures must name the ki…
- T-6158 [FEATURE M, done, 3 steps] Sampo does a builder's bookkeeping, so the builder only reads, edits and runs tests. (1)… — lesson: Bookkeeping a builder does by hand …
- decision 2026-12-01: [confidence: 60%] [revisit: when plugin/lib/sampo/serve.py changes @58ab93a9473b] T-9304: the runner gate stays strict (only a Merge T-N: subject ma…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_lane_behaviour_lock.py, plugin/tests/test_lane_brief.py, plug…
## Preflight
Changed in scope since this was planned (2026-12-01): plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py; re-ground the plan against them before editing
