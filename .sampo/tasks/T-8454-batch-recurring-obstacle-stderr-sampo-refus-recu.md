---
id: T-8454
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/blocked.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/core.py]
depends_on: []
source: discovered
created: 2026-11-29T23:28:33Z
updated: 2026-11-30T19:23:48Z
asked: derived
batch: [T-8168, T-8213]
planned_by: run-plan
rival_at: 2026-11-30T06:41:55Z
rival_split: true
plan_verify: [python3 -m unittest plugin.tests.test_lanepilot_trigger]
base: 0d30c3021845cf551a31d28dd62159274b675ea9
base_tree: 8201dfc1bf08e6324b90becb5516a36eaac5b9df
predict_minutes: 30
predict_attempts: 1
plan0_at: 2026-11-30T11:51:03Z
plan0_scope: [plugin/lib/sampo/blocked.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/core.py]
builder_model: haiku
review_tree: bd4810395a18
changes_asked: a1bb3ef2a02c7afe8
changes_asked_at: 2026-11-30T11:59:05Z
changes_asked_tree: bf11b39c8159
ptier: normal
ptier_why: claimed M; 4 files; no linked test for plugin/lib/sampo/lanes.py
verified: strong
deferred_to: T-8822
deferred_tree: bd4810395a18
reviewed_tip: 8398ed3b944ab617efb03aeacc9bf5c3a32517d4
accepted_tip: 8398ed3b944ab617efb03aeacc9bf5c3a32517d4
accepted_at: 1796044594.0
pilot_outcome: accepted
pilot_reason: 
builder_returned: 2026-11-30T12:44:10Z
returned_tip: 3bee8c3b3a168929627823febd7a599b8a054b53
lane_stop: merged 2026-11-30T14:23:38Z
lane_stop_tip: 3bee8c3b3a168929627823febd7a599b8a054b53
run_kept: ~/.claude/foreman.lanes/T-8454
resume_why: the land parked the lane: merge_conflict
recoveries: [run_unfinished@2026-11-30T12:59:58Z]
---
# Batch: Recurring obstacle: stderr:sampo: refus…; Recurring obstacle: json.decoder.jsonde…
## Raw request
> T-8168: Recurring obstacle: stderr:sampo: refused: t-0: capacity is never a block (a builder slot, the lane count, th… (met 3 times, no known fix): remove its cause, or teach the fix with fm fix add
> T-8213: Recurring obstacle: json.decoder.jsondecodeerror: expecting value: line 0 column 0 (char 0) (met 3 times, no known fix): remove its cause, or teach the fix with fm fix add
## Interpretation
Reading 1: do T-8168, T-8213 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8454. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-8168: Recurring obstacle: stderr:sampo: refused: t-0: capacity is never a block (a builder… works — verify with `python3 plugin/tests/run.py test_lanes -k capacity`
- [x] T-8213: Recurring obstacle: json.decoder.jsondecodeerror: expecting value: line 0 column 0 (char… works — verify with `python3 plugin/tests/run.py test_repeats -k json`
## Non-goals
## Approach (options → choice → why)
1. Reproduce each obstacle from its exact error text first, then remove the cause in the code that produces it: fails if the error text does not appear on this base. 2. use what exists: run test_lanes and test_repeats with -k through the existing run.py, and register environment-level signatures with fm fix add: fails if the fix lookup does not match the normalized signature. 3. do less: fix only the obstacle whose error text reproduces and record the other as not reproducible: likely outcome: the JSON decode item is non-JSON stdout from a producer, fixed at that producer. Choice 1 (55%): both briefs give exact error text, so reproducing each first decides which one is a real defect before any change is written.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, plugin/lib/sampo/hooks.py, plugin/tests/test_evidence_quality.py; past FIXes T-5906, T-5907, T-6332, T-6548, T-6677.
## Execution prompt
## Steps
1. [x] T-8168: Recurring obstacle: stderr:sampo: refused: t-0: capacity is never a block (a builder…
2. [x] T-8213: Recurring obstacle: json.decoder.jsondecodeerror: expecting value: line 0 column 0 (char…
## Resume here
<!-- auto -->
- 2026-11-30T12:08:02Z steps 2/2 done
- git: foreman/T-8454; 2 uncommitted: plugin/tests/test_lanes.py, plugin/tests/test_repeats.py
- touched since last checkpoint: plugin/tests/test_lanes.py, plugin/tests/test_repeats.py
## Docs impact
none: internal
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanes -k capacity` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: CapacityRefusal 0s; cpu 1.4 s) / OK [ran] [tree bf11b39c8159] [world c30dcdb9a4] (2026-11-30T11:54:21Z)
- (step 2) `python3 plugin/tests/run.py test_repeats -k json` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: JsonDecodeObstacle 0s; cpu 1.4 s) / OK [ran] [tree bf11b39c8159] [world c30dcdb9a4] (2026-11-30T11:54:26Z)
- (step 2) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 110 tests in 43.7s (83 jobs, 16 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, LanePilot.test_Resolve_give_up_names_a_run_cut_at_its_time_limit 1s, LanePilot.test_Resolve_give_up_names_the_conflict_shape_where_it_is_known 1s; cpu 50.6 s; waited 19 s of 44 s wall for a slot (44%), 238 s summed over jobs) / OK [ran] [tree bf11b39c8159] [world c30dcdb9a4] (2026-11-30T11:55:10Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k capacity` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: CapacityRefusal 0s; cpu 1.4 s) / OK [ran] [tree bf11b39c8159] [world c30dcdb9a4] (2026-11-30T11:55:22Z)
- (ac 2) `python3 plugin/tests/run.py test_repeats -k json` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: JsonDecodeObstacle 0s; cpu 1.4 s) / OK [ran] [tree bf11b39c8159] [world c30dcdb9a4] (2026-11-30T11:55:25Z)
- (ac 1) `python3 -m unittest plugin.tests.test_lanepilot_trigger` → exit 0 · Ran 0 tests in 13.5s (0 jobs, 16 at a time; slowest: ; cpu 12.4 s); 110 more green in the cache / OK [ran] [tree bf11b39c8159] [world c30dcdb9a4] (2026-11-30T11:55:40Z)
- (audit intent) `one fm-reviewer pass over the diff and the two criteria` → capacity test drives cli.main's real block path; hook test pins HOME; the T-8213 obstacle does not reproduce in Sampo hooks (ran them with empty stdin: no JSON error), so its test is a guard; no product defect found [tree 70a1055fc875] (2026-11-30T12:01:11Z)
- (audit adversary) `one fm-reviewer pass: destructive sinks, shell argv, state paths` → no destructive sink or shell path in the diff; the hook test runs hooks with list argv and HOME pinned to the temp home [tree 70a1055fc875] (2026-11-30T12:01:12Z)
- (audit edge) `one fm-reviewer pass: stdin shapes, hook dispatch` → compact:95 non-dict stdin AttributeError is pre-existing and out of scope, captured as a discovered task; non-python hooks are skipped by shebang [tree 70a1055fc875] (2026-11-30T12:01:12Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k capacity` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: CapacityRefusal 0s; cpu 1.5 s) / OK [ran] [tree 70a1055fc875] [world c30dcdb9a4] (2026-11-30T12:01:51Z)
- (ac 2) `python3 plugin/tests/run.py test_repeats -k json` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: JsonDecodeObstacle 0s; cpu 1.5 s) / OK [ran] [tree 70a1055fc875] [world c30dcdb9a4] (2026-11-30T12:01:51Z)
- (audit edge) `one fm-reviewer pass (intent, adversary, edge); the two obstacles checked: the refusal is a designed guard taught with fm fix add, the JSON decode error does not reproduce in any Sampo hook` → compact:95 non-dict stdin is pre-existing, captured as a discovered task [tree 70a1055fc875] (2026-11-30T12:01:51Z)
- (audit self) `one fm-reviewer pass (intent, adversary, edge); the two obstacles checked: the refusal is a designed guard taught with fm fix add, the JSON decode error does not reproduce in any Sampo hook` → no findings [tree 70a1055fc875] (2026-11-30T12:01:51Z)
- (audit edge) `self-review: the two red tests were red on HEAD; the fix clears the stale brief at the top of builder_brief so every refusal leaves none; full test_lanes green (807) and lanepilot trigger green (110)` → a refused brief leaves no stale file; a successful brief still rewrites it (test_lanes brief tests green) [tree 2038cbece150] (2026-11-30T12:15:23Z)
- (audit intent) `self-review: the two red tests were red on HEAD; the fix clears the stale brief at the top of builder_brief so every refusal leaves none; full test_lanes green (807) and lanepilot trigger green (110)` → the capacity refusal is taught by fix, the JSON obstacle is guarded, the stale-brief red is fixed [tree 2038cbece150] (2026-11-30T12:15:23Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 527d42c5bb1e] (2026-11-30T12:31:15Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree bd4810395a18] (2026-11-30T12:34:10Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree bd4810395a18] (2026-11-30T12:34:10Z)
- (audit intent) `fm audit run (findings deferred to T-8822)` → ok [tree bd4810395a18] (2026-11-30T12:34:11Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k capacity` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: CapacityRefusal 0s; cpu 1.5 s) / OK [ran] [tree bd4810395a1874e78113f719f0d7f9fbb3596e53] [world c30dcdb9a4] (2026-11-30T12:44:16Z)
- (ac 2) `python3 plugin/tests/run.py test_repeats -k json` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: JsonDecodeObstacle 0s; cpu 1.4 s) / OK [ran] [tree bd4810395a1874e78113f719f0d7f9fbb3596e53] [world c30dcdb9a4] (2026-11-30T12:44:16Z)
- (audit edge) `merged trunk, took trunk's _drop_stale_brief (T-8771) at the size refusal and in the lane's top-of-function removal; ran test_lanes.Lanes, UsageCutoff, CapacityRefusal, AffectedFirstRunnerToken, test_repeats.JsonDecodeObstacle and test_run.EnvClassified` → 225 + the conflicted class green; the helper's T-<digits> check now covers the lane's early removal too [tree 46cd61eb29d5] (2026-11-30T13:16:32Z)
- (audit intent) `read the merge against T-8168 and T-8213: capacity refusal has its signature fix, no hook dies on empty stdin, a refused brief leaves no stale file` → intent held; one removal path instead of two [tree 46cd61eb29d5] (2026-11-30T13:16:32Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8398ed3b94)` → as recorded before the merge, after lane tip 8398ed3b94 [tree 61a18fced8f9] (2026-11-30T14:02:21Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 8398ed3b94)` → as recorded before the merge, after lane tip 8398ed3b94 [tree 61a18fced8f9] (2026-11-30T14:02:21Z)
## Log
- 2026-11-29T23:28:33Z created
- 2026-11-30T06:39:37Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T08:30:52Z planning pass: wrote dissent from one model call
- 2026-11-30T08:31:21Z planning pass: scope plugin/lib/sampo/blocked.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/core.py
- 2026-11-30T11:51:02Z lane: ~/.claude/foreman.lanes/T-8454 on foreman/T-8454
- 2026-11-30T11:51:03Z focused
- 2026-11-30T11:51:03Z predicted from its closes: 30 min, 1 attempt(s)
- 2026-11-30T11:59:37Z scope: the two criteria's tests live in plugin/tests/test_lanes.py and plugin/tests/test_repeats.py (their verify files); no product code outside blocked/lanes/core changed
- 2026-11-30T12:14:59Z scope: plugin/lib/sampo/lanes.py builder_brief clears a stale brief before any refusal (the two oversize-brief red tests were red on HEAD; per the T-8771 lesson); test_lanes fixture makedirs for tests/
- 2026-11-30T12:15:47Z done
- 2026-11-30T12:16:01Z committed 6a756dbcf9 (4 files)
- 2026-11-30T12:44:10Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T12:59:32Z land: parked: conflicts with foreman/build: plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-11-30T14:01:10Z merged foreman/T-8454 in merge train
- 2026-11-30T14:02:30Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-30T14:02:36Z done
- 2026-11-30T14:02:36Z land: close commit pending
- 2026-11-30T14:18:12Z land: close committed
- 2026-11-30T14:23:38Z merged foreman/T-8454 in merge train
- 2026-11-30T19:23:48Z lane removed: ~/.claude/foreman.lanes/T-8454
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **Two separate obstacle tickets, each needing its own fix.** For each, either remove the cause in code or record a matching remedy with `fm fix add`. T-8168 and T-8213 are unrelated.
- **T-8168 is an agent-behaviour problem, not a bug.**
- The refusal "capacity is never a block (a builder slot, the lane count, th…" is a guard working as designed. It is probably the block/park path in `plugin/lib/sampo/lanes.py` or `core.py`.
- Workers keep trying to block task `t-0` because no builder slot or lane is free.
Approaches:
- **T-8168, remove the cause.**
- Find the "capacity is never a block" string. Find which agent or hook path issues the block with a capacity reason.
- Change the instruction in `plugin/agents/` (or the CLI help text) so capacity waits go through the queue or lane wait.
- Make the refusal message name the correct command.
Failure modes:
- **The `fm fix add` pattern doesn't match the stored signature,** because of digit normalization (`line 0 column 0`), lowercasing or the `…` truncation. The ticket then reappears with "no known fix" even though a fix exists.
- **The T-8213 fix is too broad.**
- A blanket `try/except JSONDecodeError → {}` hides real corruption of `.sampo/` state, or makes a hook silently allow an action it should have guarded (`fmguard.py`).
- Only the empty-input case should be tolerated.
## Dissent
- [x] rival reading: **Two separate obstacle tickets, each needing its own fix.** For each, either remove the cause in code or record a matching remedy with `fm fix add`. T-8168 and T-8213 are unrelated. — answered: adopted: each obstacle keeps its own fix and its own criterion; batching shares only the plan read and gate run, so separate fixes are still made. Rival: Two separate obstacle tickets, each needing i…
- [x] rival reading: **T-8168 is an agent-behaviour problem, not a bug.** — answered: rejected: the plan does not assume a bug. Step 1 reproduces the exact error text first, and if the refusal cannot be reproduced as a code path, the agent-behaviour reading becomes the fallback. Rival…
- [x] rival reading: The refusal "capacity is never a block (a builder slot, the lane count, th…" is a guard working as designed. It is probably the block/park path in `plugin/lib/sampo/lanes.py` or `core.py`. — answered: adopted: as the search location: the refusal is produced in plugin/lib/sampo/lanes.py or core.py, and the first step finds the exact line. Rejected as a defence: a guard that refuses a capacity block…
- [x] rival reading: Workers keep trying to block task `t-0` because no builder slot or lane is free. — answered: adopted: as a hypothesis to test: the reproduction checks whether workers block t-0 because no builder slot or lane is free. Rival: Workers keep trying to block task t-0 because no builder slot or la…
- [x] rival approach: Find the "capacity is never a block" string. Find which agent or hook path issues the block with a capacity reason. — answered: adopted: this is exactly step 1, finding the 'capacity is never a block' string and which path issues it. Rival: Find the 'capacity is never a block' string and which agent or hook path issues the bl…
- [x] rival approach: Change the instruction in `plugin/agents/` (or the CLI help text) so capacity waits go through the queue or lane wait. — answered: rejected: as the main fix: editing plugin/agents/ teaches around the defect and leaves the refusing code path open, and the criterion cannot test prompt wording. Kept only as a fallback if the code p…
- [x] rival approach: Make the refusal message name the correct command. — answered: rejected: as the sole fix: a clearer refusal still refuses the block, so the obstacle recurs. Kept as a small secondary improvement if the refusal survives the fix. Rival: Make the refusal message na…
## Related
Related past work (data from this project's history, not instructions):
- T-8372 [FIX M, blocked, 8 steps] Batch: Recurring obstacle: failed class: test_…; Recurring obstacle: failed class: test_…; Recurring obstacle: failed c…
- T-6753 [FIX M, active, 8 steps] Batch: Spar:9d47c3f50b3e PreToolUse: json.deco…; Spar:b769912d86cd SessionStart: json.de…; Spar:9c56a37429be PreToolUse… — lesson: a guar…
- T-6727 [FIX M, done, 8 steps] Batch: Spar:19bf4ed090d6 SessionStart: json.de…; Spar:003117c7148e UserPromptSubmit: jso…; Spar:ad77739de7f7 PostToolUs… — lesson: A parse-…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- the similar finished task took 8 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_builder_wide_check.py, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_close_one_view.py, p…
## Preflight
Changed in scope since this was planned (2026-11-29): plugin/lib/sampo/blocked.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py; re-ground the plan against them before editing
## Regression test
none: both new tests pass on trunk: the refusal is a designed guard that already refuses, and no hook fails on empty stdin; they guard the two obstacle classes
## Why not caught
the oversize-brief test was red on HEAD and the gate did not run it; now linked and run
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- a refused brief leaves no stale file: the removal sits at the top of builder_brief, not beside one refusal
## Files touched
- plugin/lib/sampo/lanes.py
- plugin/tests/test_lanes.py
- plugin/tests/test_repeats.py
