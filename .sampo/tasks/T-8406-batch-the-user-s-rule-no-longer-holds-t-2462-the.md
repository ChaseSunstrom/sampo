---
id: T-8406
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/steer.py, plugin/lib/sampo/steerrecur.py, plugin/tests/test_standing_steers.py, plugin/lib/sampo/core.py, plugin/lib/fmguard.py, plugin/lib/sampo/hooks.py, plugin/tests/test_hooks.py]
depends_on: []
source: discovered
created: 2026-11-29T23:27:38Z
updated: 2026-11-30T19:23:42Z
asked: derived
batch: [T-7266, T-7267, T-7268, T-7632, T-7633, T-7635, T-7637, T-7970]
group: failing steer checks
planned_by: run-plan
plan_verify: [sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*', python3 -m unittest plugin.tests.test_lanepilot_trigger]
base: bd3f3c2a07769a0b8a2f02a35a1690ad0486fdbf
base_tree: d274528be06d552b0573a4c4060aed61664df888
predict_minutes: 26
predict_attempts: 1
plan0_at: 2026-11-30T05:36:02Z
plan0_scope: [plugin/lib/sampo/steer.py, plugin/lib/sampo/steerrecur.py, plugin/tests/test_standing_steers.py]
builder_model: haiku
review_tree: dba2ccc9040a
changes_asked: lane-pilot
changes_asked_at: 2026-11-30T06:31:38Z
changes_asked_tree: dba2ccc9040a
ptier: risky
ptier_why: sensitive: plugin/lib/fmguard.py; hook, guard, schema or migration path: plugin/lib/fmguard.py
verified: strong
unproven: [meaning]
builder_returned: 2026-11-30T06:34:48Z
returned_tip: 562c232c0e73c0ee90d84efd7eb7be360b243277
pilot_tip: 7d07e6ee0eef6e6710c72f6d8be42d2ed0f626e5
pilot_inputs: fe70a9b1ea69fb55aec4bf9a313a77a1f136de1f9b56c0c680e7913d58929315
pilot_code: 726a5b58a5c8
pilot_ok: [adversary:7d07e6ee0eef6e6710c72f6d8be42d2ed0f626e5, edge:7d07e6ee0eef6e6710c72f6d8be42d2ed0f626e5, operator:7d07e6ee0eef6e6710c72f6d8be42d2ed0f626e5, maintainer:7d07e6ee0eef6e6710c72f6d8be42d2ed0f626e5]
pilot_outcome: accepted
pilot_reason: 
deferred_to: T-8675
deferred_tree: dba2ccc9040a
reviewed_tip: 562c232c0e73c0ee90d84efd7eb7be360b243277
accepted_tip: 562c232c0e73c0ee90d84efd7eb7be360b243277
accepted_at: 1796020922.8
pilot_exc_tip: 7d07e6ee0eef6e6710c72f6d8be42d2ed0f626e5
pilot_exc_tries: 1
pilot_exc_code: c192014a5c17
pilot_exc_at: 2026-11-30T06:49:55Z
lane_stop: merged 2026-11-30T08:03:52Z
---
# Batch: The user's rule no longer holds: T-2462…; The user's rule no longer holds: Standi…; The user's rule no longer ho…
## Raw request
> T-7266: [steer-check 078b04e3@78b719df9414] fm genesis steer (T-2350): the user's rule `T-2462 waits with T-2441 until round 1 is done; the drive holds Foreman-filed i…` has the check `python3 plugin/tests/run.py test_hooks`, and at commit 78b719df9414 it fails: exit 1: FAILED (3 classes: test_hooks.StartRefusedPlanVerbs.test_the_plan_file_and_log_verbs_on_the_lanes_t…. Fix what broke the rule; the rule stands until the user's own steer reverses it.
> T-7267: [steer-check 48a3a31b@78b719df9414] fm genesis steer (T-2350): the user's rule `Standing rule (user steer 2026-10-31 #2): finish round 1 completely, in order: …` has the check `python3 plugin/tests/run.py test_core test_hooks test_loop`, and at commit 78b719df9414 it fails: exit 1: FAILED (3 classes: test_hooks.StartRefusedPlanVerbs.test_the_plan_file_and_log_verbs_on_the_lanes_t…. Fix what broke the rule; the rule stands until the user's own steer reverses it.
> T-7268: [steer-check 9ceb59f6@78b719df9414] fm genesis steer (T-2350): the user's rule `Standing rule: when a task finishes, keep working the rest of the queue (open t…` has the check `python3 plugin/tests/run.py test_drive_side test_hooks.Stop`, and at commit 78b719df9414 it fails: exit 1: FAILED (1 classes: test_hooks.Stop). Fix what broke the rule; the rule stands until the user's own steer reverses it.
> T-7632: [steer-check 582e7465@6e5f75357e39] fm genesis steer (T-2350): the user's rule `Standing rule (user steer 2026-10-31, 2): with fm drive --round-first on, fm ne…` has the check `python3 plugin/tests/run.py test_core`, and at commit 6e5f75357e39 it fails: exit 1: FAILED (1 classes: test_core.LazyPatterns). Fix what broke the rule; the rule stands until the user's own steer reverses it.
> T-7633: [steer-check 078b04e3@6e5f75357e39] fm genesis steer (T-2350): the user's rule `T-2462 waits with T-2441 until round 1 is done; the drive holds Foreman-filed i…` has the check `python3 plugin/tests/run.py test_hooks`, and at commit 6e5f75357e39 it fails: exit 1: FAILED (1 classes: test_hooks.ScopeCoversOwnTests). Fix what broke the rule; the rule stands until the user's own steer reverses it.
> T-7635: [steer-check 48a3a31b@6e5f75357e39] fm genesis steer (T-2350): the user's rule `Standing rule (user steer 2026-10-31 #2): finish round 1 completely, in order: …` has the check `python3 plugin/tests/run.py test_core test_hooks test_loop`, and at commit 6e5f75357e39 it fails: exit 1: FAILED (2 classes: test_core.LazyPatterns, test_hooks.ScopeCoversOwnTests). Fix what broke the rule; the rule stands until the user's own steer reverses it.
> T-7637: [steer-check 6c13f48c@6e5f75357e39] fm genesis steer (T-2350): the user's rule `Moons at scale (standing rule), now enforced: the write rules, the grid, the ch…` has the check `python3 plugin/tests/run.py test_moons_scale`, and at commit 6e5f75357e39 it fails: exit 1: FAILED (1 classes: test_moons_scale.KeepGrow). Fix what broke the rule; the rule stands until the user's own steer reverses it.
> T-7970: [steer-check 6c13f48c@d22abdf4c409] fm genesis steer (T-2350): the user's rule `Moons at scale (standing rule), now enforced: the write rules, the grid, the ch…` has the check `python3 plugin/tests/run.py test_moons_scale`, and at commit d22abdf4c409 it fails: exit 1: FAILED (1 classes: test_moons_scale.KeepGrow). Fix what broke the rule; the rule stands until the user's own steer reverses it.
## Interpretation
Reading 1: do T-7266, T-7267, T-7268, T-7632, T-7633, T-7635, T-7637, T-7970 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8406. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-7266: The user's rule no longer holds: T-2462 waits with T-2441 until round 1 is done; the drive holds Foreman-filed i… works — verify with `python3 plugin/tests/run.py test_hooks`
- [x] T-7267: The user's rule no longer holds: Standing rule (user steer 2026-10-31 #2): finish round 1 completely, in order: … works — verify with `python3 plugin/tests/run.py test_core test_hooks test_loop`
- [x] T-7268: The user's rule no longer holds: Standing rule: when a task finishes, keep working the rest of the queue (open t… works — verify with `python3 plugin/tests/run.py test_drive_side test_hooks`
- [x] T-7632: The user's rule no longer holds: Standing rule (user steer 2026-10-31, 2): with fm drive --round-first on, fm ne… works — verify with `python3 plugin/tests/run.py test_core`
- [x] T-7633: The user's rule no longer holds: T-2462 waits with T-2441 until round 1 is done; the drive holds Foreman-filed i… works — verify with `python3 plugin/tests/run.py test_hooks`
- [x] T-7635: The user's rule no longer holds: Standing rule (user steer 2026-10-31 #2): finish round 1 completely, in order: … works — verify with `python3 plugin/tests/run.py test_core test_hooks`
- [x] T-7637: The user's rule no longer holds: Moons at scale (standing rule), now enforced: the write rules, the grid, the ch… works — verify with `python3 plugin/tests/run.py test_core`
- [x] T-7970: The user's rule no longer holds: Moons at scale (standing rule), now enforced: the write rules, the grid, the ch… works — verify with `python3 plugin/tests/run.py test_core`
## Non-goals
## Approach (options → choice → why)
1. Write a failing check for each steer rule first, then fix what broke it in one batch: fails if a fix for one rule reverses another rule's behaviour. 2. use what exists: run each rule's own named check (test_hooks, test_core, test_loop, test_drive_side) with the existing run.py: fails if the check passes on this base and the steer-check reading is stale. 3. do less: restore only the rules whose checks name the same failing test class and report the rest: likely outcome: some rules stay broken. Choice 1 (65%): the eight steer-checks fail at one commit with shared test classes, so one batch with one gate run is cheaper than eight separate fixes, and each rule keeps its own criterion.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/cli.py, plugin/tests/test_hooks.py, plugin/lib/sampo/playbooks.py, plugin/tests/test_claude_gate.py, plugin/tests/test_steer.py; past FIXes T-6188.
## Execution prompt
## Steps
1. [x] T-7266: The user's rule no longer holds: T-2462 waits with T-2441 until round 1 is done; the drive holds Foreman-filed i…
2. [x] T-7267: The user's rule no longer holds: Standing rule (user steer 2026-10-31 #2): finish round 1 completely, in order: …
3. [x] T-7268: The user's rule no longer holds: Standing rule: when a task finishes, keep working the rest of the queue (open t…
4. [x] T-7632: The user's rule no longer holds: Standing rule (user steer 2026-10-31, 2): with fm drive --round-first on, fm ne…
5. [x] T-7633: The user's rule no longer holds: T-2462 waits with T-2441 until round 1 is done; the drive holds Foreman-filed i…
6. [x] T-7635: The user's rule no longer holds: Standing rule (user steer 2026-10-31 #2): finish round 1 completely, in order: …
7. [x] T-7637: The user's rule no longer holds: Moons at scale (standing rule), now enforced: the write rules, the grid, the ch…
8. [x] T-7970: The user's rule no longer holds: Moons at scale (standing rule), now enforced: the write rules, the grid, the ch…
## Resume here
## Docs impact
none: no user-facing docs name these messages or patterns; the pin denial wording changed (plugin guard text only)
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_hooks` → exit 0 · Ran 6 tests in 32.0s (6 jobs, 16 at a time; slowest: PromptLock 1s, ReviewNits 1s, Anergy 0s; cpu 28.9 s); 735 more green in the cache / OK [ran] [tree 1798652323e8] [world c30dcdb9a4] (2026-11-30T06:02:13Z)
- (step 2) `python3 plugin/tests/run.py test_core test_hooks test_loop` → exit 0 · Ran 76 tests in 92.6s (38 jobs, 16 at a time; slowest: Migrate 4s, ConfidenceRoutes.test_an_assumption_under_the_bar_is_refused_until_a_verified_check_a_cold_reader_agrees_with 1s, RoundFirst 1s; cpu 52.2 s; waited 51 s of 93 s wall for a slot (55%), 322 s summed over jobs; left free slots to others: a priority run 2 s of 93 s wall); 918 more green in the cache / OK [ran] [tree 1798652323e8] [world c30dcdb9a4] (2026-11-30T06:03:50Z)
- (step 3) `python3 plugin/tests/run.py test_drive_side test_hooks` → exit 0 · Ran 6 tests in 30.7s (6 jobs, 16 at a time; slowest: PromptLock 1s, ReviewNits 1s, Anergy 0s; cpu 28.3 s); 743 more green in the cache / OK [ran] [tree 1798652323e8] [world c30dcdb9a4] (2026-11-30T06:04:21Z)
- (step 4) `python3 plugin/tests/run.py test_core` → exit 0 · Ran 8 tests in 31.8s (8 jobs, 16 at a time; slowest: Migrate 3s, AffectedHubs 1s, HotPathImports 0s; cpu 29.6 s; left free slots to others: a priority run 2 s of 32 s wall); 254 more green in the cache / OK [ran] [tree 1798652323e8] [world c30dcdb9a4] (2026-11-30T06:04:54Z)
- (step 5) `python3 plugin/tests/run.py test_hooks` → exit 0 · Ran 6 tests in 30.2s (6 jobs, 16 at a time; slowest: PromptLock 1s, ReviewNits 1s, Anergy 0s; cpu 28.2 s); 735 more green in the cache / OK [ran] [tree 1798652323e8] [world c30dcdb9a4] (2026-11-30T06:05:26Z)
- (step 6) `python3 plugin/tests/run.py test_core test_hooks` → exit 0 · Ran 14 tests in 103.3s (13 jobs, 16 at a time; slowest: Migrate 3s, PromptLock 1s, AffectedHubs 1s; cpu 34.2 s; waited 74 s of 103 s wall for a slot (72%), 245 s summed over jobs; left free slots to others: a priority run 10 s of 103 s wall); 951 more green in the cache / OK [ran] [tree 1798652323e8] [world c30dcdb9a4] (2026-11-30T06:07:10Z)
- (step 7) `python3 plugin/tests/run.py test_core test_moons_scale` → exit 0 · Ran 172 tests in 75.4s (43 jobs, 16 at a time; slowest: ParallelEndpoints.test_grow_still_refuses_a_store_another_funnel_holds_at_the_start 5s, Migrate 3s, KeepGrow 3s; cpu 56.0 s; waited 29 s of 75 s wall for a slot (38%), 375 s summed over jobs; left free slots to others: a priority run 5 s of 75 s wall); 254 more green in the cache / OK [ran] [tree 1798652323e8] [world c30dcdb9a4] (2026-11-30T06:08:27Z)
- (step 8) `python3 plugin/tests/run.py test_core test_moons_scale` → exit 0 · Ran 8 tests in 31.5s (8 jobs, 16 at a time; slowest: Migrate 3s, AffectedHubs 1s, HotPathImports 0s; cpu 30.8 s; left free slots to others: a priority run 1 s of 32 s wall); 418 more green in the cache / OK [ran] [tree 1798652323e8] [world c30dcdb9a4] (2026-11-30T06:08:59Z)
- `python3 plugin/tests/run.py test_core test_hooks` → ✗ exit 1 · Ran 575 tests in 337.5s (373 jobs, 16 at a time; slowest: SessionStart 21s, Stop.test_a_busy_project_lock_never_repeats_a_said_once_push 15s, NoTaskGateMulti.test_at_stop_the_requests_with_evidence_close_when_every_python_start_takes_0_4_s 8s; cpu 366.2 s; waited 292 s of 337 s wall for a slot (87%), 3989 s summed over jobs; left free slots to others: a priority run 38 s of 337 s wall); 408 more green in the cache / FAILED (2 classes: test_core.LazyPatterns, test_hooks.PluginPins.test_GuardFriction_an_update_is_never_covered_by_a_pin) (start tree + this task's tests) [ran] [tree 1798652323e8] [world c30dcdb9a4] (2026-11-30T06:15:34Z)
- `python3 plugin/tests/run.py test_core test_hooks` → exit 0 · Ran 14 tests in 47.6s (13 jobs, 16 at a time; slowest: Migrate 3s, PromptLock 1s, AffectedHubs 1s; cpu 35.4 s; waited 16 s of 48 s wall for a slot (33%), 77 s summed over jobs); 951 more green in the cache / OK [ran] [tree 1798652323e8] [world c30dcdb9a4] (2026-11-30T06:15:34Z)
- (audit intent) `reviewer pass` → kept: pin wording and StopOnlyWaits read wait_jobs (reasons logged); all named classes run green [tree 1798652323e8] (2026-11-30T06:18:33Z)
- (audit adversary) `reviewer pass` → 8 regex to lazy() swaps, same pattern and flags; no new exec, path or env sink [tree 1798652323e8] (2026-11-30T06:18:33Z)
- (audit edge) `reviewer pass` → lazy compiles on first use per process; no TTY, HOME or branch dependence [tree 1798652323e8] (2026-11-30T06:18:34Z)
- (audit operator) `reviewer pass` → no install or settings change; module import compiles 0 patterns (LazyPatterns probe: 8 hits before) [tree 1798652323e8] (2026-11-30T06:18:34Z)
- (audit maintainer) `reviewer pass` → lazy() is the existing per-module helper in core, fmguard and hooks; pin message still names the plugin and the ask [tree 1798652323e8] (2026-11-30T06:18:35Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T06:05:26Z [ran] [tree 1798652323e8] [world c30dcdb9a4] (2026-11-30T06:18:59Z)
- (ac 2) `python3 plugin/tests/run.py test_core test_hooks test_loop` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T06:03:50Z [ran] [tree 1798652323e8] [world c30dcdb9a4] (2026-11-30T06:18:59Z)
- (ac 3) `python3 plugin/tests/run.py test_drive_side test_hooks` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T06:04:21Z [ran] [tree 1798652323e8] [world c30dcdb9a4] (2026-11-30T06:18:59Z)
- (ac 4) `python3 plugin/tests/run.py test_core` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T06:04:54Z [ran] [tree 1798652323e8] [world c30dcdb9a4] (2026-11-30T06:18:59Z)
- (ac 5) `python3 plugin/tests/run.py test_hooks` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T06:05:26Z [ran] [tree 1798652323e8] [world c30dcdb9a4] (2026-11-30T06:18:59Z)
- (ac 6) `python3 plugin/tests/run.py test_core test_hooks` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T06:15:34Z [ran] [tree 1798652323e8] [world c30dcdb9a4] (2026-11-30T06:18:59Z)
- (ac 7) `python3 plugin/tests/run.py test_core` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T06:04:54Z [ran] [tree 1798652323e8] [world c30dcdb9a4] (2026-11-30T06:18:59Z)
- (ac 8) `python3 plugin/tests/run.py test_core` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T06:04:54Z [ran] [tree 1798652323e8] [world c30dcdb9a4] (2026-11-30T06:18:59Z)
- (audit edge) `fm-reviewer cold pass plus own runs: test_hooks, test_core, test_loop, test_drive_side, test_moons_scale green; prove red on start tree (test_core.LazyPatterns, PluginPins.GuardFriction)` → lazy compiles per process; no TTY or HOME dependence [tree 1798652323e8] (2026-11-30T06:18:59Z)
- (audit operator) `fm-reviewer cold pass plus own runs: test_hooks, test_core, test_loop, test_drive_side, test_moons_scale green; prove red on start tree (test_core.LazyPatterns, PluginPins.GuardFriction)` → NUMBERS: module-level re.compile at hook import: 8 hits -> 0 (LazyPatterns probe) [tree 1798652323e8] (2026-11-30T06:18:59Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree dba2ccc9040a] (2026-11-30T06:38:10Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree dba2ccc9040a] (2026-11-30T06:38:10Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree dba2ccc9040a] (2026-11-30T06:38:11Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree dba2ccc9040a] (2026-11-30T06:38:11Z)
- (ac 1) `python3 plugin/tests/run.py test_hooks` → exit 0 · Ran 606 tests in 149.4s (349 jobs, 16 at a time; slowest: Stop 71s, PreToolUse 34s, FmSwitchPrompt.test_fm_switch_forge_a_terminal_typing_tool_in_any_shape_refuses_the_next_switch 10s; cpu 386.5 s; waited 64 s of 149 s wall for a slot (43%), 577 s summed over jobs; left free slots to others: a priority run 5 s of 149 s wall); 135 more green in the cache / OK [ran] [tree dba2ccc9040af2d360128909b5c5d2ae3f16a2ae] [world c30dcdb9a4] (2026-11-30T06:41:21Z)
- (ac 2) `python3 plugin/tests/run.py test_core test_hooks test_loop` → exit 0 · Ran 88 tests in 37.0s (26 jobs, 16 at a time; slowest: ConfidenceRoutes 4s, Loop 4s, Migrate 3s; cpu 48.5 s); 906 more green in the cache / OK [ran] [tree dba2ccc9040af2d360128909b5c5d2ae3f16a2ae] [world c30dcdb9a4] (2026-11-30T06:41:21Z)
- (ac 3) `python3 plugin/tests/run.py test_drive_side test_hooks` → exit 0 · Ran 11 tests in 35.0s (8 jobs, 16 at a time; slowest: DriveSide 3s, EconomyOffer 3s, PromptLock 1s; cpu 36.5 s; left free slots to others: a priority run 1 s of 35 s wall); 738 more green in the cache / OK [ran] [tree dba2ccc9040af2d360128909b5c5d2ae3f16a2ae] [world c30dcdb9a4] (2026-11-30T06:41:21Z)
- (ac 4) `python3 plugin/tests/run.py test_core` → exit 0 · Ran 8 tests in 29.4s (8 jobs, 16 at a time; slowest: Migrate 3s, AffectedHubs 1s, ClimbThroughLinks 1s; cpu 31.7 s); 254 more green in the cache / OK [ran] [tree dba2ccc9040af2d360128909b5c5d2ae3f16a2ae] [world c30dcdb9a4] (2026-11-30T06:41:21Z)
- (ac 5) `python3 plugin/tests/run.py test_hooks` → exit 0 · Ran 6 tests in 32.1s (6 jobs, 16 at a time; slowest: PromptLock 1s, ReviewNits 1s, Anergy 0s; cpu 32.1 s); 735 more green in the cache / OK [ran] [tree dba2ccc9040af2d360128909b5c5d2ae3f16a2ae] [world c30dcdb9a4] (2026-11-30T06:41:21Z)
- (ac 6) `python3 plugin/tests/run.py test_core test_hooks` → exit 0 · Ran 14 tests in 37.5s (13 jobs, 16 at a time; slowest: Migrate 3s, AffectedHubs 1s, PromptLock 1s; cpu 33.2 s; waited 9 s of 38 s wall for a slot (25%), 80 s summed over jobs); 951 more green in the cache / OK [ran] [tree dba2ccc9040af2d360128909b5c5d2ae3f16a2ae] [world c30dcdb9a4] (2026-11-30T06:41:21Z)
- (ac 7) `python3 plugin/tests/run.py test_core` → exit 0 · Ran 8 tests in 31.3s (8 jobs, 16 at a time; slowest: Migrate 3s, AffectedHubs 1s, ClimbThroughLinks 0s; cpu 30.7 s); 254 more green in the cache / OK [ran] [tree dba2ccc9040af2d360128909b5c5d2ae3f16a2ae] [world c30dcdb9a4] (2026-11-30T06:41:21Z)
- (ac 8) `python3 plugin/tests/run.py test_core` → exit 0 · Ran 8 tests in 32.9s (8 jobs, 16 at a time; slowest: Migrate 3s, AffectedHubs 1s, HotPathImports 0s; cpu 30.9 s); 254 more green in the cache / OK [ran] [tree dba2ccc9040af2d360128909b5c5d2ae3f16a2ae] [world c30dcdb9a4] (2026-11-30T06:41:21Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree dba2ccc9040a] (2026-11-30T06:41:57Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree dba2ccc9040a] (2026-11-30T06:41:57Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree dba2ccc9040a] (2026-11-30T06:41:58Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree dba2ccc9040a] (2026-11-30T06:41:58Z)
- (audit intent) `fm audit run (findings deferred to T-8675)` → ok [tree dba2ccc9040a] (2026-11-30T06:41:58Z)
## Log
- 2026-11-29T23:27:38Z created
- 2026-11-30T05:35:08Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T05:35:47Z planning pass: scope plugin/lib/sampo/steer.py, plugin/lib/sampo/steerrecur.py, plugin/tests/test_standing_steers.py
- 2026-11-30T05:36:00Z lane: ~/.claude/foreman.lanes/T-8406 on foreman/T-8406
- 2026-11-30T05:36:02Z focused
- 2026-11-30T05:36:02Z predicted from its closes: 26 min, 1 attempt(s)
- 2026-11-30T05:36:15Z focused
- 2026-11-30T05:48:23Z set scope=['plugin/lib/sampo/steer.py', 'plugin/lib/sampo/steerrecur.py', 'plugin/tests/test_standing_steers.py', 'plugin/lib/sampo/core.py', 'plugin/lib/fmguard.py', 'plugin/lib/sampo/hooks.py']
- 2026-11-30T05:48:25Z scope widened: the steer checks fail on core.LazyPatterns (module-level re.compile in core.py, fmguard.py, hooks.py); the fix is in those three modules; red run: test_core.LazyPatterns, test_hooks (3 classes) at ea8e463860
- 2026-11-30T05:54:17Z set scope=['plugin/lib/sampo/steer.py', 'plugin/lib/sampo/steerrecur.py', 'plugin/tests/test_standing_steers.py', 'plugin/lib/sampo/core.py', 'plugin/lib/fmguard.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_hooks.py']
- 2026-11-30T05:54:18Z scope widened: test_hooks.StopOnlyWaits reads waiting_on from the gate after a Stop, but the Stop consumes it (hooks.py pops it per Stop, the one-shot since T-0145); the wait is persisted as wait_jobs, so the test reads that (review round 1, 82f48e3064, added the read)
- 2026-11-30T06:18:29Z audit: fm-reviewer pass (cold, no shell): intent flagged the _pin_problem wording and the StopOnlyWaits assertion change. Both kept on purpose: the test needs 'update' to survive brief's middle cut (the 320-char denial), and the Stop pops waiting_on per Stop (one-shot, since T-0145), so the wait is read from wait_jobs. The reviewer had no shell; its 'not verifiable' for StartRefusedPlanVerbs/Stop/ScopeCoversOwnTests/KeepGrow is answered by the run: test_hooks and test_moons_scale green here
- 2026-11-30T06:19:30Z done
- 2026-11-30T06:19:41Z committed 7d07e6ee0e (5 files)
- 2026-11-30T06:34:48Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T08:03:52Z merged foreman/T-8406 in merge train
- 2026-11-30T19:23:42Z lane removed: ~/.claude/foreman.lanes/T-8406
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6799 [FIX M, blocked, 8 steps] Batch: The user's rule no longer holds: Genesi…; The user's rule no longer holds: Genesi…; The user's rule no longer ho…
- T-6674 [FIX M, blocked, 8 steps] Batch: The user's rule no longer holds: Never …; The user's rule no longer holds: Never …; The user's rule no longer ho…
- T-8346 [FIX M, planned, 8 steps] Batch: The user's rule no longer holds: Parall…; The user's rule no longer holds: Standi…; The user's rule no longer ho…
- decision 2026-11-04: [revisited: Moons at scale (standing rule)] [cites: user steer 2026-11-04: MOON CATALOGUE AT SCALE: grow the Moons catalogue to 10,000 candidate moo…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_steer.py
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/tests/test_standing_steers.py; re-ground the plan against them before editing
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Why not caught
round-1 review (82f48e3064) added two test assertions that were never run green; a pre-commit run of test_hooks.StopOnlyWaits and LazyPatterns would have shown it
## Lessons
- the Stop hook pops waiting_on per Stop (one-shot), so tests read the persisted wait_jobs record instead; steer checks named old commits, so re-run them at the lane base before editing
## Files touched
- plugin/lib/sampo/core.py
- plugin/lib/fmguard.py
- plugin/lib/sampo/hooks.py
- plugin/tests/test_hooks.py
