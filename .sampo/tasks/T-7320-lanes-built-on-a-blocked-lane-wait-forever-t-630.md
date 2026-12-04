---
id: T-7320
type: FIX
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/blocked.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lane_stall.py]
depends_on: []
source: discovered
created: 2026-11-27T11:15:20Z
updated: 2026-11-30T22:33:02Z
asked: derived
base: 615ba0f020fcd82a86e9df9dbb68d0a0593761c2
base_tree: 6b2ed21e832fcb73583bf58caf94db1ce36b1514
predict_minutes: 6
predict_attempts: 1
plan0_at: 2026-11-27T11:15:44Z
plan0_scope: []
predict_noted: 2026-11-27T12:50:00Z
paused_tree: 81a5d46545e65322d797940af6d6c1974fde85fb
plan_verify: [python3 -m pytest -q plugin/tests/test_lane_stall.py, python3 -m pytest -q plugin/tests/test_blocked_soon.py]
inferred_deps: [T-5731, T-6309, T-6312]
inferred_why: T-5731: named in its request; T-6309: named in its request; T-6312: named in its request
---
# Lanes built on a blocked lane wait forever: T-6309 and T-6312 are held 'built on T-5731' every land, while T-5731 is blocked (its merge turns test_fast_equiv.Passthrough and test_run.EnvClassified red; the runner's 2 resumes are spent), so 3 cost lanes never land and nothing says so
## Raw request
> Lanes built on a blocked lane wait forever: T-6309 and T-6312 are held 'built on T-5731' every land, while T-5731 is blocked (its merge turns test_fast_equiv.Passthrough and test_run.EnvClassified red; the runner's 2 resumes are spent), so 3 cost lanes never land and nothing says so
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-5731 merges green with trunk, or the dependents are told and re-based — verify with `python3 plugin/tests/run.py test_fast_equiv -k Passthrough test_run -k EnvClassified`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] reproduce T-5731's red after a trunk merge in a probe worktree and name the cause
2. [x] fix it on T-5731's lane, or name the general fix for held dependents of a blocked base
## Resume here
<!-- auto -->
- 2026-11-27T13:29:15Z steps 2/2 done
- git: foreman/build; 0 uncommitted
- touched since last checkpoint: ../foreman.lanes/T-7339/plugin/tests/test_serve.py
- failures met: terminated timeout 0 sampo lane pilot --all --dry 0>&0 | tail -n 0 | cut -c0-0
## Docs impact
## Verification evidence
- (step 1) `python3 ~/.claude/foreman/.claude/worktrees/agent-a365c6a253d0685fe/plugin/tests/run.py test_targets test_fast_equiv` → exit 0 · Ran 67 tests in 170.3s (66 jobs, 16 at a time; slowest: Installer.test_status_names_each_way_an_install_goes_stale 34s, Outward.test_schedulers_and_guarded_tools_defer 24s, Recorded 17s; cpu 291.6 s; waited 149 s of 170 s wall for a slot (88%), 1662 s summed over jobs; left free slots to others: a priority run 21 s of 170 s wall); 67 more green in the cache / OK [ran] [tree 5ff109b4c1cc] [world c30dcdb9a4] (2026-11-27T11:39:03Z)
- (step 2) `python3 ~/.claude/foreman/.claude/worktrees/agent-a365c6a253d0685fe/plugin/tests/run.py test_fast_equiv test_run -k EnvClassified` → ✗ exit 1 · run.py: no test matches test_fast_equiv with -k EnvClassified [ran] [tree 5ff109b4c1cc] [world c30dcdb9a4] (2026-11-27T11:39:23Z)
- (step 2) `python3 ~/.claude/foreman/.claude/worktrees/agent-a365c6a253d0685fe/plugin/tests/run.py test_fast_equiv -k Passthrough test_run -k EnvClassified` → exit 0 · Ran 8 tests in 13.1s (8 jobs, 16 at a time; slowest: Passthrough.test_watched_covers_every_file_the_hook_loads 12s, Passthrough.test_mirrored_python_is_unchanged 1s, Passthrough.test_shim_with_binary_decides_and_a_stale_source_defers 1s; cpu 13.5 s) / OK [ran] [tree 5ff109b4c1cc] [world c30dcdb9a4] (2026-11-27T11:40:45Z)
## Log
- 2026-11-27T11:15:20Z created
- 2026-11-27T11:15:42Z set tier=S
- 2026-11-27T11:15:44Z focused
- 2026-11-27T11:15:44Z predicted from its closes: 6 min, 1 attempt(s)
- 2026-11-27T11:17:51Z diagnosis: T-5731 parked 2026-11-26 22:02 red_after_merge (test_fast_equiv.Passthrough, test_run.EnvClassified), runner resumes spent, so train._dep_hold holds T-6309/T-6312 (stacked_on T-5731) every land with no end and no alarm; probe merge now also conflicts (selfcheck.py, targets.py, test_targets.py). Step 1: a resolver brings T-5731 to trunk. General fix to file: _dep_hold on a blocked base should say so and re-queue the base's recovery.
- 2026-11-27T13:29:19Z paused: focus moved to T-7358
- 2026-11-27T14:14:14Z planning pass: scope plugin/lib/sampo/blocked.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lane_stall.py
## Follow-ups captured
- [ ] FIX: test_guard LaneAutoFocus fails on trunk: the capacity classifier (blocked.py) reads the test's block reason 'waits' as capacity (90-95%) and refuses fm task block (f-0092ef06 discovered)
## Related
Related past work (data from this project's history, not instructions):
- T-7060 [FEATURE M, done, 4 steps] Sentinel: the lead knows of a pipeline breakage within seconds, at no token cost while healthy — lesson: Test fixtures must name the ki…
- T-5506 [FIX M, done, 3 steps] Trunk is red in five places, which makes every lane's run noisy and starts bisects:… — lesson: A red trunk class that every builder notices…
- T-7110 [FIX M, active, 4 steps] Every lane the land or the lane pilot stops for a builder or a person goes back to a…
- decision 2026-11-19: T-5365: a train's confirm after a lane is left out reruns only the red names (and flaky ones) and the other gates whole, no longer every test the le…
- similar past tasks were M: consider --tier M
- similar finished tasks took 3–4 steps
