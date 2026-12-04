---
id: T-4821
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-16T17:14:17Z
updated: 2026-11-16T23:16:32Z
builder_model: haiku
base: 78ac8292f94f34b850fd5579a70b2402708af5b8
base_tree: dd6838088069e1587f4dea4d09bceaea14f1f1b8
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-11-16T21:13:29Z
plan0_scope: []
builder_returned: 2026-11-16T21:58:01Z
lane_stop: merged 2026-11-16T23:07:33Z
verified: strong
lane_verified: dc240380fe7da4ddd10b2d39882c7ba9a92809c9
---
# FIX: the one-way door gate (doors.gate/classify on fm focus) marked a FIX step as a…
## Raw request
> FIX: the one-way door gate (doors.gate/classify on fm focus) marked a FIX step as a one-way step on untracked data because its prose named a test called ...apply_removes_it and mentioned the path /proc as a platform fact; the builder's focus was refused and the lane launch wasted (T-4820). The classifier must tell a path the step acts on from a path the step talks about (a model read, not words), and lane brief must run the same check focus runs so the refusal comes before the launch
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a step whose prose names a path or a test only as a fact (a platform path such as /proc, a test called ..._removes_it) is two-way, while a step that removes an untracked path is still one-way — verify with `python3 plugin/tests/run.py test_plan_gate_reads`
- [x] sampo lane brief refuses with the door message focus would give, before a builder is launched — verify with `python3 plugin/tests/run.py test_lanes -k door`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] Failing tests: T-4820's step prose marked one-way; lane brief writing a brief whose focus the door gate refuses
2. [x] Tell a path the step acts on from one it talks about, and run the door gate in lane brief
## Resume here
<!-- auto -->
- 2026-11-16T21:47:07Z step 1/2: Failing tests: T-4820's step prose marked one-way; lane brief writing a brief whose focus the door gate refuses
- git: worktree-agent-a1f76a56ef2f0debb; 0 uncommitted
- touched since last checkpoint: plugin/tests/test_lanes.py, plugin/lib/sampo/doors.py, plugin/lib/sampo/core.py, plugin/lib/sampo/lanes.py, plugin/tests/test_plan_gate_reads.py
## Docs impact
none: the docstrings in doors.py carry the change.
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_plan_gate_reads` → exit 0 · Ran 0 tests in 3.2s (0 jobs, 8 at a time; slowest: ; cpu 2.9 s); 17 more green in the cache / OK [ran] [tree d283a79f2776] [world c30dcdb9a4] (2026-11-16T21:13:36Z)
- (step 1) `python3 plugin/tests/run.py test_plan_gate_reads` → exit 0 · Ran 0 tests in 3.2s (0 jobs, 8 at a time; slowest: ; cpu 2.9 s); 17 more green in the cache / OK [ran] [tree d283a79f2776] [world c30dcdb9a4] (2026-11-16T21:13:36Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k door` → ✗ exit 1 · run.py: no test matches test_lanes with -k door [ran] [tree d283a79f2776] [world c30dcdb9a4] (2026-11-16T21:13:37Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_plan_gate_reads -k DoorReads` → ✗ exit 1 · Ran 2 tests in 1.8s (1 jobs, 8 at a time; slowest: DoorReadsWhatTheStepActsOn 1s; cpu 0.9 s) / FAILED (1 classes: test_plan_gate_reads.DoorReadsWhatTheStepActsOn) [ran] [tree f34641748bca] [world c30dcdb9a4] (2026-11-16T21:16:24Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_lanes -k door` → ✗ exit 1 · Ran 1 tests in 1.9s (1 jobs, 8 at a time; slowest: Lanes 0s; cpu 0.9 s) / FAILED (1 classes: test_lanes.Lanes) [ran] [tree f34641748bca] [world c30dcdb9a4] (2026-11-16T21:16:29Z)
- (step 2) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_plan_gate_reads` → exit 0 · Ran 19 tests in 1.5s (3 jobs, 8 at a time; slowest: DoorReadsWhatTheStepActsOn 0s, OptionSplit 0s, OneWayByStructure 0s; cpu 1.0 s) / OK [ran] [tree 5531920c859f] [world c30dcdb9a4] (2026-11-16T21:17:56Z)
- (step 2) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_lanes -k door` → exit 0 · Ran 1 tests in 0.9s (1 jobs, 8 at a time; slowest: Lanes 0s; cpu 0.7 s) / OK [ran] [tree 5531920c859f] [world c30dcdb9a4] (2026-11-16T21:18:01Z)
- (step 2) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_plan_gate_reads` → exit 0 · Ran 24 tests in 1.5s (3 jobs, 8 at a time; slowest: DoorReadsWhatTheStepActsOn 1s, OptionSplit 0s, OneWayByStructure 0s; cpu 1.3 s) / OK [ran] [tree caa504749842] [world c30dcdb9a4] (2026-11-16T21:44:17Z)
- (step 2) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_lanes -k door` → exit 0 · Ran 1 tests in 0.8s (1 jobs, 8 at a time; slowest: Lanes 0s; cpu 0.7 s) / OK [ran] [tree caa504749842] [world c30dcdb9a4] (2026-11-16T21:44:18Z)
- (ac 1) `python3 plugin/tests/run.py test_plan_gate_reads` → exit 0 · Ran 0 tests in 1.8s (0 jobs, 8 at a time; slowest: ; cpu 1.5 s); 26 more green in the cache / OK [ran] [tree b3d6712121de] [world c30dcdb9a4] (2026-11-16T23:12:32Z)
- (ac 2) `python3 plugin/tests/run.py test_lanes -k door` → exit 0 · Ran 2 tests in 0.9s (2 jobs, 8 at a time; slowest: Lanes.test_lane_brief_refuses_a_root_verify_door_focus_parks_on 0s, Lanes.test_lane_brief_refuses_the_one_way_door_focus_refuses_before_a_launch 0s; cpu 1.0 s) / OK [ran] [tree b3d6712121de] [world c30dcdb9a4] (2026-11-16T23:12:32Z)
- (audit edge) `review: one fm-reviewer pass approved after re-check; the gate (train 1116k, 526 modules) passed the landed tree` → lists, referrals and abbreviations after a destroy clause keep their names; a brief refused for another reason changes no state [tree b3d6712121de] (2026-11-16T23:12:32Z)
- (audit adversary) `review: one fm-reviewer pass approved after re-check; the gate (train 1116k, 526 modules) passed the landed tree` → the brief-time door check is read-only and runs after the cheap refusals, with the same refusal text as focus, so no path parks a one-way step unseen [tree b3d6712121de] (2026-11-16T23:12:32Z)
- (audit self) `review: one fm-reviewer pass approved after re-check; the gate (train 1116k, 526 modules) passed the landed tree` → no findings [tree b3d6712121de] (2026-11-16T23:12:32Z)
## Log
- 2026-11-16T17:14:17Z created
- 2026-11-16T19:22:04Z planned: it has criteria and steps
- 2026-11-16T21:13:18Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4821.builder.md
- 2026-11-16T21:13:29Z focused
- 2026-11-16T21:13:29Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-11-16T21:31:11Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-16T21:44:31Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T21:58:01Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught)
- 2026-11-16T23:07:33Z merged worktree-agent-a1f76a56ef2f0debb in merge train
- 2026-11-16T23:12:22Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a1f76a56ef2f0debb
- 2026-11-16T23:12:23Z focused
- 2026-11-16T23:12:38Z done
- 2026-11-16T23:16:32Z verified: the full suite is green on 7940228aa, which contains dc240380f
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4370 [FIX S, done, 2 steps] FIX: the door gate (doors._tokens) reads a lone '/' in a step's prose as the filesystem… — lesson: A tokenizer that takes any word holding …
- T-4507 [FIX M, done, 2 steps] sampo code answers the plan gate's Undo: line itself: cascade5f, the scheduler problem ended before step 1 with 'fm focus refused the plan:…
- T-4466 [FIX M, done, 5 steps] FIX: sampo code --planner (cascade) dies before step 1 when the task gate asks for a… — lesson: A gate that asks for something only at star…
- decision 2026-11-14: [confidence: 90%] Snapshot before a one-way step: reproduce the refused close for a lane-built CLEAN task; failing tests in plugin/tests/test_lane_b…
## Close fields
CHANGELOG: The door gate keeps the names a step lists after its destroy clause and reads abbreviations and lists as one clause, and a lane brief refuses a one-way step or verify that focus would park on, read-only, so a brief refused for another reason changes nothing (T-4821).
TITLE: Door gate reads continuing clauses; a read-only brief-time door check with one gap text (T-4821)
LESSON: a check the launch relies on runs at brief time too, read-only and after the cheap refusals, with the same refusal text on both paths.
NUMBERS: none: a correctness fix, no timing or size metric measured.
DOCS: none: the docstrings in doors.py carry the change.
WHY-NOT-CAUGHT: the clause split had no test on lists, referrals or abbreviations, and the brief mirrored only the step gate with state writes and no byte-identical test; tests added for each.
## Measurements
none: a correctness fix, no timing or size metric measured.
## Why not caught
the clause split had no test on lists, referrals or abbreviations, and the brief mirrored only the step gate with state writes and no byte-identical test; tests added for each.
## Lessons
- a check the launch relies on runs at brief time too, read-only and after the cheap refusals, with the same refusal text on both paths
## Files touched
- plugin/tests/test_plan_gate_reads.py
- plugin/tests/test_lanes.py
- plugin/lib/sampo/doors.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/core.py
