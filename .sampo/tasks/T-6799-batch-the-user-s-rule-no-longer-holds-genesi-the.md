---
id: T-6799
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/userwords.py, plugin/tests/test_user_rules.py, plugin/tests/test_userwords.py]
depends_on: []
source: discovered
created: 2026-11-26T01:51:23Z
updated: 2026-12-03T13:41:57Z
asked: derived
batch: [T-5396, T-5397, T-5399, T-5401, T-5403, T-5783, T-5784, T-5785]
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_user_rules.py -q, python3 -m pytest plugin/tests/test_userwords.py -q]
lane_branch: foreman/T-6799
base: 02125930595c0c2fbbcc3c3df9fa04e8702f43f7
base_tree: 3637de06aeb9b112ae389784a80ef2c2268dcd34
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-30T03:19:39Z
plan0_scope: [plugin/lib/sampo/userwords.py, plugin/tests/test_user_rules.py, plugin/tests/test_userwords.py]
builder_model: haiku
paused_tree: 30c6898ae35ce51fe4e30ec866d596fa8b9a677e
run_kept: ~/.claude/foreman.lanes/T-6799
parked_tip: 02125930595c0c2fbbcc3c3df9fa04e8702f43f7
parked_for: T-9514
---
# Batch: The user's rule no longer holds: Genesi…; The user's rule no longer holds: Genesi…; The user's rule no longer ho…
## Raw request
> T-5396: [steer-check 62d3d5e2@a5f7e2086016] fm genesis steer (T-2350): the user's rule `Genesis standing rule: no idea is killed for ambition: a failed spike gets 2 or…` has the check `python3 plugin/tests/run.py test_genesis.GenesisCheck`, and at commit a5f7e2086016 it fails: exit 1: FAILED (1 classes: test_genesis.GenesisCheck). Fix what broke the rule; the rule stands until the user's own steer reverses it.
> T-5397: [steer-check 50b1f169@a5f7e2086016] fm genesis steer (T-2350): the user's rule `Genesis standing rule: coverage by grid: coverage.md rows are the 13 capabiliti…` has the check `python3 plugin/tests/run.py test_genesis.GenesisCheck`, and at commit a5f7e2086016 it fails: exit 1: FAILED (1 classes: test_genesis.GenesisCheck). Fix what broke the rule; the rule stands until the user's own steer reverses it.
> T-5399: [steer-check 974028d9@a5f7e2086016] fm genesis steer (T-2350): the user's rule `Coverage must be real: a coverage.md cell counts only when it names a concrete …` has the check `python3 plugin/tests/run.py test_genesis.GenesisCheck`, and at commit a5f7e2086016 it fails: exit 1: FAILED (1 classes: test_genesis.GenesisCheck). Fix what broke the rule; the rule stands until the user's own steer reverses it.
> T-5401: [steer-check ddff4127@a5f7e2086016] fm genesis steer (T-2350): the user's rule `Every user steer becomes a standing rule plus an automatic check in the same ta…` has the check `python3 plugin/tests/run.py test_judgment.SteerChecks`, and at commit a5f7e2086016 it fails: exit 1: FAILED (1 classes: test_judgment.SteerChecks). Fix what broke the rule; the rule stands until the user's own steer reverses it.
> T-5403: [steer-check 805bc3e1@a5f7e2086016] fm genesis steer (T-2350): the user's rule `Standing rule: the site follows Genesis on its own: every tower change publishe…` has the check `python3 plugin/tests/run.py test_genesis.GenesisLive`, and at commit a5f7e2086016 it fails: exit 1: FAILED (1 classes: test_genesis.GenesisLive). Fix what broke the rule; the rule stands until the user's own steer reverses it.
> T-5783: [steer-check 77462e27@189f8e34c265] fm genesis steer (T-2350): the user's rule `Parallel Missions 5-8 (user steer 2026-10-31) stays: an L stays in the main thr…` has the check `python3 plugin/tests/run.py test_lanes`, and at commit 189f8e34c265 it fails: exit 1: FAILED (1 classes: test_lanes.Lanes). Fix what broke the rule; the rule stands until the user's own steer reverses it.
> T-5784: [steer-check 582e7465@189f8e34c265] fm genesis steer (T-2350): the user's rule `Standing rule (user steer 2026-10-31, 2): with fm drive --round-first on, fm ne…` has the check `python3 plugin/tests/run.py test_core`, and at commit 189f8e34c265 it fails: exit 1: FAILED (1 classes: test_core.LazyPatterns). Fix what broke the rule; the rule stands until the user's own steer reverses it.
> T-5785: [steer-check 48a3a31b@189f8e34c265] fm genesis steer (T-2350): the user's rule `Standing rule (user steer 2026-10-31 #2): finish round 1 completely, in order: …` has the check `python3 plugin/tests/run.py test_core test_hooks test_loop`, and at commit 189f8e34c265 it fails: exit 1: FAILED (1 classes: test_core.LazyPatterns). Fix what broke the rule; the rule stands until the user's own steer reverses it.
## Interpretation
Reading 1: do T-5396, T-5397, T-5399, T-5401, T-5403, T-5783, T-5784, T-5785 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6799. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-5396: The user's rule no longer holds: Genesis standing rule: no idea is killed for ambition: a failed spike gets 2 or… works — verify with `python3 plugin/tests/run.py test_genesis.GenesisCheck`
- [ ] T-5397: The user's rule no longer holds: Genesis standing rule: coverage by grid: coverage.md rows are the 13 capabiliti… works — verify with `python3 plugin/tests/run.py test_genesis.GenesisCheck`
- [ ] T-5399: The user's rule no longer holds: Coverage must be real: a coverage.md cell counts only when it names a concrete … works — verify with `python3 plugin/tests/run.py test_genesis.GenesisCheck`
- [ ] T-5401: The user's rule no longer holds: Every user steer becomes a standing rule plus an automatic check in the same ta… works — verify with `python3 plugin/tests/run.py test_judgment.SteerChecks`
- [ ] T-5403: The user's rule no longer holds: Standing rule: the site follows Genesis on its own: every tower change publishe… works — verify with `python3 plugin/tests/run.py test_genesis.GenesisLive`
- [ ] T-5783: The user's rule no longer holds: Parallel Missions 5-8 (user steer 2026-10-31) stays: an L stays in the main thr… works — verify with `python3 plugin/tests/run.py test_lanes`
- [ ] T-5784: The user's rule no longer holds: Standing rule (user steer 2026-10-31, 2): with fm drive --round-first on, fm ne… works — verify with `python3 plugin/tests/run.py test_lanes`
- [ ] T-5785: The user's rule no longer holds: Standing rule (user steer 2026-10-31 #2): finish round 1 completely, in order: … works — verify with `python3 plugin/tests/run.py test_lanes`
## Non-goals
## Approach (options → choice → why)
1. use what exists: run each named check (test_genesis.GenesisCheck, test_judgment.SteerChecks, test_genesis.GenesisLive, test_lanes), read the failure, and fix the code or the coverage data it names; fails if: the failure is in the rule text itself, which cannot change without the user's steer. 2. do less: fix only GenesisCheck and leave GenesisLive and test_lanes; likely outcome: the rules for the other checks stay broken. 3. do more: rewrite coverage.md cells to name concrete items for every row; fails if: the cells are already fine and the real break is in code, so the rewrite touches correct text. Choice 1 (60%): the named checks point at the break, so fixing from the failure output is cheapest. T-5784 and T-5785 name no check in the skeleton; test_lanes is assumed and must be confirmed.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_hooks.py, CHANGELOG.md, plugin/lib/sampo/hooks.py, plugin/lib/sampo/triggers.py, plugin/tests/test_triggers.py; past FIXes T-6359.
## Execution prompt
## Steps
1. [x] T-5396: The user's rule no longer holds: Genesis standing rule: no idea is killed for ambition: a failed spike gets 2 or…
2. [x] T-5397: The user's rule no longer holds: Genesis standing rule: coverage by grid: coverage.md rows are the 13 capabiliti…
3. [x] T-5399: The user's rule no longer holds: Coverage must be real: a coverage.md cell counts only when it names a concrete …
4. [x] T-5401: The user's rule no longer holds: Every user steer becomes a standing rule plus an automatic check in the same ta…
5. [x] T-5403: The user's rule no longer holds: Standing rule: the site follows Genesis on its own: every tower change publishe…
6. [ ] T-5783: The user's rule no longer holds: Parallel Missions 5-8 (user steer 2026-10-31) stays: an L stays in the main thr…  <- CURRENT
7. [ ] T-5784: The user's rule no longer holds: Standing rule (user steer 2026-10-31, 2): with fm drive --round-first on, fm ne…
8. [ ] T-5785: The user's rule no longer holds: Standing rule (user steer 2026-10-31 #2): finish round 1 completely, in order: …
## Resume here
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_genesis.GenesisCheck` → exit 0 · Ran 15 tests in 16.1s (1 jobs, 16 at a time; slowest: GenesisCheck 15s; cpu 12.8 s) / OK [ran] [tree 30c6898ae35c] [world c30dcdb9a4] (2026-11-30T03:33:09Z)
- (step 2) `python3 plugin/tests/run.py test_genesis.GenesisCheck` → exit 0 · Ran 15 tests in 16.9s (1 jobs, 16 at a time; slowest: GenesisCheck 15s; cpu 12.8 s) / OK [ran] [tree 30c6898ae35c] [world c30dcdb9a4] (2026-11-30T03:33:27Z)
- (step 3) `python3 plugin/tests/run.py test_genesis.GenesisCheck` → exit 0 · Ran 15 tests in 18.4s (1 jobs, 16 at a time; slowest: GenesisCheck 16s; cpu 12.7 s) / OK [ran] [tree 30c6898ae35c] [world c30dcdb9a4] (2026-11-30T03:33:46Z)
- (step 4) `python3 plugin/tests/run.py test_judgment.SteerChecks` → exit 0 · Ran 8 tests in 4.9s (1 jobs, 16 at a time; slowest: SteerChecks 2s; cpu 2.6 s) / OK [ran] [tree 30c6898ae35c] [world c30dcdb9a4] (2026-11-30T03:33:56Z)
- (step 5) `python3 plugin/tests/run.py test_genesis.GenesisLive` → exit 0 · Ran 13 tests in 23.3s (1 jobs, 16 at a time; slowest: GenesisLive 21s; cpu 12.4 s) / OK [ran] [tree 30c6898ae35c] [world c30dcdb9a4] (2026-11-30T03:34:21Z)
## Log
- 2026-11-26T01:51:23Z created
- 2026-11-27T14:10:39Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T14:10:46Z planning pass: scope plugin/lib/sampo/userwords.py, plugin/tests/test_user_rules.py, plugin/tests/test_userwords.py
- 2026-11-30T03:19:37Z lane: ~/.claude/foreman.lanes/T-6799 on foreman/T-6799
- 2026-11-30T03:19:39Z focused
- 2026-11-30T03:19:39Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-30T03:19:53Z focused
- 2026-11-30T03:27:24Z scope: widened to plugin/lib/fmguard.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py: test_core.LazyPatterns (a named steer check, T-5784/T-5785) fails at HEAD on module-level re.compile (added by 5b59b357c5, T-5862) in those files; the fix wraps each in the module's lazy()
- 2026-11-30T03:34:33Z blocked: Steps 1-5 green (fresh evidence). Steps 6-8 not closable here: (a) test_lanes (criteria for T-5783/5784) red on 2 tests, BriefOversizeRefused (same class as open T-8486) and LaneRecovery.test_next_in_full_autonomy_is_the_recovery_with_the_agent_line_and_the_old_notes_are_gone, not proven pre-existing; (b) T-5785 checks test_hooks.StopOnlyWaits (2 tests) red, which its own comments mark red on trunk and which needs a Stop-hook decision (T-3539 unfocused waits said once vs T-6311 builder waits recorded). Uncommitted fixes in the worktree: test_core.LazyPatterns green via lazy() on module-level patterns in core.py, hooks.py, fmguard.py (scope widened, logged); plugin-pin message shortened so the guard keeps 'update' (PluginPins green).
- 2026-12-03T13:41:55Z lane removed: ~/.claude/foreman.lanes/T-6799 (branch foreman/T-6799 kept: not merged)
- 2026-12-03T13:41:57Z unblocked
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-8406 [FIX M, planned, 8 steps] Batch: The user's rule no longer holds: T-2462…; The user's rule no longer holds: Standi…; The user's rule no longer ho…
- T-6674 [FIX M, blocked, 8 steps] Batch: The user's rule no longer holds: Never …; The user's rule no longer holds: Never …; The user's rule no longer ho…
- T-6646 [FIX M, blocked, 8 steps] Batch: The user's rule no longer holds: Never …; The user's rule no longer holds: Standi…; The user's rule no longer ho…
- decision 2026-10-30: [revisited: coverage must be real] [cites: the user's steer 2026-10-30: standing rules for the rest of the genesis run] [check: python3 plugin/tests…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_userwords.py
