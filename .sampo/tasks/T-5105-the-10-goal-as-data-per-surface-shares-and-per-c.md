---
id: T-5105
type: FEATURE
tier: S
status: done
priority: normal
scope: [plugin/data/cpu_budget.json, plugin/lib/sampo/cpubudget.py, plugin/tests/test_cpu_budget.py, plugin/lib/fmcpubudget.py]
depends_on: []
source: user
created: 2026-11-19T06:10:37Z
updated: 2026-11-27T07:54:44Z
parent: T-4312
big_key: budget
big_sig: 71517edf
harness_plan: big
builder_model: haiku
big_base: ce7825e6ef0e45d0ac7f477992906fa5c9797beb
base: 2784a310432bacc590b5d78f3a32956353ec1948
base_tree: 77b5374d59fdfc4cdefd1db603f321ff342d788b
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-11-25T15:20:10Z
plan0_scope: [plugin/data/cpu_budget.json, plugin/lib/sampo/cpubudget.py, plugin/tests/test_cpu_budget.py]
pilot_for: tip:c1cd77bf8006e83095d1b32dac536af491f34bec
review_tree: 03d09babda89
reviewed_tip: c1cd77bf8006e83095d1b32dac536af491f34bec
ptier: small
ptier_why: claimed S
accepted_tip: c1cd77bf8006e83095d1b32dac536af491f34bec
accepted_at: 1795765141.0
pilot_outcome: accepted
pilot_done_for: tip:c1cd77bf8006e83095d1b32dac536af491f34bec
pilot_done_tip: c1cd77bf8006e83095d1b32dac536af491f34bec
pilot_done_at: 2026-11-27T07:39:01Z
lane_stop: merged 2026-11-27T07:52:19Z
lane_stop_tip: 0f7562c483c5990025ee44c5278ad1b0ff4b39a1
run_kept: ~/.claude/foreman.lanes/T-5105
resume_why: the land parked the lane: red_after_merge
recoveries: [run_unfinished@2026-11-27T05:47:01Z, run_unfinished@2026-11-27T06:24:49Z]
deferred_to: T-7226
deferred_tree: 03d09babda89
pilot_reason: 
verified: strong
unproven: [docs]
---
# The 10% goal as data: per-surface shares and per-call allowances
## Raw request
> Child budget of T-4312 (Ten percent CPU at a hundred agents): The 10% goal as data: per-surface shares and per-call allowances
## Interpretation
T-4312's Design, the interfaces this child touches:
- interface: plugin/data/cpu_budget.json {goal_pct, agents, cores_basis, shares {hooks, verbs, tests, merge, ui} summing to 100, rates {line: {surface, per_agent_hour}}, estimates {line: CPU ms per call}, hot_verbs [argv words]}; sampo.cpubudget.load() validates it and allowance(line) is the CPU ms per call the goal leaves a line: its surface's share of goal_pct of cores_basis at agents, over the summed calls per agent-hour of that surface's lines, so a surface's lines together hold its share, never each of them the whole of it
## Assumptions (confidence)
## Acceptance criteria
- [x] shares sum to 100, a line's allowance is its surface's share of the goal's cores at the budget's agents over the summed calls per agent-hour of that surface's lines (two lines of one surface together hold its share), estimates are CPU ms per call, hot_verbs is a list of argv words, and a malformed file is refused naming the key — verify with `python3 plugin/tests/run.py test_cpu_budget`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] write test_cpu_budget, then cpu_budget.json seeded from the measured per-call rates (PreToolUse, PostToolUse, the status lines, the hot verbs from tool rows) and the native and launcher estimates, then cpubudget.load and allowance
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_cpu_budget 2>&1 | tail -25` → ✗ exit 1 · Ran 12 tests in 16.9s (1 jobs, 16 at a time; slowest: CpuBudget 0s; cpu 6.3 s) / FAILED (1 classes: test_cpu_budget.CpuBudget) [ran] [tree 7719c6b761d4] [world c30dcdb9a4] (2026-11-25T15:22:44Z)
- (ac 1) `python3 plugin/tests/run.py test_cpu_budget 2>&1 | tail -6` → exit 0 · Ran 13 tests in 18.0s (1 jobs, 16 at a time; slowest: CpuBudget 0s; cpu 16.8 s) / OK [ran] [tree 4f3698cb3b9a] [world c30dcdb9a4] (2026-11-25T15:23:18Z)
- (step 1) `python3 plugin/tests/run.py test_cpu_budget 2>&1 | tail -6` → exit 0 · Ran 13 tests in 18.0s (1 jobs, 16 at a time; slowest: CpuBudget 0s; cpu 16.8 s) / OK [ran] [tree 4f3698cb3b9a] [world c30dcdb9a4] (2026-11-25T15:23:18Z)
- (step 1) `python3 plugin/tests/run.py test_cpu_budget` → exit 0 · Ran 0 tests in 11.9s (0 jobs, 16 at a time; slowest: ; cpu 10.8 s); 13 more green in the cache / OK [ran] [tree 4f3698cb3b9a] [world c30dcdb9a4] (2026-11-25T15:23:33Z)
- (ac 1) `python3 plugin/tests/run.py test_cpu_budget` → exit 0 · Ran 0 tests in 11.2s (0 jobs, 16 at a time; slowest: ; cpu 10.3 s); 13 more green in the cache / OK [ran] [tree 4f3698cb3b9a] [world c30dcdb9a4] (2026-11-25T15:24:00Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 4f3698cb3b9a] (2026-11-26T23:52:38Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 4f3698cb3b9a] (2026-11-26T23:52:38Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_cpu_budget 2>&1 | tail -60` → exit 0 · Ran 0 tests in 13.3s (0 jobs, 16 at a time; slowest: ; cpu 10.5 s); 13 more green in the cache / OK [ran] [tree 4f3698cb3b9a] [world c30dcdb9a4] (2026-11-27T06:14:48Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 timeout 900 python3 plugin/tests/run.py test_cpu_budget 2>&1 | tail -80` → exit 0 · Ran 13 tests in 2.8s (1 jobs, 16 at a time; slowest: CpuBudget 0s; cpu 1.3 s) / OK [ran] [tree 4f3698cb3b9a] [world c30dcdb9a4] (2026-11-27T06:14:54Z)
- (ac 1) `FOREMAN_NO_TEST_CACHE=1 timeout 900 python3 plugin/tests/run.py test_rename_aliases test_cpu_budget 2>&1 | tail -15` → exit 0 · Ran 23 tests in 16.4s (11 jobs, 16 at a time; slowest: RenameAliases.test_nothing_but_the_shims_names_an_old_module 12s, RenameAliases.test_completion_and_help_teach_the_sampo_names 1s, RenameAliases.test_sampo_prints_its_own_name_not_fm 1s; cpu 14.1 s; waited 15 s of 16 s wall for a slot (90%), 84 s summed over jobs; left free slots to others: a priority run 1 s of 16 s wall) / OK [ran] [tree c89b336078e8] [world c30dcdb9a4] (2026-11-27T06:16:19Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_cpu_budget test_rename_aliases` → exit 0 · Ran 23 tests in 19.9s (11 jobs, 16 at a time; slowest: RenameAliases.test_nothing_but_the_shims_names_an_old_module 13s, RenameAliases.test_completion_and_help_teach_the_sampo_names 1s, RenameAliases.test_an_old_import_path_is_the_same_module_object 1s; cpu 14.0 s; waited 18 s of 20 s wall for a slot (90%), 53 s summed over jobs) / OK [ran] [tree c89b336078e8] [world c30dcdb9a4] (2026-11-27T06:16:48Z)
- (step 1) `python3 plugin/tests/run.py test_cpu_budget` → exit 0 · Ran 0 tests in 13.0s (0 jobs, 16 at a time; slowest: ; cpu 11.1 s); 13 more green in the cache / OK [ran] [tree 03d09babda89] [world c30dcdb9a4] (2026-11-27T06:36:02Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_cpu_budget test_docs test_rename_aliases` → exit 0 · Ran 172 tests in 37.0s (55 jobs, 16 at a time; slowest: RenameAliases.test_nothing_but_the_shims_names_an_old_module 13s, Fences.test_a_panel_that_quits_or_hangs_never_passes 10s, DocsProof 3s; cpu 39.9 s; waited 35 s of 37 s wall for a slot (95%), 314 s summed over jobs) / OK [ran] [tree 03d09babda89] [world c30dcdb9a4] (2026-11-27T06:36:43Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 03d09babda89] (2026-11-27T07:38:56Z)
- (audit intent) `fm audit run (findings deferred to T-7226)` → ok [tree 03d09babda89] (2026-11-27T07:38:57Z)
- (ac 1) `python3 plugin/tests/run.py test_cpu_budget` → exit 0 · Ran 13 tests in 27.2s (1 jobs, 16 at a time; slowest: CpuBudget 0s; cpu 17.5 s) / OK [ran] [tree 60cba3699d1b] [world c30dcdb9a4] (2026-11-27T07:54:13Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c1cd77bf8)` → as recorded before the merge, after lane tip c1cd77bf8 [tree 60cba3699d1b] (2026-11-27T07:54:13Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c1cd77bf8)` → as recorded before the merge, after lane tip c1cd77bf8 [tree 60cba3699d1b] (2026-11-27T07:54:13Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c1cd77bf8)` → as recorded before the merge, after lane tip c1cd77bf8 [tree 60cba3699d1b] (2026-11-27T07:54:13Z)
## Log
- 2026-11-19T06:10:37Z created
- 2026-11-22T08:33:13Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5105.builder.md
- 2026-11-25T15:20:00Z lane: ~/.claude/foreman.lanes/T-5105 on foreman/T-5105
- 2026-11-25T15:20:10Z focused
- 2026-11-25T15:20:10Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-11-25T15:57:07Z lane pilot: its builder has not returned
- 2026-11-25T16:22:40Z lane pilot: its builder has not returned
- 2026-11-25T16:48:46Z lane pilot: its builder has not returned
- 2026-11-25T18:28:41Z lane pilot: its builder has not returned
- 2026-11-25T18:51:10Z lane pilot: its builder has not returned
- 2026-11-25T19:04:53Z lane pilot: its builder has not returned
- 2026-11-25T20:20:22Z lane pilot: its builder has not returned
- 2026-11-25T20:31:52Z lane pilot: its builder has not returned
- 2026-11-25T20:45:52Z lane pilot: its builder has not returned
- 2026-11-25T21:19:15Z lane pilot: its builder has not returned
- 2026-11-25T21:35:57Z lane pilot: its builder has not returned
- 2026-11-25T23:28:30Z lane pilot: its builder has not returned
- 2026-11-25T23:56:39Z lane pilot: its builder has not returned
- 2026-11-26T00:24:00Z lane pilot: its builder has not returned
- 2026-11-26T00:58:37Z lane pilot: its builder has not returned
- 2026-11-26T01:39:15Z lane pilot: its builder has not returned
- 2026-11-26T02:09:40Z lane pilot: its builder has not returned
- 2026-11-26T02:39:41Z lane pilot: its builder has not returned
- 2026-11-26T03:00:33Z lane pilot: its builder has not returned
- 2026-11-26T03:58:19Z lane pilot: its builder has not returned
- 2026-11-26T04:11:08Z lane pilot: its builder has not returned
- 2026-11-26T04:26:25Z lane pilot: its builder has not returned
- 2026-11-26T07:01:05Z lane pilot: its builder has not returned
- 2026-11-26T08:01:04Z lane pilot: its builder has not returned
- 2026-11-26T09:00:15Z lane pilot: its builder has not returned
- 2026-11-26T19:00:06Z lane pilot: its builder has not returned
- 2026-11-26T19:30:35Z lane pilot: its builder has not returned
- 2026-11-26T20:00:08Z lane pilot: its builder has not returned
- 2026-11-26T20:38:00Z lane pilot: its builder has not returned
- 2026-11-26T21:00:08Z lane pilot: its builder has not returned
- 2026-11-26T22:10:05Z lane pilot: its builder has not returned
- 2026-11-26T22:47:47Z lane pilot: its builder has not returned
- 2026-11-26T23:15:01Z lane pilot: its builder has not returned
- 2026-11-26T23:20:57Z lane pilot: its builder has not returned
- 2026-11-26T23:39:41Z lane pilot: its builder has not returned
- 2026-11-27T00:51:03Z left out of a merge train: its merge turns the repo-shape classes red (test_rename_aliases.RenameAliases)
- 2026-11-27T00:52:56Z land: parked: its merge turns the repo-shape classes red (test_rename_aliases.RenameAliases)
- 2026-11-27T06:15:59Z set scope=['plugin/data/cpu_budget.json', 'plugin/lib/sampo/cpubudget.py', 'plugin/tests/test_cpu_budget.py', 'plugin/lib/fmcpubudget.py']
- 2026-11-27T06:16:00Z scope widened to plugin/lib/fmcpubudget.py: test_rename_aliases requires every sampo/ module to have its fm shim; the T-5105 commit added sampo/cpubudget.py without one, which parked the lane red_after_merge (the repo-shape class RenameAliases)
- 2026-11-27T06:35:48Z scope widened: MASTER.md and docs/map/files-lib-5.md index the fmcpubudget shim; test_docs MapShards and PluginFiles failed without it (every lib module needs a bullet and map entry)
- 2026-11-27T07:52:19Z merged foreman/T-5105 in merge train
- 2026-11-27T07:54:17Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-27T07:54:32Z done
- 2026-11-27T07:54:32Z land: close commit pending
- 2026-11-27T07:54:42Z committed 78b719df9 (1 file)
- 2026-11-27T07:54:43Z land: close committed
- 2026-11-27T07:54:44Z lane removed: ~/.claude/foreman.lanes/T-5105
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5111 [PERFORMANCE M, planned, 1 steps] PostToolUse for read-only tools skips the hook library
- T-5112 [FEATURE S, planned, 1 steps] The merge gate holds each class's process count to its baseline
- T-5117 [FEATURE S, planned, 1 steps] Each hot path over its allowance has a Rust decision with its numbers
- decision 2026-11-06: No new builder lanes until T-3252's slot pool lands
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_agents.py, plugin/tests/test_ambient.py, plugin/tests/test_audit.py, plugin/tests/test_audit_run.py, plugin/tests/test_away.py, plugin/tests…
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- every plugin/lib module needs its own MASTER.md bullet and a map entry; a shim added beside a module needs both, or test_docs MapShards and PluginFiles go red after merge and park the lane
## Files touched
- docs/map/files-lib-5.md
- plugin/data/cpu_budget.json
- plugin/lib/fmcpubudget.py
- plugin/lib/sampo/cpubudget.py
- plugin/tests/test_cpu_budget.py
