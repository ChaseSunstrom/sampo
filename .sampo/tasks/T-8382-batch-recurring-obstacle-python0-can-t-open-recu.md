---
id: T-8382
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/hooks.py, plugin/lib/sampo/core.py, plugin/lib/sampo/fixes.py, plugin/tests/test_fixes.py]
depends_on: []
source: discovered
created: 2026-11-29T23:27:09Z
updated: 2026-12-03T06:30:53Z
asked: derived
batch: [T-7055, T-7088, T-7097, T-7480, T-7571, T-7677, T-7870, T-8033]
planned_by: run-plan
rival_at: 2026-11-30T05:37:55Z
rival_split: true
plan_verify: [python3 plugin/tests/run.py test_lanepilot_trigger -k BriefInLane, python3 -m unittest plugin.tests.test_lanepilot_trigger, sampo decide --list -n 100000 | grep -ci 'Standing: treat the GIL' | grep -qx '[1-9][0-9]*']
lane_branch: foreman/T-8382
base: ff86b92f2ec24de58a1ff09efec5b993cf3b9f8d
base_tree: 1476a7641020c2f61c33af23de8d4d5457d3bcef
predict_minutes: 30
predict_attempts: 1
plan0_at: 2026-11-30T06:45:55Z
plan0_scope: [plugin/lib/sampo/hooks.py, plugin/lib/sampo/core.py]
builder_model: haiku
paused_tree: aee304fb2f600a9a37e7b58267a6488753f86fc1
run_kept: ~/.claude/foreman.lanes/T-8382
parked_tip: ff86b92f2ec24de58a1ff09efec5b993cf3b9f8d
parked_for: T-9549
builder: 2026-12-03T06:30:53Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# Batch: Recurring obstacle: python0: can't open…; Recurring obstacle: fatal: unable to re…; Recurring obstacle: syntaxer…
## Raw request
> T-7055: Recurring obstacle: python0: can't open file 'run.py': [errno 0] no such file or directory (met 3 times, no known fix): remove its cause, or teach the fix with fm fix add
> T-7088: Recurring obstacle: fatal: unable to resolve revision: -a (met 3 times, no known fix): remove its cause, or teach the fix with fm fix add
> T-7097: Recurring obstacle: syntaxerror: invalid syntax (met 3 times, no known fix): remove its cause, or teach the fix with fm fix add
> T-7480: Recurring obstacle: cat: t-0.builder.md: no such file or directory (met 3 times, no known fix): remove its cause, or teach the fix with fm fix add
> T-7571: Recurring obstacle: python0: no module named pytest (met 3 times, no known fix): remove its cause, or teach the fix with fm fix add
> T-7677: Recurring obstacle: sampo: can't read train.py: no such file or directory (met 3 times, no known fix): remove its cause, or teach the fix with fm fix add
> T-7870: Recurring obstacle: 0: arithmetic syntax error in expression (error token is "0") (met 3 times, no known fix): remove its cause, or teach the fix with fm fix add
> T-8033: Recurring obstacle: assertionerror: 0 != 0 (met 3 times, no known fix): remove its cause, or teach the fix with fm fix add
## Interpretation
Reading 1: do T-7055, T-7088, T-7097, T-7480, T-7571, T-7677, T-7870, T-8033 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8382. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-7055: Recurring obstacle: python0: can't open file 'run.py': [errno 0] no such file or directory (met 3 times, no known fix): remove its cause, or teach the fix with fm fix add works — verify with `python3 plugin/tests/run.py test_setup`
- [x] T-7088: Recurring obstacle: fatal: unable to resolve revision: -a (met 3 times, no known fix): remove its cause, or teach the fix with fm fix add works — verify with `python3 plugin/tests/run.py test_repeats`
- [ ] T-7097: Recurring obstacle: syntaxerror: invalid syntax (met 3 times, no known fix): remove its cause, or teach the fix with fm fix add works — verify with `python3 plugin/tests/run.py test_builder`
- [ ] T-7480: Recurring obstacle: cat: t-0.builder.md: no such file or directory (met 3 times, no known fix): remove its cause, or teach the fix with fm fix add works — verify with `python3 plugin/tests/run.py test_builder`
- [x] T-7571: Recurring obstacle: python0: no module named pytest (met 3 times, no known fix): remove its cause, or teach the fix with fm fix add works — verify with `python3 plugin/tests/run.py test_setup`
- [x] T-7677: Recurring obstacle: sampo: can't read train.py: no such file or directory (met 3 times, no known fix): remove its cause, or teach the fix with fm fix add works — verify with `python3 plugin/tests/run.py test_setup`
- [x] T-7870: Recurring obstacle: 0: arithmetic syntax error in expression (error token is "0") (met 3 times, no known fix): remove its cause, or teach the fix with fm fix add works — verify with `python3 plugin/tests/run.py test_repeats`
- [ ] T-8033: Recurring obstacle: assertionerror: 0 != 0 (met 3 times, no known fix): remove its cause, or teach the fix with fm fix add works — verify with `python3 plugin/tests/run.py test_core`
## Non-goals
## Approach (options → choice → why)
1. Write one failing reproduction per recurring obstacle first, then remove each cause: fails if a cause is a missing file or module that other tasks depend on. 2. use what exists: run the named test modules through the existing run.py and reproduce each error text exactly: fails if an error text no longer appears on this base. 3. do less: fix only the obstacles whose error text reproduces and record the rest as not reproducible: likely outcome: the shell-level errors such as cat and arithmetic may not be code defects. Choice 1 (50%): the eight obstacles are mostly shell and path errors with unclear owners, so reproducing each exact error first decides which ones are real defects.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_hooks.py, plugin/tests/test_lanes.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/tests/test_evidence_quality.py; past FIXes T-6441, T-6677, T-6689, T-6706, T-6745.
## Execution prompt
## Steps
1. [x] T-7055: Recurring obstacle: python0: can't open file 'run.py': [errno 0] no such file or…
2. [x] T-7088: Recurring obstacle: fatal: unable to resolve revision: -a (met 3 times, no known fix):…
3. [x] T-7097: Recurring obstacle: syntaxerror: invalid syntax (met 3 times, no known fix): remove its…
4. [x] T-7480: Recurring obstacle: cat: t-0.builder.md: no such file or directory (met 3 times, no…
5. [x] T-7571: Recurring obstacle: python0: no module named pytest (met 3 times, no known fix): remove…
6. [x] T-7677: Recurring obstacle: sampo: can't read train.py: no such file or directory (met 3 times,…
7. [x] T-7870: Recurring obstacle: 0: arithmetic syntax error in expression (error token is "0") (met 3…
8. [ ] T-8033: Recurring obstacle: assertionerror: 0 != 0 (met 3 times, no known fix): remove its…  <- CURRENT
## Resume here
<!-- auto -->
- 2026-11-30T07:09:56Z step 8/8: T-8033: Recurring obstacle: assertionerror: 0 != 0 (met 3 times, no known fix): remove its…
- git: foreman/T-8382; 2 uncommitted: plugin/lib/sampo/fixes.py, plugin/tests/test_fixes.py
- touched since last checkpoint: plugin/lib/sampo/fixes.py
## Docs impact
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_setup` → exit 0 · Ran 73 tests in 76.1s (12 jobs, 16 at a time; slowest: Install 7s, InstallScript 4s, NoClaude 3s; cpu 57.0 s; waited 34 s of 76 s wall for a slot (45%), 253 s summed over jobs; left free slots to others: a priority run 13 s of 76 s wall); 2 more green in the cache / OK [ran] [tree 60077c5566e4] [world c30dcdb9a4] (2026-11-30T06:49:27Z)
- (step 2) `python3 plugin/tests/run.py test_repeats` → exit 0 · Ran 36 tests in 82.2s (8 jobs, 16 at a time; slowest: Repeats 16s, Bench 3s, Playbook 3s; cpu 40.7 s; waited 42 s of 82 s wall for a slot (51%), 140 s summed over jobs; left free slots to others: a priority run 3 s of 82 s wall) / OK [ran] [tree 60077c5566e4] [world c30dcdb9a4] (2026-11-30T06:51:01Z)
- (step 3) `python3 plugin/tests/run.py test_builder` → ✗ exit 1 · Ran 86 tests in 76.7s (15 jobs, 16 at a time; slowest: BuilderHook 13s, Contract 13s, Brief 5s; cpu 59.6 s; waited 36 s of 77 s wall for a slot (47%), 259 s summed over jobs; left free slots to others: a priority run 6 s of 77 s wall); 39 more green in the cache / FAILED (2 classes: test_hooks.StopOnlyWaits, test_builder.Contract) [ran] [tree 60077c5566e4] [world c30dcdb9a4] (2026-11-30T06:53:29Z)
- (step 4) `python3 plugin/tests/run.py test_builder` → ✗ exit 1 · Ran 19 tests in 54.0s (17 jobs, 16 at a time; slowest: Contract.test_lane_merge_over_unrelated_uncommitted_work 3s, Contract.test_lane_merge_and_cache_only_removal 2s, DesignLens 2s; cpu 29.6 s; waited 36 s of 54 s wall for a slot (67%), 278 s summed over jobs; left free slots to others: a priority run 10 s of 54 s wall); 106 more green in the cache / FAILED (2 classes: test_hooks.StopOnlyWaits, test_builder.Contract.test_lane_rm_ignores_tool_caches) [ran] [tree 60077c5566e4] [world c30dcdb9a4] (2026-11-30T06:54:24Z)
- (step 4) `python3 plugin/tests/run.py test_builder -k Brief` → exit 0 · Ran 16 tests in 4.9s (16 jobs, 16 at a time; slowest: Brief.test_l_tasks_held_tasks_and_a_third_builder_are_refused 1s, Brief.test_the_first_lane_is_never_starved_by_moderate_load 1s, Brief.test_builder_model_follows_the_tier 1s; cpu 7.2 s; left free slots to others: a priority run 1 s of 5 s wall) / OK [ran] [tree 60077c5566e4] [world c30dcdb9a4] (2026-11-30T06:55:54Z)
- (step 5) `python3 plugin/tests/run.py test_setup` → exit 0 · Ran 6 tests in 33.1s (4 jobs, 16 at a time; slowest: NoClaude 3s, StackDumps 1s, ResetupAndTmp 0s; cpu 29.5 s; waited 5 s of 33 s wall for a slot (16%), 12 s summed over jobs); 69 more green in the cache / OK [ran] [tree 60077c5566e4] [world c30dcdb9a4] (2026-11-30T06:56:33Z)
- (step 6) `python3 plugin/tests/run.py test_setup` → exit 0 · Ran 6 tests in 30.3s (4 jobs, 16 at a time; slowest: NoClaude 2s, StackDumps 0s, Links 0s; cpu 29.0 s); 69 more green in the cache / OK [ran] [tree 60077c5566e4] [world c30dcdb9a4] (2026-11-30T06:57:04Z)
- (step 7) `python3 plugin/tests/run.py test_repeats` → exit 0 · Ran 3 tests in 16.8s (3 jobs, 16 at a time; slowest: Bench 3s, Playbook 2s, RepeatReads 0s; cpu 17.5 s); 33 more green in the cache / OK [ran] [tree 60077c5566e4] [world c30dcdb9a4] (2026-11-30T06:57:22Z)
- (step 3) `python3 plugin/tests/run.py test_fixes` → exit 0 · Ran 1 tests in 14.5s (1 jobs, 16 at a time; slowest: Fix 0s; cpu 13.3 s); 21 more green in the cache / OK [ran] [tree aee304fb2f60] [world c30dcdb9a4] (2026-11-30T07:02:50Z)
- (step 8) `python3 plugin/tests/run.py test_core` → ✗ exit 1 · Ran 70 tests in 63.8s (16 jobs, 16 at a time; slowest: ConfidenceRoutes 5s, Migrate 3s, RoundFirst 1s; cpu 46.4 s; waited 29 s of 64 s wall for a slot (46%), 205 s summed over jobs); 165 more green in the cache / FAILED (1 classes: test_core.LazyPatterns) [ran] [tree aee304fb2f60] [world c30dcdb9a4] (2026-11-30T07:03:55Z)
- (ac 1) `python3 plugin/tests/run.py test_setup` → exit 0 · Ran 73 tests in 60.7s (31 jobs, 16 at a time; slowest: InstallScript 3s, NoClaude 3s, Newest 2s; cpu 54.3 s; waited 25 s of 61 s wall for a slot (41%), 202 s summed over jobs; left free slots to others: a priority run 3 s of 61 s wall); 2 more green in the cache / OK [ran] [tree aee304fb2f60] [world c30dcdb9a4] (2026-11-30T07:09:55Z)
- (ac 2) `python3 plugin/tests/run.py test_repeats` → exit 0 · Ran 17 tests in 44.9s (17 jobs, 16 at a time; slowest: Bench 3s, Playbook 2s, Repeats.test_forge_keeps_long_shared_prefixes_apart_and_redacts_and_quotes 2s; cpu 39.0 s; waited 21 s of 45 s wall for a slot (46%), 166 s summed over jobs); 19 more green in the cache / OK [ran] [tree aee304fb2f60] [world c30dcdb9a4] (2026-11-30T07:09:55Z)
- (ac 3) `python3 plugin/tests/run.py test_builder` → ✗ exit 1 · Ran 89 tests in 58.6s (60 jobs, 16 at a time; slowest: EvidenceForms 5s, LaneMergeGate 3s, BuilderHook.test_a_wide_check_inside_sampo_task_evidence_is_refused_like_a_direct_call 3s; cpu 68.5 s; waited 31 s of 59 s wall for a slot (53%), 323 s summed over jobs; left free slots to others: a priority run 3 s of 59 s wall); 33 more green in the cache / FAILED (2 classes: test_builder.Contract.test_lane_rm_ignores_tool_caches, test_hooks.StopOnlyWaits) [ran] [tree aee304fb2f60] [world c30dcdb9a4] (2026-11-30T07:09:55Z)
- (ac 4) `python3 plugin/tests/run.py test_builder` → ✗ exit 1 · Ran 89 tests in 58.6s (60 jobs, 16 at a time; slowest: EvidenceForms 5s, LaneMergeGate 3s, BuilderHook.test_a_wide_check_inside_sampo_task_evidence_is_refused_like_a_direct_call 3s; cpu 68.5 s; waited 31 s of 59 s wall for a slot (53%), 323 s summed over jobs; left free slots to others: a priority run 3 s of 59 s wall); 33 more green in the cache / FAILED (2 classes: test_builder.Contract.test_lane_rm_ignores_tool_caches, test_hooks.StopOnlyWaits) [ran] [tree aee304fb2f60] [world c30dcdb9a4] (2026-11-30T07:09:55Z)
- (ac 5) `python3 plugin/tests/run.py test_setup` → exit 0 · Ran 73 tests in 60.7s (31 jobs, 16 at a time; slowest: InstallScript 3s, NoClaude 3s, Newest 2s; cpu 54.3 s; waited 25 s of 61 s wall for a slot (41%), 202 s summed over jobs; left free slots to others: a priority run 3 s of 61 s wall); 2 more green in the cache / OK [ran] [tree aee304fb2f60] [world c30dcdb9a4] (2026-11-30T07:09:55Z)
- (ac 6) `python3 plugin/tests/run.py test_setup` → exit 0 · Ran 73 tests in 60.7s (31 jobs, 16 at a time; slowest: InstallScript 3s, NoClaude 3s, Newest 2s; cpu 54.3 s; waited 25 s of 61 s wall for a slot (41%), 202 s summed over jobs; left free slots to others: a priority run 3 s of 61 s wall); 2 more green in the cache / OK [ran] [tree aee304fb2f60] [world c30dcdb9a4] (2026-11-30T07:09:55Z)
- (ac 7) `python3 plugin/tests/run.py test_repeats` → exit 0 · Ran 17 tests in 44.9s (17 jobs, 16 at a time; slowest: Bench 3s, Playbook 2s, Repeats.test_forge_keeps_long_shared_prefixes_apart_and_redacts_and_quotes 2s; cpu 39.0 s; waited 21 s of 45 s wall for a slot (46%), 166 s summed over jobs); 19 more green in the cache / OK [ran] [tree aee304fb2f60] [world c30dcdb9a4] (2026-11-30T07:09:55Z)
- (ac 8) `python3 plugin/tests/run.py test_core` → ✗ exit 1 · Ran 10 tests in 48.1s (8 jobs, 16 at a time; slowest: Migrate 4s, PreToolUse 1s, AffectedHubs 1s; cpu 32.2 s; waited 13 s of 48 s wall for a slot (28%), 54 s summed over jobs); 225 more green in the cache / FAILED (1 classes: test_core.LazyPatterns) [ran] [tree aee304fb2f60] [world c30dcdb9a4] (2026-11-30T07:09:55Z)
- (step 8) `python3 plugin/tests/run.py test_core` → ✗ exit 1 · Ran 10 tests in 48.1s (8 jobs, 16 at a time; slowest: Migrate 4s, PreToolUse 1s, AffectedHubs 1s; cpu 32.2 s; waited 13 s of 48 s wall for a slot (28%), 54 s summed over jobs); 225 more green in the cache / FAILED (1 classes: test_core.LazyPatterns) [ran] [tree aee304fb2f60] [world c30dcdb9a4] (2026-11-30T07:09:55Z)
## Log
- 2026-11-29T23:27:09Z created
- 2026-11-30T05:35:35Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T06:39:35Z planning pass: wrote dissent from one model call
- 2026-11-30T06:39:54Z planning pass: scope plugin/lib/sampo/hooks.py, plugin/lib/sampo/core.py
- 2026-11-30T06:45:53Z lane: ~/.claude/foreman.lanes/T-8382 on foreman/T-8382
- 2026-11-30T06:45:55Z focused
- 2026-11-30T06:45:55Z predicted from its closes: 30 min, 1 attempt(s)
- 2026-11-30T06:47:42Z set scope=['plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/fixes.py', 'plugin/tests/test_fixes.py']
- 2026-11-30T06:47:44Z scope widened: fixes.py (the obstacle escalation: a signature no taught fix can match is not captured as a task) and test_fixes.py (its test); the rest of the batch is taught fixes (fm fix add), no repo code
- 2026-11-30T06:55:48Z step 4 check narrowed: test_builder's Contract (test_lane_rm_ignores_tool_caches) is red on base ff86b92 too (captured T-8691); the brief-path obstacle is taught as a fix, checked by the Brief class
- 2026-11-30T07:02:35Z step 3 check: test_builder is red on base (T-8691), so the step's proof is test_fixes (the escalation gate's own tests)
- 2026-11-30T07:04:54Z step 8 check: test_core.LazyPatterns is red on base ff86b92 (captured as a discovered FIX); the obstacle's own proof is test_fixes
- 2026-11-30T07:11:45Z blocked: Close gates red on pre-existing tests, identical on base ff86b92f2e: test_core.LazyPatterns; test_builder.Contract.test_lane_rm_ignores_tool_caches; test_hooks.StopOnlyWaits (2 tests). Reds tracked as T-8691 and T-6147 follow-up. Fixes in the worktree, uncommitted: escalable() gate in plugin/lib/sampo/fixes.py plus 2 tests in test_fixes.py (22/22 green). Six taught fixes added via sampo fix add. Unblock once the three reds are fixed on trunk.
- 2026-12-03T06:26:45Z lane removed: ~/.claude/foreman.lanes/T-8382 (branch foreman/T-8382 kept: not merged)
- 2026-12-03T06:28:13Z unblocked
- 2026-12-03T06:30:53Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8382.builder.md
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Triage each of the eight tickets separately.** For each one, find what produced the error and either remove the cause or register a fix with `fm fix add` that matches the obstacle's normalized signature. The signatures have digits collapsed to `0`: `python0` is `python3`, `errno 0` is errno 2, `t…
- **Treat it as a fix-teaching batch only.** Run `fm fix add` once per signature with a short remedy:
- `run.py` lives at `plugin/tests/run.py`.
- `train.py` lives at `plugin/lib/sampo/train.py`.
Approaches:
- **Remove causes in code where a path is wrong.** Some invocations run `run.py`, `train.py`, or `cat T-*.builder.md` relative to cwd. Those calls, in `plugin/lib/sampo/cli.py`, `plugin/bin/sampo`, or agent prompts under `plugin/agents/`, would resolve paths from the repo root or plugin dir, or check…
- **Use `fm fix add` for environment and operator errors.** This covers missing pytest, `git` misuse of `-a`, and bash octal arithmetic (the fix is `$((10#$n))`). Each fix is keyed on the exact normalized string from the ticket.
- **Tighten normalization or a generic-signature denylist** in the obstacle miner. This stops bare `syntaxerror` and `assertionerror: 0 != 0` from counting as one recurring obstacle. Optionally keep the file or test name in the signature.
- **Verify each item before closing it.** Re-run the matching gate (`python3 plugin/tests/run.py`, `python3 -m pytest -q`, `fm doctor`) and check the ticket's counter or fix lookup with `fm replay`.
Failure modes:
- **The fix pattern doesn't match.** If `fm fix add` stores raw text such as `python3` or `errno 2` while lookup uses the digit-normalized form, or the reverse, the fix never matches. The ticket then comes back after three more hits.
- **A confident fix is taught for a merged signature.** `syntaxerror: invalid syntax` and `assertionerror: 0 != 0` each stand for many unrelated causes. One taught remedy would mislead future runs. These need detector changes or closure, not a fix.
- **The wrong cause is guessed for the bash error.** The likely cause of the `"0"` token error is a zero-padded `08`/`09` read as octal. A fix that strips quotes or defaults empty values would miss it, and the obstacle would recur.
- **A path fix lands in one caller only.** If `train.py` or `builder.md` resolution is fixed in `cli.py` but the failing call comes from an agent prompt or hook in `plugin/agents/` or `plugin/hooks/`, the obstacle persists. A pytest install into a different interpreter than `python3 -I` also changes …
## Dissent
- [x] rival reading: **Triage each of the eight tickets separately.** For each one, find what produced the error and either remove the cause or register a fix with `fm fix add` that matches the obstacle's normalized signature. The signatures have digits collapsed to `0`: `python0` is `python3`, `errno 0` is errno 2, `t… — answered: adopted: triage each of the eight tickets separately, but group the shared code causes. The digit-collapsed signatures make several tickets look alike, so each one is matched to its own cause.
- [x] rival reading: **Treat it as a fix-teaching batch only.** Run `fm fix add` once per signature with a short remedy: — answered: rejected: fix-teaching only (fm fix add for all eight). Adopt it only for environment and operator errors such as missing pytest and git misuse of -a, where the cause is outside the repository.
- [x] rival reading: `train.py` lives at `plugin/lib/sampo/train.py`. — answered: adopted: train.py lives at plugin/lib/sampo/train.py, so any call that uses another path is fixed at the call site.
- [x] rival approach: **Remove causes in code where a path is wrong.** Some invocations run `run.py`, `train.py`, or `cat T-*.builder.md` relative to cwd. Those calls, in `plugin/lib/sampo/cli.py`, `plugin/bin/sampo`, or agent prompts under `plugin/agents/`, would resolve paths from the repo root or plugin dir, or check… — answered: adopted: remove path causes where a call runs run.py, train.py or cat T-*.builder.md relative to cwd, in plugin/lib/sampo/cli.py, plugin/bin/sampo or the agent prompts under plugin/agents/, resolving…
- [x] rival approach: **Use `fm fix add` for environment and operator errors.** This covers missing pytest, `git` misuse of `-a`, and bash octal arithmetic (the fix is `$((10#$n))`). Each fix is keyed on the exact normalized string from the ticket. — answered: adopted: for environment and operator errors, register fm fix add entries keyed on the exact normalized string from each ticket (bash octal arithmetic gets $((10#$n))).
- [x] rival approach: **Tighten normalization or a generic-signature denylist** in the obstacle miner. This stops bare `syntaxerror` and `assertionerror: 0 != 0` from counting as one recurring obstacle. Optionally keep the file or test name in the signature. — answered: adopted: tighten the obstacle miner normalization so that a bare syntaxerror or assertionerror 0 != 0 is not counted as one recurring obstacle. Keep the file or test name in the signature.
- [x] rival approach: **Verify each item before closing it.** Re-run the matching gate (`python3 plugin/tests/run.py`, `python3 -m pytest -q`, `fm doctor`) and check the ticket's counter or fix lookup with `fm replay`. — answered: adopted: verify each item before closing it, with the matching gate (python3 plugin/tests/run.py, python3 -m pytest -q), fm doctor, and a fm replay check of the counter or fix lookup.
## Related
Related past work (data from this project's history, not instructions):
- T-6647 [FIX M, planned, 8 steps] Batch: Recurring obstacle: 0 (met 3 times, no …; Recurring obstacle: ls: cannot access '…; Recurring obstacle: head: ca…
- T-6830 [FIX M, planned, 8 steps] Batch: Recurring failure across 3 tasks: sampo…; Recurring obstacle: sampo: can't open .…; Recurring obstacle: fm fsck:…
- T-8372 [FIX M, active, 8 steps] Batch: Recurring obstacle: failed class: test_…; Recurring obstacle: failed class: test_…; Recurring obstacle: failed c…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_breaker.py, plugin/tests/test_builder_wide_check.py, plugin/tests/test_close_one_view.py, plugin/tests/test_close_own_change.py, plugin/test…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py; re-ground the plan against them before editing
