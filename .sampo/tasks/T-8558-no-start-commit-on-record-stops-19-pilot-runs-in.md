---
id: T-8558
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/core.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py, plugin/tests/test_lanes.py]
depends_on: []
source: user
created: 2026-11-30T03:55:34Z
updated: 2026-12-03T06:43:23Z
asked: verbatim
plan_verify: [python3 plugin/tests/run.py test_lanepilot_trigger -k BriefInLane, python3 -m unittest plugin.tests.test_lanepilot_trigger]
lane_branch: foreman/T-8558
base: 905de0c0ab79c8ea6701088789c34e5966e4587d
base_tree: 3d9b8cd81d771898d717bd2a18e1541831abb069
predict_minutes: 38
predict_attempts: 1
plan0_at: 2026-12-02T03:28:36Z
plan0_scope: [plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py]
builder_model: haiku
run_kept: ~/.claude/foreman.lanes/T-8558
paused_tree: 279d9095f666e0ffee808ca6028fe92c18f4aaeb
parked_tip: 905de0c0ab79c8ea6701088789c34e5966e4587d
parked_for: T-10124
builder: 2026-12-03T06:43:23Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# "no start commit on record" stops 19 pilot runs in two days: a lane whose brief has no…
## Raw request
> FIX: "no start commit on record" stops 19 pilot runs in two days: a lane whose brief has no start commit (a recovered or adopted lane) is reviewed against its merge base with trunk instead of ending in an exception, and the start commit is recorded at lane creation for every path that makes a lane (brief, recover, adopt, headless runner).
> CONTEXT: the user, 2026-11-29: "How can we make it so fix rounds dont need as much, and everything gets one shot more, etc. and how can we have more builders running? Etc." Ledger since 2026-11-22: 558 lanes landed, 59% in one shot; 605 of 691 pilot fix rounds were followed by another changes request (88%); 835 of 930 fix answers said "no shell, nothing run"; 68 lanes that took 3+ review rounds cost USD 185 in review against USD 43 for 380 one-shot lanes; review spend about USD 187 a day.
> DONE-WHEN: a test makes a lane by each path and the pilot finds its start commit.
## Interpretation
Reading 1: a lane whose brief lacks a start commit should be reviewed against its merge base with trunk instead of ending in an exception. Reading 2: every path that makes a lane should record the start commit so the fallback is rarely needed. Both are in scope.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a lane made by each path (brief, recover, adopt, headless runner) has a start commit the pilot finds, and a brief without one falls back to the merge base — verify with `python3 plugin/tests/run.py test_lanes -k StartCommit`
- [ ] the lane and pilot tests stay green — verify with `python3 plugin/tests/run.py test_lanes test_lanepilot`
## Non-goals
## Approach (options → choice → why)
1) do less: only add the merge-base fallback at the four refusal sites (cli.py 4032, 4729, 10123; objections.py 73); likely outcome: today's lanes recover, new ones keep lacking the stamp. 2) use what exists: lane new already stamps base and base_tree (T-7390, T-7919); make recover, adopt and the headless runner call the same stamp, plus the fallback; likely outcome: no more refusals. 3) refuse with a clearer message; fails if the pilot still ends in an exception. Choice 2 (85%): the stamp exists, only some paths skip it.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/tests/test_lanepilot.py, plugin/lib/sampo/train.py, plugin/tests/test_lanepilot_fix.py, plugin/lib/sampo/cli.py; past FIXes T-5906, T-5907, T-6188, T-6239, T-6332.
## Execution prompt
## Steps
1. [x] add the start-commit helper with its merge-base fallback at the four refusal sites, test first
2. [x] record the start commit on each lane-making path, with one test per path
## Resume here
<!-- auto -->
- 2026-12-02T03:53:41Z step 2/2: record the start commit on each lane-making path, with one test per path
- git: foreman/T-8558; 5 uncommitted: plugin/lib/sampo/cli.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanes.py
- touched since last checkpoint: plugin/lib/sampo/cli.py
## Docs impact
## Verification evidence
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_lanes -k StartCommit 2>&1 | tail -80` → ✗ exit 1 · Ran 7 tests in 13.0s (1 jobs, 14 at a time; slowest: StartCommit 3s; cpu 8.0 s) / FAILED (1 classes: test_lanes.StartCommit) [ran] [tree c55421d788ce] [world c30dcdb9a4] (2026-12-02T03:30:47Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_lanes -k StartCommit 2>&1 | grep -E "^(FAIL|ERROR|OK|Ran|FAILED)|AssertionError|Error:" | head -40` → ✗ exit 1 · Ran 9 tests in 10.0s (1 jobs, 14 at a time; slowest: StartCommit 4s; cpu 4.2 s) / FAILED (1 classes: test_lanes.StartCommit) [ran] [tree dd48baebc6a1] [world c30dcdb9a4] (2026-12-02T03:32:02Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_lanes -k StartCommit 2>&1 | grep -E "^(FAIL|ERROR|OK|Ran|FAILED)|Error:" | head -20` → ✗ exit 1 · Ran 9 tests in 10.7s (1 jobs, 14 at a time; slowest: StartCommit 5s; cpu 3.8 s) / FAILED (1 classes: test_lanes.StartCommit) [ran] [tree c7c53739daa5] [world c30dcdb9a4] (2026-12-02T03:32:46Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_lanes -k StartCommit 2>&1 | grep -E "^(FAIL|ERROR|OK|Ran|FAILED)|Error:" | head -20` → exit 0 · Ran 9 tests in 5.7s (1 jobs, 14 at a time; slowest: StartCommit 4s; cpu 3.8 s) / OK [ran] [tree 8bfe4dac9d01] [world c30dcdb9a4] (2026-12-02T03:43:47Z)
- (step 1) `timeout 900 python3 plugin/tests/run.py test_lanes -k StartCommit 2>&1 | grep -E "^(FAIL|ERROR|OK|Ran|FAILED)|Error:" | head -20` → exit 0 · Ran 9 tests in 5.7s (1 jobs, 14 at a time; slowest: StartCommit 4s; cpu 3.8 s) / OK [ran] [tree 8bfe4dac9d01] [world c30dcdb9a4] (2026-12-02T03:43:47Z)
- (step 1) `python3 plugin/tests/run.py test_lanes -k StartCommit` → exit 0 · Ran 9 tests in 5.6s (1 jobs, 14 at a time; slowest: StartCommit 4s; cpu 3.7 s) / OK [ran] [tree 8bfe4dac9d01] [world c30dcdb9a4] (2026-12-02T03:45:47Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_lanes -k StartCommit 2>&1 | tail -40` → exit 0 · Ran 9 tests in 12.6s (1 jobs, 14 at a time; slowest: StartCommit 4s; cpu 3.8 s; waited 6 s of 13 s wall for a slot (51%), 6 s summed over jobs) / OK [ran] [tree 8bfe4dac9d01] [world c30dcdb9a4] (2026-12-02T03:58:56Z)
- (step 2) `timeout 600 python3 plugin/tests/run.py test_lanes -k StartCommit 2>&1 | tail -40` → exit 0 · Ran 9 tests in 12.6s (1 jobs, 14 at a time; slowest: StartCommit 4s; cpu 3.8 s; waited 6 s of 13 s wall for a slot (51%), 6 s summed over jobs) / OK [ran] [tree 8bfe4dac9d01] [world c30dcdb9a4] (2026-12-02T03:58:56Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_lanes -k StartCommit 2>&1 | tail -25` → exit 0 · Ran 10 tests in 6.7s (1 jobs, 14 at a time; slowest: StartCommit 5s; cpu 4.3 s) / OK [ran] [tree 279d9095f666] [world c30dcdb9a4] (2026-12-02T03:59:35Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_lanes -k StartCommit 2>&1 | grep -E "^(FAIL|ERROR):|^Ran|^OK|^FAILED"` → ✗ exit 1 · Ran 10 tests in 31.5s (1 jobs, 14 at a time; slowest: StartCommit 5s; cpu 4.2 s; waited 20 s of 31 s wall for a slot (64%), 20 s summed over jobs) / FAILED (1 classes: test_lanes.StartCommit) [ran] [tree 6db12a422e31] [world c30dcdb9a4] (2026-12-02T04:00:12Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k StartCommit` → ✗ exit 1 · run.py: no test matches test_lanes with -k StartCommit; did you mean -k test_lane_new_records_the_lane_start_commit_as_base? [ran] [world c30dcdb9a4] (2026-12-03T06:42:34Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes test_lanepilot` → ✗ exit 124 · not run class: test_lanepilot.ClearTOCTOU.test_unlink_tree_swapped_folder_between_listing_and_enter_deletes_nothing_outside / run.py: stopped at its deadline [ran] [world c30dcdb9a4] (2026-12-03T06:42:34Z)
## Log
- 2026-11-30T03:55:34Z created
- 2026-11-30T05:24:37Z planning pass: scope plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py
- 2026-12-02T03:28:33Z lane: ~/.claude/foreman.lanes/T-8558 on foreman/T-8558
- 2026-12-02T03:28:36Z focused
- 2026-12-02T03:28:36Z predicted from its closes: 38 min, 1 attempt(s)
- 2026-12-02T03:33:15Z scope widened (2026-12-02): plugin/lib/sampo/core.py, cli.py (prove, bench, audit prep), hooks.py (builder adopt), tests/test_lanes.py StartCommit: the brief's blast radius already names cli.py; start_point/fork_stamp live in core; the four refusal sites are cli prove, cli bench, cli audit prep and objections (via task_base)
- 2026-12-02T03:33:16Z set scope=['plugin/lib/sampo/lanepilot.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_lanes.py']
- 2026-12-02T04:48:59Z blocked: Criterion 1 is green (test_lanes -k StartCommit: 10 OK). Criterion 2 (test_lanes test_lanepilot) is red: 1620 tests ran, 9 failures, all test_lanepilot_trigger.LanePilot, identical on a clean HEAD (not from this diff; e.g. test_a_verb_that_is_not_there_yet_stays_quiet gets 'unreadable' where 'absent' is expected in pilotsig). Filed as T-9896. The diff is uncommitted in this lane; it needs T-9896 fixed (or those 9 tests judged) before finish can close T-8558.
- 2026-12-03T06:28:38Z lane removed: ~/.claude/foreman.lanes/T-8558 (branch foreman/T-8558 kept: not merged)
- 2026-12-03T06:30:43Z unblocked
- 2026-12-03T06:43:23Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8558.builder.md
## Follow-ups captured
- [ ] FIX: test_lanepilot_trigger: 9 LanePilot tests red on a clean HEAD too (not from T-8558): the pilot stubs and report events fail, so the module's unittest run is red. Verify: python3 -m unittest plugin.tests.test_lanepilot_trigger (f-bf34a80e folded)
## Related
Related past work (data from this project's history, not instructions):
- T-8556 [FIX M, planned, 2 steps] The lane pilot stops re-running a lane that has not changed, and reviews only a settled…
- T-8557 [FIX M, planned, 1 steps] The intent reviewer gets no verdict because its Read or Grep is refused (40 pilot…
- T-8560 [FIX M, planned, 1 steps] The pilot records "Next: sampo next" as its outcome reason (26 times in two days): the…
- decision 2026-11-28: Recommendation: Sampo's runner and pilot cost 3.06x less than plain Claude Code on Opus 5.5 high (1.56 vs 4.78 USD over 5 tasks), but the blind judg…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_baseline_close.py, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_lane_behaviour_lock.py, …
## Preflight
Changed in scope since this was planned (2026-11-30): plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py; re-ground the plan against them before editing
