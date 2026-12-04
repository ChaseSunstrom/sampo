---
id: T-3485
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/louhi.py, plugin/tests/test_exam_taxonomy.py, CHANGELOG.md]
depends_on: []
source: user
created: 2026-11-06T18:37:52Z
updated: 2026-11-09T16:25:50Z
inferred_deps: [T-3483]
inferred_why: T-3483: named in its request
base: 5db3025c361a0416a142edeb0f1cb5ceca33c92c
base_tree: 158353ff858e6f0b08279a83b2717a75c1b9f448
predict_minutes: 40
predict_attempts: 1
plan0_at: 2026-11-09T15:35:20Z
plan0_scope: [plugin/lib/sampo/louhi.py, plugin/tests/test_exam_taxonomy.py, CHANGELOG.md]
verified: strong
lane_stop: merged 2026-11-09T16:19:14Z
lane_verified: 820e6a69c890e515d6151fb737fef77c69416e3f
---
# T-3483 part 2: a class-to-scaffold registry: each louhi FAILURE_CLASSES entry maps to its scaffold and closing task (loop → planner handback, plan_refused → refusal text in the repair prompt, budget → think off, false_done → verify before close), status open/building/closed
## Raw request
> T-3483 part 2: a class-to-scaffold registry: each louhi FAILURE_CLASSES entry maps to its scaffold and closing task (loop → planner handback, plan_refused → refusal text in the repair prompt, budget → think off, false_done → verify before close), status open/building/closed
## Interpretation
Reading 1 (chosen): a registry beside FAILURE_CLASSES records, per class, the scaffold that answers it in Smith, where it lives, its state (open/building/closed) and its task, and the taxonomy prints it beside each class's count. Reading 2 (ruled out): build the four named scaffolds now; ruled out because the grounding shows loop, plan_refused, budget and false_done already have theirs (loop_break T-2966, _replan T-3016, --reason T-3006, early_done T-3180), so the missing piece is the map, and the one class with none (timeout) is captured as T-4083.
## Assumptions (confidence)
## Acceptance criteria
- [x] every FAILURE_CLASSES entry has a registry row (scaffold, where, status open/building/closed, task; an open or building row names its task), and sampo exam taxonomy prints each class's row beside its count — verify with `python3 plugin/tests/run.py test_exam_taxonomy`
## Non-goals
## Approach (options → choice → why)
Option 1: a dict in louhi.py beside FAILURE_CLASSES, printed by the existing taxonomy verb (uses what exists: taxonomy and FAILURE_CLASSES); likely outcome: one place, pinned by a test; fails if: a scaffold moves and nobody updates the row. Option 2: a JSON file under state; fails if: it drifts from the code with no review. Option 3: tasks tagged per class; fails if: closed tasks stop being read. 4) do less: a comment beside FAILURE_CLASSES; fails if: nothing prints it, so a reader of the taxonomy never sees it. Choice 1 (85%): the classes and their answers change together in code review, a test pins full coverage, and the taxonomy reads it with no I/O. Grounded per class in smith.py: slot repairs (T-1765), Session.do results, loop_break (T-2966), early_done (T-3180), reason_kw (T-3006), _replan (T-3016), close notes (T-2937); timeout has none (T-4083 captured).
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing test, then the change
## Resume here
## Docs impact
none: the registry's comment and the taxonomy's own output
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_exam_taxonomy -k scaffold` → ✗ exit 1 · Ran 1 tests in 10.6s (1 jobs, 16 at a time; slowest: Taxonomy 0s; cpu 0.6 s) / FAILED (1 classes: test_exam_taxonomy.Taxonomy) [ran] [tree efb3ef62b500] [world 3c28630d6b] (2026-11-09T15:36:54Z)
- (step 1) `python3 plugin/tests/run.py test_exam_taxonomy -k scaffold` → exit 0 · Ran 1 tests in 9.4s (1 jobs, 16 at a time; slowest: Taxonomy 0s; cpu 0.7 s) / OK [ran] [tree 633f0cbffd9d] [world 3c28630d6b] (2026-11-09T15:37:56Z)
- (ac 1) `python3 plugin/tests/run.py test_exam_taxonomy` → exit 0 · Ran 0 tests in 1.7s (0 jobs, 16 at a time; slowest: ; cpu 1.5 s); 4 more green in the cache / OK [ran] [tree 633f0cbffd9d] [world 3c28630d6b] (2026-11-09T15:37:58Z)
- `python3 plugin/tests/run.py test_exam_taxonomy -k scaffold` → ✗ exit 1 · Ran 1 tests in 32.2s (1 jobs, 16 at a time; slowest: Taxonomy 0s; cpu 3.1 s) / FAILED (1 classes: test_exam_taxonomy.Taxonomy) (start tree + this task's tests) [ran] [tree 633f0cbffd9d] [world 3c28630d6b] (2026-11-09T15:38:36Z)
- `python3 plugin/tests/run.py test_exam_taxonomy -k scaffold` → exit 0 · Ran 1 tests in 4.2s (1 jobs, 16 at a time; slowest: Taxonomy 0s; cpu 0.6 s) / OK [ran] [tree 633f0cbffd9d] [world 3c28630d6b] (2026-11-09T15:38:36Z)
- (ac 1) `python3 plugin/tests/run.py test_exam_taxonomy` → exit 0 · reused: the same command passed on this tree and world at 2026-11-09T15:37:58Z [ran] [tree 633f0cbffd9d] [world 3c28630d6b] (2026-11-09T15:38:43Z)
- (audit intent) `self: read the diff: SCAFFOLDS has one row per FAILURE_CLASSES name (the test pins the set), each with its scaffold, where, status and task, grounded by reading smith.py (slot, Session.do, loop_break, early_done, reason_kw, _replan, _finish); taxonomy() adds the row to each class in its JSON, taxonomy_text prints it; test_exam_taxonomy is green` → the request named four mappings (loop to planner handback, plan_refused to the refusal in the repair prompt, budget to think off, false_done to verify before close): each is a closed row naming the code that does it, and the classes the request did not name have rows too [tree 633f0cbffd9d] (2026-11-09T15:38:43Z)
- (audit edge) `self: read the diff: SCAFFOLDS has one row per FAILURE_CLASSES name (the test pins the set), each with its scaffold, where, status and task, grounded by reading smith.py (slot, Session.do, loop_break, early_done, reason_kw, _replan, _finish); taxonomy() adds the row to each class in its JSON, taxonomy_text prints it; test_exam_taxonomy is green` → a class added to FAILURE_CLASSES without a row fails the test; a JSON reader gets the row under classes[k].scaffold; a run whose classes lack it (older output) prints from SCAFFOLDS, or nothing if unknown [tree 633f0cbffd9d] (2026-11-09T15:38:43Z)
- (audit maintainer) `self: read the diff: SCAFFOLDS has one row per FAILURE_CLASSES name (the test pins the set), each with its scaffold, where, status and task, grounded by reading smith.py (slot, Session.do, loop_break, early_done, reason_kw, _replan, _finish); taxonomy() adds the row to each class in its JSON, taxonomy_text prints it; test_exam_taxonomy is green` → one dict beside the tuple it maps, with a comment saying what each state means; the printer moved out of cmd into taxonomy_text so the test reads the same text the verb prints [tree 633f0cbffd9d] (2026-11-09T15:38:43Z)
## Log
- 2026-11-06T18:37:52Z created
- 2026-11-09T15:34:24Z lane: ~/.claude/foreman.lanes/T-3485 on foreman/T-3485
- 2026-11-09T15:34:35Z set scope=['plugin/lib/sampo/louhi.py', 'plugin/tests/test_exam_taxonomy.py', 'CHANGELOG.md']
- 2026-11-09T15:35:20Z focused
- 2026-11-09T15:35:20Z predicted from its closes: 40 min, 1 attempt(s)
- 2026-11-09T15:48:24Z done
- 2026-11-09T15:48:28Z committed bcf3d848d (1 file)
- 2026-11-09T16:19:14Z merged foreman/T-3485 in merge train
- 2026-11-09T16:19:16Z lane removed: ~/.claude/foreman.lanes/T-3485
- 2026-11-09T16:25:50Z verified: the full suite is green on d94739fbc, which contains 820e6a69c
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- research T-2878-taxonomy: Louhi's smith arm, `sampo exam run RUN --agent smith --model PROFILE --split all --limit 44`, on seeded exam runs of the
- T-2926 [FIX M, done, 5 steps] Sampo exam taxonomy has no class for a reasoning-budget end, a plan refused by fm task… — lesson: Build a failure taxonomy from real runs' …
- research T-2878-uplift-exp2: Louhi run s0-001, train split, the same 10 scenarios as experiment 1 (`sampo exam run s0-001 --agent smith --split train --limit 10 --model …
- decision 2026-11-05: [costly] Parked T-3006 at a one-way, ambiguous step: failing tests with a fake model: the state message, the deliberate trigger, the check-before-ed…
- the similar finished task took 5 steps
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_core.py, plugin/tests/test_mint.py, plugin/tests/test_rename_scan.py, plugin/tests/test_selfgate.py
## Preflight
Changed in scope since this was planned (2026-11-06): CHANGELOG.md, plugin/lib/sampo/louhi.py; re-ground the plan against them before editing
## Close fields
CHANGELOG: sampo exam taxonomy prints, beside each failure class, the Smith scaffold that answers it, its state (open, building, closed) and its task; louhi.SCAFFOLDS is the registry, and the one class with none yet (timeout) names T-4083 (T-3485)
TITLE: each failure class names its scaffold (T-3485)
LESSON: a failure taxonomy is only actionable beside the map of what already answers each class; without it the next round re-proposes scaffolds that exist (loop, plan_refused, budget and false_done all had theirs)
NUMBERS: 10 classes: 9 closed (T-1765, T-2966, T-3180, T-3006, T-3016, T-2937 and two in Session.do), 1 open (timeout, T-4083)
DOCS: none: the registry's comment and the taxonomy's own output
DECISION: the registry is a dict beside FAILURE_CLASSES (reviewed with the code, pinned by a test, no I/O), not a state file or per-class tags
## Decision
A registry dict beside FAILURE_CLASSES, printed by sampo exam taxonomy; 9 classes closed by existing scaffolds, timeout open as T-4083.
## Measurements
10 classes: 9 closed (T-1765, T-2966, T-3180, T-3006, T-3016, T-2937 and two in Session.do), 1 open (timeout, T-4083)
## Why not caught
the taxonomy had no notion of an answered class, so nothing could miss it
## Lessons
- a failure taxonomy is only actionable beside the map of what already answers each class; without it the next round re-proposes scaffolds that exist (loop, plan_refused, budget and false_done all had theirs)
## Plan gaps
- failed first: step 1 failing test, then the change
## Files touched
- plugin/lib/sampo/louhi.py
- plugin/tests/test_exam_taxonomy.py
