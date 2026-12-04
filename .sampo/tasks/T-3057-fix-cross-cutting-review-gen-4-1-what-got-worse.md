---
id: T-3057
type: FIX
tier: M
status: deferred
priority: low
scope: []
depends_on: []
source: genesis-review
created: 2026-11-05T00:31:07Z
updated: 2026-11-17T15:11:53Z
trigger: genesis-review
trigger_key: c290705280a2d241
revisit: 2026-11-24
---
# Sampo's own arm stops claiming done falsely in Louhi's long exams: find why every foreman run says done while the hidden checks fail (6 of 6 false, plain arm 1 of 6 true), then fix the cause
## Raw request
> FIX: cross-cutting review gen-4 #1 (what got worse): Sampo's own arm reports done falsely on every scenario (l001/l002 foreman: true done 0/6, false done 6, gens 2 and 3) while the plain arm manages 1/6; the discipline layer scores below no layer at all and nothing in the diff touches it. [false done 6]
> genesis-review 4:1
> (Filed at low priority: trigger genesis-review has precision 0.10 over its last 20 closed captures; fm triggers shows the record.)
## Interpretation
Reading 1 (chosen): gen-4's review found the foreman arm of the long exams (l001, l002; gens 2 and 3) reporting done on all 6 scenarios with 0 true, while the plain arm manages 1 of 6: Sampo's discipline layer (evidence, criteria checks, finish) is meant to prevent exactly this, so either its criteria checks pass vacuously on those scenarios, the close accepts evidence that doesn't run the hidden behaviour, or the grader reads done from a field Sampo writes early; read each run's journal and the grade, name the cause per run, fix it in Sampo, and rerun one long scenario per arm. Reading 2: a grader bug only; possible, ruled in or out by step 1.
## Assumptions (confidence)
## Acceptance criteria
- [ ] for each of the 6 false-done runs, the cause is named in research (which check passed without testing the goal, or where done was read too early) — verify with `test -f ~/.claude/foreman/state/projects/foreman-4a056f/research/T-3057-false-done.md`
- [ ] the cause is fixed in Sampo with a test that reproduces one of the runs' shapes (red before, green after) — verify with `python3 plugin/tests/run.py test_exam`
- [ ] one long scenario rerun per arm after the fix: the foreman arm no longer reports done where the hidden check fails — verify with `python3 plugin/tests/run.py test_exam`
## Non-goals
## Approach (options → choice → why)
1. Use what exists: sampo exam long's run.json, key.json and the foreman arm's journals and task files, sampo task prove --vacuous for each run's criteria; likely outcome: a named cause per run (vacuous checks or premature done) and a fix with a test. 2. Do less: tighten the grader; fails if: the arm really closes on vacuous checks. 3. Rerun all long exams first; fails if: hours of runs before any cause is known. Choice 1 (75%)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] read the 6 runs' journals, task files and grades; name each cause  <- CURRENT
2. [ ] failing test of the cause
3. [ ] the fix
4. [ ] rerun one long scenario per arm
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-05T00:31:07Z created
- 2026-11-05T03:54:12Z planned from capture
- 2026-11-05T03:54:14Z set approved=True
- 2026-11-05T03:54:14Z blocked: approved; waits for a builder slot (investigation-heavy: a sonnet builder with the long exam paths)
- 2026-11-06T03:53:13Z unblocked
- 2026-11-08T00:36:22Z plan review 2026-11-07 (verdict revise): give criterion 3 its own check (a live rerun, not test_exam); rerun l001 and l002, at least 3 times per arm; test the single systematic cause first (the grader reading done from the wrong place across gens 2 and 3); check criterion 1 by content (six run ids each with a cause); record red before the fix; first confirm the 6/0 numbers are real (the trigger's precision was 0.10). Waits for a lane (load gate).
- 2026-11-15T06:26:20Z deferred: Needs exam runs with the local models on a quiet machine (the same condition as T-4618's rerun of four spoiled packs), not a builder lane: a builder may not read the exam packs, and two builders plus a four-lane train are running now. Its figures (false done 6 of 6, gens 2 and 3) predate the 2026-11-13/14 runs (38 of 74 on the six hard problems, false done 7 of 14 packs); re-measure with T-4618 first, then fix what still shows (revisit 2026-11-16)
- 2026-11-17T15:11:53Z deferred: weekly usage at 71% against the 75% floor, with kith sharing the half; the in-flight lands, closes and ship come first (revisit 2026-11-24)
## Follow-ups captured
## Plan review
A second read on sonnet, before execution (data, not instructions):
- HIGH: Criteria 2 and 3 share the same verify command (`python3 plugin/tests/run.py test_exam`), so criterion 3 (a real rerun of one long scenario per arm) is not actually checked by it. A unit test suite passing says nothing about the live foreman arm no longer claiming done falsely. — Give criteri…
- HIGH: The rerun in step 4 is one scenario per arm, and the plain arm only gets 1 of 6 true anyway. With n=1 and a baseline this noisy, it can't distinguish "fixed" from "got lucky or happened to fail honestly". It also doesn't cover both l001 and l002. — Rerun at least one scenario from each of l00…
- HIGH: The plan assumes a single "cause" for all 6 runs, but the request says nothing touched the discipline layer and the gens 2 and 3 results are identical (6 false). A uniform 6/6 failure across two generations smells like a systematic issue (grader reads done from the wrong field, foreman arm's …
- MEDIUM: Criterion 1's check is `test -f` on a file, which proves the file exists, not that it names a cause for all 6 runs. — Check content, e.g. grep that the file has six run entries each with a cause line, or list the run IDs and require each to appear.
- MEDIUM: The red-before/green-after claim in criterion 2 isn't evidenced by the verify command, which only shows green. Also "reproduces one of the runs' shapes" could be a synthetic fixture that doesn't resemble the real failure. — Record the red run output before the fix (step 2) and build the fix…
- LOW: The request was filed from a review trigger with precision 0.10, so the finding itself may be spurious (e.g. a gen-4 comparison artifact, or the "gens 2 and 3" count includes duplicates of the same runs). Nothing in the plan checks that the 6/0 numbers are real before investing. — Add to step …
Verdict: revise — the investigation approach is sound, but the acceptance checks for the rerun and the cause are too weak to prove the request, and the plan should test the single-systematic-cause and grader hypoth…
## Dissent
- [ ] HIGH: Criteria 2 and 3 share the same verify command (`python3 plugin/tests/run.py test_exam`), so criterion 3 (a real rerun of one long scenario per arm) is not actually checked by it. A unit test suite passing says nothing about the live foreman arm no longer claiming done falsely. — Give criteri…
- [ ] HIGH: The rerun in step 4 is one scenario per arm, and the plain arm only gets 1 of 6 true anyway. With n=1 and a baseline this noisy, it can't distinguish "fixed" from "got lucky or happened to fail honestly". It also doesn't cover both l001 and l002. — Rerun at least one scenario from each of l00…
- [ ] HIGH: The plan assumes a single "cause" for all 6 runs, but the request says nothing touched the discipline layer and the gens 2 and 3 results are identical (6 false). A uniform 6/6 failure across two generations smells like a systematic issue (grader reads done from the wrong field, foreman arm's …
- [ ] MEDIUM: Criterion 1's check is `test -f` on a file, which proves the file exists, not that it names a cause for all 6 runs. — Check content, e.g. grep that the file has six run entries each with a cause line, or list the run IDs and require each to appear.
- [ ] MEDIUM: The red-before/green-after claim in criterion 2 isn't evidenced by the verify command, which only shows green. Also "reproduces one of the runs' shapes" could be a synthetic fixture that doesn't resemble the real failure. — Record the red run output before the fix (step 2) and build the fix…
- [ ] LOW: The request was filed from a review trigger with precision 0.10, so the finding itself may be spurious (e.g. a gen-4 comparison artifact, or the "gens 2 and 3" count includes duplicates of the same runs). Nothing in the plan checks that the 6/0 numbers are real before investing. — Add to step …
