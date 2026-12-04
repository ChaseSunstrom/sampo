---
id: T-9627
type: FIX
tier: S
status: active
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, plugin/lib/sampo/blocked.py, plugin/lib/sampo/cli.py]
depends_on: []
source: discovered
created: 2026-12-01T18:28:26Z
updated: 2026-12-03T21:05:59Z
asked: derived
builder_model: local
builder_local: jarvis
lane_branch: worktree-wf_ad56f92a-023-95
base: 6cb83238f2204ea6dea7cc00345ed47f287f7c07
base_tree: 9381bab070d3d04095d05110147c9a544f58992e
predict_minutes: 16
predict_attempts: 1
plan0_at: 2026-12-02T04:15:05Z
plan0_scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py]
recoveries: [run_unfinished@2026-12-02T04:23:00Z, run_unfinished@2026-12-02T17:15:46Z]
run_kept: ~/.claude/foreman.lanes/T-9627
review_tree: bc67d6f563bb
deferred_to: T-9901
deferred_tree: bc67d6f563bb
pilot_tip: c12691b6ee8fba903b5bc0e4f208f9fb9ca0b58b
pilot_inputs: b6a1c46f94fb1174d4e184ce11fc906ec92480bf33b58ee02f0ec505ff37d19b
pilot_code: 6e62d31d25d0
pilot_ok: []
changes_asked: lane-pilot
changes_asked_at: 2026-12-02T05:53:07Z
changes_asked_tree: bc67d6f563bb
pilot_reason: reviewed at c12691b6ee8f, changes needed: waiting for the builder's next commit
pilot_for: tip:ab62fe4f6fc5baa1bb25922509a1d646e98aa57d
pilot_done_at: 2026-12-03T03:45:09Z
pilot_exc_tip: c12691b6ee8fba903b5bc0e4f208f9fb9ca0b58b
pilot_exc_tries: 3
pilot_exc_code: 689ba8f5e534
pilot_exc_at: 2026-12-03T03:45:09Z
resume_model: sonnet
pilot_done_for: tip:c12691b6ee8fba903b5bc0e4f208f9fb9ca0b58b
pilot_done_tip: c12691b6ee8fba903b5bc0e4f208f9fb9ca0b58b
pilot_outcome: exception
builder: 2026-12-03T05:09:45Z
lane: ~/.claude/foreman/.claude/worktrees/wf_ad56f92a-023-95
lane_started: 2026-12-03T06:31:15Z
pilot_pid: 120693
reviewed_tip: 867b0169b992b6629a4d9730b8cd45d9c3a0bf6a
ptier: small
ptier_why: claimed S
accepted_tip: 867b0169b992b6629a4d9730b8cd45d9c3a0bf6a
accepted_at: 1796331959.9
---
# fm task unblock leaves the ladder's park on the lane: an unblocked lane stays parked, so the runner never resumes it (17 lanes unblocked by hand 2026-12-01 needed a second step)
## Raw request
> fm task unblock leaves the ladder's park on the lane: an unblocked lane stays parked, so the runner never resumes it (17 lanes unblocked by hand 2026-12-01 needed a second step)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] unblocking a parked lane's task clears its park and the runner may pick it — verify with `python3 plugin/tests/run.py test_lanes -k UnblockClearsPark`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Failing test UnblockClearsPark; unblock clears the lane's ladder park record
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes -k UnblockClearsPark` → ✗ exit 1 · run.py: no test matches test_lanes with -k UnblockClearsPark [ran] [world c30dcdb9a4] (2026-12-01T18:29:27Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_lanes -k UnblockClearsPark 2>&1 | tail -30` → ✗ exit 1 · Ran 1 tests in 8.7s (1 jobs, 14 at a time; slowest: UnblockClearsPark 1s; cpu 6.5 s) / FAILED (1 classes: test_lanes.UnblockClearsPark) [ran] [tree 59be0831ad08] [world c30dcdb9a4] (2026-12-02T04:16:37Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_lanes -k UnblockClearsPark 2>&1 | tail -12` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 14 at a time; slowest: UnblockClearsPark 1s; cpu 1.6 s) / OK [ran] [tree 94cccc33d972] [world c30dcdb9a4] (2026-12-02T04:16:50Z)
- (step 1) `timeout 600 python3 plugin/tests/run.py test_lanes -k UnblockClearsPark 2>&1 | tail -12` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 14 at a time; slowest: UnblockClearsPark 1s; cpu 1.6 s) / OK [ran] [tree 94cccc33d972] [world c30dcdb9a4] (2026-12-02T04:16:50Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k UnblockClearsPark` → exit 0 · Ran 1 tests in 2.8s (1 jobs, 14 at a time; slowest: UnblockClearsPark 1s; cpu 1.7 s) / OK [ran] [tree 94cccc33d972] [world c30dcdb9a4] (2026-12-02T04:22:06Z)
- `python3 plugin/tests/run.py test_lanes -k UnblockClearsPark` → ✗ exit 1 · Ran 1 tests in 11.3s (1 jobs, 14 at a time; slowest: UnblockClearsPark 1s; cpu 7.0 s) / FAILED (1 classes: test_lanes.UnblockClearsPark) (start tree + this task's tests) [ran] [tree 94cccc33d972] [world c30dcdb9a4] (2026-12-02T04:22:31Z)
- `python3 plugin/tests/run.py test_lanes -k UnblockClearsPark` → exit 0 · Ran 1 tests in 3.3s (1 jobs, 14 at a time; slowest: UnblockClearsPark 1s; cpu 1.7 s) / OK [ran] [tree 94cccc33d972] [world c30dcdb9a4] (2026-12-02T04:22:31Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k UnblockClearsPark` → exit 0 · Ran 1 tests in 2.8s (1 jobs, 14 at a time; slowest: UnblockClearsPark 1s; cpu 1.6 s) / OK [ran] [tree 94cccc33d972] [world c30dcdb9a4] (2026-12-02T04:23:28Z)
- (audit intent) `fm audit run (findings deferred to T-9901)` → ok [tree bc67d6f563bb] (2026-12-02T04:58:24Z)
- (audit adversary) `fm audit run (findings deferred to T-9901)` → ok [tree bc67d6f563bb] (2026-12-02T04:58:25Z)
- (audit intent) `fm audit run (findings deferred to T-9901)` → ok [tree bc67d6f563bb] (2026-12-02T05:00:10Z)
- (audit adversary) `fm audit run (findings deferred to T-9901)` → ok [tree bc67d6f563bb] (2026-12-02T05:00:11Z)
- (audit intent) `fm audit run (findings deferred to T-9901)` → ok [tree bc67d6f563bb] (2026-12-02T05:53:25Z)
- (audit adversary) `fm audit run (findings deferred to T-9901)` → ok [tree bc67d6f563bb] (2026-12-02T05:53:26Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k UnblockClearsPark` → ✗ exit 1 · run.py: no test matches test_lanes with -k UnblockClearsPark [ran] [world c30dcdb9a4] (2026-12-03T05:09:26Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k UnblockClearsPark` → exit 0 · Ran 4 tests in 21.6s (1 jobs, 14 at a time; slowest: UnblockClearsPark 3s; cpu 7.7 s) / OK [ran] [tree c7e1adda9a02] [world c30dcdb9a4] (2026-12-03T06:47:04Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_ad56f92a-023-95 && nice -n 15 python3 plugin/tests/run.py test_lanes -k UnblockClearsPark 2>&1 | tail -15` → exit 0 · Ran 4 tests in 8.7s (1 jobs, 16 at a time; slowest: UnblockClearsPark 2s; cpu 3.2 s) / OK [ran] [tree 7c8a8bc95866] [world c30dcdb9a4] (2026-12-03T14:26:28Z)
- (audit intent) `builder self-review at tip ab62fe4f6f; lead check: trunk merged (867b0169b9), criteria re-run in the lane` → python3 plugin/tests/run.py test_lanes -k UnblockClearsPark: 4 tests OK; person's unblock clears the park, lane-side keeps it [tree 7c8a8bc95866] (2026-12-03T14:26:44Z)
- (audit adversary) `builder self-review at tip ab62fe4f6f; lead check: trunk merged, criteria re-run in the lane` → read the cli.py/blocked.py diff as an adversary: no guard/consent code touched; a lane-side builder cannot lift the park; no secrets or injection surface; no T-9627 secfindings section [tree 7c8a8bc95866] (2026-12-03T14:26:45Z)
- (audit edge) `builder self-review at tip ab62fe4f6f; lead check: trunk merged, criteria re-run in the lane` → edge: unblock from lane keeps park (test), from main checkout clears parked_tip/parked_for; 4 tests OK [tree 7c8a8bc95866] (2026-12-03T14:26:45Z)
- (audit intent) `builder self-review at tip 867b0169b9; lead check: trunk merged, criteria and repo-shape re-run in the lane` → python3 plugin/tests/run.py test_lanes -k UnblockClearsPark: 4 tests OK; test_docs test_left_out test_fast_equiv: 164 tests OK; person's unblock clears the park, lane side keeps it [tree 7c8a8bc95866] (2026-12-03T21:05:51Z)
- (audit adversary) `builder self-review at tip 867b0169b9; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read the cli.py/blocked.py diff as an adversary: no guard/consent code touched; a lane-side builder cannot lift the park; no secrets or injection surface; no T-9627 secfindings section [tree 7c8a8bc95866] (2026-12-03T21:05:51Z)
- (audit edge) `builder self-review at tip 867b0169b9; lead check: trunk merged, criteria and repo-shape re-run in the lane` → edge: unblock from lane keeps park (test), from main checkout clears parked_tip/parked_for; 4 tests OK [tree 7c8a8bc95866] (2026-12-03T21:05:51Z)
## Log
- 2026-12-01T18:28:26Z created
- 2026-12-01T18:29:41Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9627.builder.md
- 2026-12-02T04:15:03Z lane: ~/.claude/foreman.lanes/T-9627 on foreman/T-9627
- 2026-12-02T04:15:05Z focused
- 2026-12-02T04:15:05Z predicted from its closes: 16 min, 1 attempt(s)
- 2026-12-02T04:16:44Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/tests/test_lanes.py', 'plugin/lib/sampo/blocked.py']
- 2026-12-02T04:16:45Z scope: widened to plugin/lib/sampo/blocked.py — reopen() is the one change fm task unblock and the review share; the park clear belongs there, not in the cli verb
- 2026-12-02T04:22:49Z done in lane: fix committed 90402f139c; red→green proved; related blocked/ladder/recover tests pass (83). Close from the main checkout: sampo task finish
- 2026-12-02T05:53:42Z lane pilot: changes needed: intent, adversary after 1 fix round (sampo: refused: T-9627 not accepted, nothing recorded: the close would refuse this lane: an open andon in the lane's ANDON.md: # ANDON: plugin/lib/sampo/cli.py edited outside the task scope (answer it with sampo lane andon). Accept again with the
- 2026-12-02T06:44:42Z lane pilot: reviewed at c12691b6ee8f, changes needed: waiting for the builder's next commit
- 2026-12-02T10:59:25Z lane pilot: reviewed at c12691b6ee8f, changes needed: waiting for the builder's next commit
- 2026-12-02T13:55:40Z lane pilot: reviewed at c12691b6ee8f, changes needed: waiting for the builder's next commit
- 2026-12-02T15:02:38Z lane pilot: reviewed at c12691b6ee8f, changes needed: waiting for the builder's next commit
- 2026-12-02T16:24:08Z lane pilot: reviewed at c12691b6ee8f, changes needed: waiting for the builder's next commit
- 2026-12-02T17:10:35Z lane pilot: reviewed at c12691b6ee8f, changes needed: waiting for the builder's next commit
- 2026-12-02T19:28:41Z lane pilot: reviewed at c12691b6ee8f, changes needed: waiting for the builder's next commit
- 2026-12-02T21:03:49Z lane pilot: reviewed at c12691b6ee8f, changes needed: waiting for the builder's next commit
- 2026-12-02T22:24:47Z lane pilot: reviewed at c12691b6ee8f, changes needed: waiting for the builder's next commit
- 2026-12-02T23:25:09Z lane pilot: reviewed at c12691b6ee8f, changes needed: waiting for the builder's next commit
- 2026-12-03T00:23:56Z lane pilot: reviewed at c12691b6ee8f, changes needed: waiting for the builder's next commit
- 2026-12-03T01:31:00Z lane pilot: reviewed at c12691b6ee8f, changes needed: waiting for the builder's next commit
- 2026-12-03T03:45:09Z lane pilot: reviewed at c12691b6ee8f, changes needed: waiting for the builder's next commit
- 2026-12-03T05:08:15Z lane removed: ~/.claude/foreman.lanes/T-9627 (branch foreman/T-9627 kept: not merged)
- 2026-12-03T05:09:45Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-9627.builder.md
- 2026-12-03T06:30:00Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_ad56f92a-023-95: its start point is now this checkout's (was 905de0c0a); work done in the other is not in this diff
- 2026-12-03T06:30:00Z focused
- 2026-12-03T06:30:56Z focused
- 2026-12-03T06:43:46Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/tests/test_lanes.py', 'plugin/lib/sampo/blocked.py', 'plugin/lib/sampo/cli.py']
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-9628 [FIX M, planned, 2 steps] FIXes the ladder captures for stuck lanes are never run: they stay unplanned in the queue, so about 134 lanes stay blocked behind them
- T-8419 [FIX M, done, 3 steps] Batch: Lanes past RECOVERIES_MAX or blocked ge…; train.EXCEPTION_TRIES dead-ends a lane …; A verify command that matche… — lesson: Full tes…
- T-8299 [PERFORMANCE M, active, 7 steps] Batch: PERF: a lane's audits are voided by a m…; Hidden automations: every chore Sampo d…; A task closed inside its lan… — lesson…
- decision 2026-12-01: Lift the stale red_after_merge park by merging foreman/build into the lane (new tip), not by a code change
- similar past tasks were M: consider --tier M
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_lane_behaviour_lock.py, plugin/tests/test_lane_brief.py, plug…
## Preflight
Changed in scope since this was planned (2026-12-01): plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py; re-ground the plan against them before editing
