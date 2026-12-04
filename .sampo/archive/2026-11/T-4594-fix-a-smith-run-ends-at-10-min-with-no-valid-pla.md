---
id: T-4594
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-13T20:36:50Z
updated: 2026-11-14T02:52:20Z
builder_model: haiku
base: 02b15b3ca6bbade709a064cb5529a51aaa1cb948
base_tree: f5ed396018ca2846182132b6fda911cf702671bb
predict_minutes: 45
predict_attempts: 1
plan0_at: 2026-11-13T21:31:07Z
plan0_scope: []
builder_returned: 2026-11-13T23:00:08Z
lane_stop: merged 2026-11-14T00:03:39Z
inferred_deps: [T-4571]
inferred_why: T-4571: named in its request
group: Smith plan parsing refusals
lane_verified: 0059a1a14154c412eb68b7b447c88735e90543ee
verified: strong
unproven: [docs]
---
# FIX: a Smith run ends at 10 min with 'no valid plan after 2 repairs, nor field by field'…
## Raw request
> FIX: a Smith run ends at 10 min with 'no valid plan after 2 repairs, nor field by field' (held-out conc-replicated-ledger: type None though the judge had already said find_fix; criterion 2 lacked a verify). The field-by-field fallback must not be the end: a missing type is filled from the run's own judged verdict or asked alone once, a criterion still lacking its verify after its own question is set aside as not proven (as T-4571 does for a refused verify) and the run starts with the sound ones; only a plan with no sound criterion at all ends the run
## Interpretation
Reading 1 (chosen): when the planner's JSON is not valid after two repairs Smith asks for the plan field by field, and if that still leaves a flaw the run ends with 'no valid plan after 2 repairs, nor field by field'. Seen: type None although the run's own judge call had already said the request is a find-and-fix, and one criterion with text and no verify. Neither should end a run: (a) a missing or invalid type after the field questions is asked alone once more with the allowed values, and if still invalid is taken from the run's judged verdict where that decides it (find_fix judged true is a FIX; a judged speed-up is PERFORMANCE), else the run ends as today; (b) a criterion that still lacks its verify after its own field question is set aside as not proven, the way T-4571 sets aside a criterion whose verify is refused, and the run starts with the sound criteria and says at the end which one was carried unproven; only a plan with no sound criterion ends the run. Reading 2 (ruled out): accept a criterion with no verify as done-by-inspection; nothing would prove it. Reading 3 (ruled out): guess the type from the request's words; the judged verdict is the model's reading, a word list is not.
## Assumptions (confidence)
## Acceptance criteria
- [x] after the field-by-field fallback, a missing type is asked once alone and then taken from the run's judged verdict when that decides it; a criterion still without a verify is set aside as not proven and the run starts with the sound ones, naming the carried one at the end; a plan with no sound criterion still ends the run with the reason — verify with `python3 plugin/tests/run.py test_plan_field_fallback`
## Non-goals
No word lists; no criterion accepted without a verify; no change to a plan that is valid; no exam pack text in tests.
## Approach (options → choice → why)
1) use what exists: the field-by-field fallback, fit_plan's set-aside of a flawed criterion (T-4571) and the run's cached judge verdict (run.find_fix, run.speed_up); extend the fallback's end so its flaws go through the same set-aside and the type gets one more question and then the verdict. Likely outcome: the observed run starts work at minute 10 with its sound criteria; fails if: every criterion lacks a verify, which still ends the run with the reason. 2) a fourth whole-plan repair ask. Likely outcome: sometimes valid; fails if: the model that failed three times fails again and minutes are lost. 3) do less: only the type. Likely outcome: the observed run still ends on criterion 2. Choice 1 (80%): the set-aside exists and the verdict is already paid for.
## Risks and rollback
Risk: a run starts on a thinner plan than asked; the carried criterion is named at the start and the end and the run is not called done on it. Rollback: revert the commit.
## Execution prompt
## Steps
1. [x] read the field-by-field fallback, fit_plan's set-aside and the judge's cached fields; failing tests in plugin/tests/test_plan_field_fallback.py with a scripted model
2. [x] the type question and verdict, the set-aside after the fallback; map note in a docs/map shard
## Resume here
<!-- auto -->
- 2026-11-13T22:59:16Z steps 2/2 done
- git: worktree-agent-a5753d5d7079f471f; 0 uncommitted
- touched since last checkpoint: plugin/lib/sampo/smith.py, plugin/tests/test_smith_small.py, docs/map/ops-3.md, plugin/tests/test_plan_field_fallback.py
## Docs impact
docs/map/ops-3.md
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_plan_field_fallback` → exit 0 · (no output) [ran] [tree 113478df58cc] [world c30dcdb9a4] (2026-11-13T21:35:53Z)
- (step 1) `python3 plugin/tests/run.py test_plan_field_fallback` → exit 0 · (no output) [ran] [tree 113478df58cc] [world c30dcdb9a4] (2026-11-13T21:35:53Z)
- (step 1) `python3 plugin/tests/run.py test_plan_field_fallback.Runs` → exit 0 · Ran 0 tests in 7.0s (0 jobs, 8 at a time; slowest: ; cpu 4.3 s); 2 more green in the cache / OK [ran] [tree 5cfac5b9ffb9] [world c30dcdb9a4] (2026-11-13T21:43:47Z)
- (step 2) `python3 plugin/tests/run.py test_plan_field_fallback` → exit 0 · Ran 2 tests in 14.7s (1 jobs, 8 at a time; slowest: Runs 4s; cpu 8.1 s); 14 more green in the cache / OK [ran] [tree a8cdf476d85f] [world c30dcdb9a4] (2026-11-13T22:59:14Z)
- (audit intent) `read _field_gaps, _judged_type and the slot call site at the lane tip 9e4e388e1 against the held-out run that ended 'no valid plan'` → pass: a missing type is asked alone then taken only from a judged verdict; a half criterion is asked once then left to the existing set-aside; no word list decides [tree f5ed396018ca] (2026-11-13T23:28:10Z)
- (audit edge) `walked: model call fails on the extra question, type still invalid with no judged verdict, more than 8 criteria, a criterion that is not a dict` → pass: each ends as before or is skipped; questions bounded at 1 + 8 [tree f5ed396018ca] (2026-11-13T23:28:10Z)
- (audit adversary) `merged trunk 02b15b3ca (speed_up verdict from T-4579 now on the base), resolved wants_change by hand, ran test_plan_field_fallback test_smith_small test_perf_measure_first test_smith_tool_detour test_wants_hardening test_plan_multiline_verify test_smith_focus_refusal test_plan_clock` → pass: OK, exit 0 [tree f5ed396018ca] (2026-11-13T23:28:11Z)
- `python3 plugin/tests/run.py test_plan_field_fallback` → ✗ exit 1 · Ran 16 tests in 8.1s (3 jobs, 8 at a time; slowest: Runs 2s, TypeIsAskedAloneThenJudged 0s, CriterionIsAskedAloneThenSetAside 0s; cpu 7.5 s) / FAILED (2 classes: test_plan_field_fallback.TypeIsAskedAloneThenJudged, test_plan_field_fallback.CriterionIsAskedAloneThenSetAside) (start tree + this task's tests) [ran] [tree 9053497bdd4c] [world c30dcdb9a4] (2026-11-14T01:10:33Z)
- `python3 plugin/tests/run.py test_plan_field_fallback` → exit 0 · Ran 0 tests in 1.6s (0 jobs, 8 at a time; slowest: ; cpu 1.4 s); 16 more green in the cache / OK [ran] [tree 9053497bdd4c] [world c30dcdb9a4] (2026-11-14T01:10:33Z)
- (ac 1) `python3 plugin/tests/run.py test_plan_field_fallback` → exit 0 · Ran 0 tests in 4.1s (0 jobs, 8 at a time; slowest: ; cpu 2.0 s); 16 more green in the cache / OK [ran] [tree 4560099cbd93] [world c30dcdb9a4] (2026-11-14T02:51:39Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9e4e388e1)` → as recorded before the merge, after lane tip 9e4e388e1 [tree 4560099cbd93] (2026-11-14T02:51:39Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9e4e388e1)` → as recorded before the merge, after lane tip 9e4e388e1 [tree 4560099cbd93] (2026-11-14T02:51:39Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9e4e388e1)` → as recorded before the merge, after lane tip 9e4e388e1 [tree 4560099cbd93] (2026-11-14T02:51:39Z)
## Log
- 2026-11-13T20:36:50Z created
- 2026-11-13T20:47:22Z planned: it has criteria and steps
- 2026-11-13T20:47:26Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-4594.builder.md
- 2026-11-13T21:31:07Z focused
- 2026-11-13T21:31:07Z predicted from its closes: 45 min, 1 attempt(s)
- 2026-11-14T00:03:39Z merged worktree-agent-a5753d5d7079f471f in merge train
- 2026-11-14T00:54:33Z verified: the full suite is green on 40e93210c, which contains 0059a1a14
- 2026-11-14T01:09:36Z land --merged: left active: no close fields on its brief (its builder's report had no CHANGELOG line)
- 2026-11-14T02:52:10Z done
- 2026-11-14T02:52:16Z committed 9091ec0ed (1 file)
- 2026-11-14T02:52:20Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a5753d5d7079f471f
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4386 [FIX M, done, 3 steps] FIX: sampo code ends a run at the plan when one criterion's verify is still refused… — lesson: one unprovable criterion should cost that cr…
- T-4295 [FEATURE M, done, 3 steps] FEATURE: sampo code closes a request for an end state after part of it: in the three-arm… — lesson: A step that follows an already-file…
- T-4571 [FIX M, active, 2 steps] FIX: a whole Smith run ends with 'no valid plan' when one criterion's verify is a…
- decision 2026-10-16: Foreman Code (T-1207) is built as fm code: Foreman's own loop where the harness runs the stations and models fill small JSON slots, over one stdlib …
- similar finished tasks took 3–3 steps
## Close fields
CHANGELOG: sampo code no longer ends a run at the plan when the field-by-field fallback leaves a missing type or a criterion without its verify: the type is asked alone once more then taken from the judged verdict, and a criterion still without a verify is set aside as not proven while the run starts with the sound ones (T-4594)
TITLE: The plan field ladder is not the end of a run (T-4594)
LESSON: A fallback ladder's end should hand its flaws to the existing per-item set-aside, not end the run on the first flaw the plan check names, because the check names only one flaw and hides the rest.
NUMBERS: none: a behaviour fix with no measurable rate
DOCS: docs/map/ops-3.md
WHY-NOT-CAUGHT: none: no test fed the field ladder a plan with a bad type plus a criterion lacking its verify; test_plan_field_fallback.py now does.
## Measurements
none: a behaviour fix with no measurable rate
## Why not caught
none: no test fed the field ladder a plan with a bad type plus a criterion lacking its verify; test_plan_field_fallback.py now does.
## Lessons
- A fallback ladder's end should hand its flaws to the existing per-item set-aside, not end the run on the first flaw the plan check names, because the check names only one flaw and hides the rest.
## Files touched
- plugin/tests/test_plan_field_fallback.py
- plugin/lib/sampo/smith.py
- plugin/tests/test_smith_small.py
- docs/map/ops-3.md
- docs/map/files-lib-3.md
- plugin/lib/sampo/miss.py
- plugin/tests/test_code.py
- plugin/tests/test_perf_measure_first.py
- plugin/tests/test_smith_tool_detour.py
