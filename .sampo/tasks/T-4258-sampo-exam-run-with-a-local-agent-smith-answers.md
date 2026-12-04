---
id: T-4258
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-11T11:59:35Z
updated: 2026-11-22T04:35:20Z
base: 550739152053cb3faa0eb0cde8b83931738339ce
base_tree: 6f9ea708be22c1af0a563886d8f0d228a3541f5e
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-11T12:35:03Z
plan0_scope: []
lane_stop: merged 2026-11-11T13:01:50Z
lane_verified: f6d8287c337171da2b1659f0d3651efff7a389c9
verified: strong
---
# Sampo exam run with a local agent (smith) answers only 3 scenarios unless --limit is…
## Raw request
> FIX: sampo exam run with a local agent (smith) answers only 3 scenarios unless --limit is given: a spend guard written for paid sessions, applied to a model that costs nothing, and the run prints nothing about it (my paired thinking A/B on 36 scenarios compared 3 and reported '0/10 fixed'). A local agent defaults to every scenario of the split; any run that answers fewer than the split says 'N of M scenarios (--limit raises it)' on its first line and in the grade
## Interpretation
Reading 1 (taken): a local agent (free) answers every picked scenario unless --limit is given; a Claude session keeps its default of 3 and now says so in one line. Reading 2 (ruled out): keep 3 for all and only print the line; ruled out because a paired A/B on a free model silently graded 3 of 24.
## Assumptions (confidence)
## Acceptance criteria
- [x] a local agent answers all picked scenarios by default; a session's default cut prints one line naming --limit — verify with `python3 plugin/tests/run.py test_exam_limit`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] red unit tests for the pick; the pick as a function with its line; the holdout test names its limit
## Resume here
## Docs impact
the --limit help line in sampo exam.
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_exam_limit` → exit 0 · Ran 5 tests in 3.6s (1 jobs, 16 at a time; slowest: ExamLimit 0s; cpu 3.2 s) / OK [ran] [tree c77d41d397ae] [world c30dcdb9a4] (2026-11-11T12:36:36Z)
- (audit edge) `limit given, three or fewer picked, an agent that is neither session nor local` → test_exam_limit covers each; the smith exam tests stay green [tree c77d41d397ae] (2026-11-11T12:36:36Z)
- (audit intent) `the A/B that graded 3 of 24 in silence` → a local arm now answers all picked; a session's cut prints one line naming --limit [tree c77d41d397ae] (2026-11-11T12:36:37Z)
- `python3 plugin/tests/run.py test_exam_limit` → ✗ exit 1 · Ran 5 tests in 4.9s (1 jobs, 16 at a time; slowest: ExamLimit 0s; cpu 4.1 s) / FAILED (1 classes: test_exam_limit.ExamLimit) (start tree + this task's tests) [ran] [tree c77d41d397ae] [world c30dcdb9a4] (2026-11-11T13:03:38Z)
- `python3 plugin/tests/run.py test_exam_limit` → exit 0 · Ran 0 tests in 1.8s (0 jobs, 16 at a time; slowest: ; cpu 1.4 s); 5 more green in the cache / OK [ran] [tree c77d41d397ae] [world c30dcdb9a4] (2026-11-11T13:03:38Z)
- (ac 1) `python3 plugin/tests/run.py test_exam_limit` → exit 0 · Ran 0 tests in 2.1s (0 jobs, 16 at a time; slowest: ; cpu 1.6 s); 5 more green in the cache / OK [ran] [tree ac0404ccc14e] [world c30dcdb9a4] (2026-11-12T01:42:19Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c0cc2db77)` → as recorded before the merge, after lane tip c0cc2db77 [tree ac0404ccc14e] (2026-11-12T01:42:19Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c0cc2db77)` → as recorded before the merge, after lane tip c0cc2db77 [tree ac0404ccc14e] (2026-11-12T01:42:19Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c0cc2db77)` → as recorded before the merge, after lane tip c0cc2db77 [tree ac0404ccc14e] (2026-11-12T01:42:19Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 1 unproven [ran] [tree e0d9dc26db2b] [world c30dcdb9a4] (2026-11-22T04:35:20Z)
- (audit self) `the lens audits already recorded on the task (fm-reviewer passes and main-thread reads, each named in its entry); merged by the lane train; no new review at this close` → no findings [tree e0d9dc26db2b] (2026-11-22T04:35:20Z)
## Log
- 2026-11-11T11:59:35Z created
- 2026-11-11T12:34:58Z set tier=S
- 2026-11-11T12:34:59Z planned: it has criteria and steps
- 2026-11-11T12:35:00Z lane: ~/.claude/foreman.lanes/T-4258 on foreman/T-4258
- 2026-11-11T12:35:03Z focused
- 2026-11-11T12:35:03Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-11T13:01:50Z merged foreman/T-4258 in merge train
- 2026-11-11T13:01:57Z land: close refused: T-4258 not finished, nothing ran:; no red→green proof: sampo task prove T-4258 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-4258 --run "<test cmd>", both times), or say why there is none (sampo task set T-4258 --section "Regression test" --text "none: <why>"); its lane is kept @ da0deca93532 c0cc2db77 c620922cc09a
- 2026-11-11T13:11:22Z verified: the full suite is green on f6d8287c3
- 2026-11-12T01:45:08Z done
- 2026-11-12T01:45:16Z committed 8525de637 (1 file)
- 2026-11-12T01:45:20Z lane removed: ~/.claude/foreman.lanes/T-4258
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2908 [FEATURE M, done, 4 steps] Uplift part 1: Louhi's exam runs Smith on a local model (sampo exam run RUN --agent smith --model PROFILE) in every scenario, graded li…
- T-3746 [FEATURE M, done, 5 steps] sampo bench swe: run SWE-bench Verified through Sampo's own agent (Smith / sampo code) with any model profile: a stratified subset (def…
- T-3858 [FEATURE M, done, 3 steps] Skill use is measured and routed for every model: one library index over CC skills,… — lesson: Claude Code's skill listing was full for…
- decision 2026-11-01: [revisited: testing cadence] [cites: user steer 2026-10-30: standing rules for the rest of the genesis run] [check: python3 plugin/tests/run.py test…
## Close fields
CHANGELOG: sampo exam run answers every picked scenario for a local model arm by default; a Claude session arm keeps its default of 3 and now prints that it cut the run (T-4258)
TITLE: A local exam arm answers every picked scenario; a session's default of 3 says so (T-4258)
LESSON: A default that cuts work must print what it cut; a guard written for a cost applies only where the cost is.
NUMBERS: scenarios a local arm answers with no --limit: 3 → all picked (24 in the thinking A/B).
DOCS: the --limit help line in sampo exam.
## Why not caught
The exam tests always pass --limit or generate three scenarios, so the default cut never showed; and a default that cuts work printed nothing. test_exam_limit pins the default per agent kind and the line.
## Measurements
scenarios a local arm answers with no --limit: 3 → all picked (24 in the thinking A/B).
## Lessons
- A default that cuts work must print what it cut; a guard written for a cost applies only where the cost is.
## Files touched
- plugin/tests/test_exam_limit.py
