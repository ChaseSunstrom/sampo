---
id: T-8609
type: FIX
tier: M
status: planned
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-30T05:46:34Z
updated: 2026-12-03T06:03:00Z
asked: verbatim
---
# Builder output gates before review: tests that can fail, every criterion met, no stray…
## Raw request
> FIX: Builder output gates before review: tests that can fail, every criterion met, no stray lane files, no undefined names
>   Among sampled MEDIUM+ findings: 55 "criterion not met or out of scope", 36 "test cannot fail", 51 guard bypasses, 22 duplicated hand-kept tables, 20 stray ANDON.md files committed in lanes.
>   Fix: _VACUOUS and real_run (lanes.py:5112, lanes.py:5121) reject selectors that match zero tests; a red-first check per criterion; a guard-bypass fixture matrix in test_guard_sampo.py; equality tests for duplicated tables; finish refuses a committed ANDON.md; pyflakes F821 in run.py.
> CONTEXT: The user asked on 2026-11-29: "Can all coand failures, agent failures, review failures, be entirely mined in detail and have batch task fixes so stuff like them stops happening, but not 1-1, just genuinely all issues." Mined: the ledger since 2026-11-22 (23,386 lens findings, 4,713 tripwire flags, every command, agent and review failure event), grouped by root cause. Each item below is one class: fix the class, not the instance, and fold the overlapping tasks it names into it.
> DONE-WHEN: a zero-test selector, an unmet criterion and a committed ANDON.md are each refused before review :: python3 plugin/tests/run.py test_lanes
## Interpretation
Reading 1 (chosen): of the five fixes the mining names, three already hold on trunk (zero-test and vacuous selectors are red: core.judged exit 5 and lanes.real_run at brief time; undefined names: test_suite_hygiene.UndefinedNames), so tonight's change is the one the DONE-WHEN still lacks: task finish refuses a lane whose own change commits ANDON.md (20 stray files), plus a pin test that real_run refuses zero-test and vacuous verifies. Reading 2 (ruled out): all five at once, including a guard-bypass fixture matrix and table-equality tests, because that is L-sized across guard, lanes and many tables; those are captured as follow-ups.
## Assumptions (confidence)
## Acceptance criteria
- [ ] a task whose own change commits ANDON.md is refused at finish with a named gap, while a change without it is not — verify with `python3 plugin/tests/run.py test_close_gates -k CommittedAndon`
- [ ] a builder criterion is a test that can fail: lanes.real_run (the red-first check per criterion at brief time) refuses a green exit that ran zero tests, a -k that matched nothing and a vacuous command (true, grep, echo), and accepts a run that ran tests, so every criterion is met by a real run — verify with `python3 plugin/tests/run.py test_lanes -k RealRunRefusesVacuous`
## Non-goals
## Approach (options → choice → why)
Option 1: new cli._andon_gaps(p, b, view=None) joined into the gaps list next to _tests_only_gaps in _task_finish_body; it reads the task's own change (_own_view from c.task_base) and refuses when a file named ANDON.md is in it; likely outcome: refused before review, text says git rm --cached and keep the note out of git. Option 2: use-what-exists: lanes._andon_note and c._keep_scratch_out_of_git already keep ANDON.md ignored; a stronger ignore would not catch a builder's git add -f; likely outcome: still leaks. Option 3: do-less: only add ANDON.md to the review's ignore list; fails if the file still lands on trunk. Option 4: refuse at lane land instead of finish; fails if review has already spent its lens agents on the file by then. Choice 1 (80%): the finish gap runs before anything and before review, mirrors _tests_only_gaps and its tests in test_close_gates.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Test first in plugin/tests/test_close_gates.py: class CommittedAndon(TrainCase) modelled on MergedTrunkLaneGates; self.lane(1, 'ANDON.md') then cli._andon_gaps(lp, b) names ANDON.md; self.lane(1, 'lane1.txt') gives [] (red: no such function)  <- CURRENT
2. [ ] Add cli._andon_gaps(p, b, view=None) beside _tests_only_gaps in plugin/lib/sampo/cli.py: base = c.task_base(p.root, b), files from _own_view, refuse on a basename ANDON.md, with the git rm --cached fix in the text; no git root returns []; join it into the gaps list in _task_finish_body next to _tests_only_gaps
3. [ ] Add class RealRunRefusesVacuous in plugin/tests/test_lanes.py: lanes.real_run('true', 'Ran 3 tests in 0.1s'), real_run('python3 plugin/tests/run.py x -k Nope', 'Ran 0 tests in 0.0s') and a pass case; then run test_close_gates, test_lanes and test_finish_proved; capture the guard-bypass matrix and table-equality items as follow-ups with sampo capture
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-30T05:46:34Z created
## Follow-ups captured
