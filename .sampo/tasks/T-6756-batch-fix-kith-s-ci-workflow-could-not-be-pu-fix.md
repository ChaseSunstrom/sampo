---
id: T-6756
type: FIX
tier: S
status: done
priority: normal
scope: [.github/workflows/test.yml, .github/workflows/pages.yml, plugin/lib/sampo/concerns.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/release.py, plugin/tests/test_drive_plan_left.py, plugin/tests/test_push_scope.py, CHANGELOG.md, MASTER.md, docs/map/ops-3.md]
depends_on: []
source: self
created: 2026-11-26T01:51:01Z
updated: 2026-11-27T20:39:54Z
asked: derived
batch: [T-4521, T-4530]
plan_verify: [gh run list --branch main --limit 1 --json conclusion]
builder_model: haiku
base: 9b552cf9d96f845616194c33dd9b5367f03cb56b
base_tree: c34a5910afc7556a6146f9f1ec77fdb11485fefe
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-11-27T08:17:57Z
plan0_scope: [.github/workflows/test.yml, .github/workflows/pages.yml]
ptier: small
ptier_why: claimed S
verified: ok
unproven: [docs, meaning]
review_tree: 267382905895
pilot_tip: 17515a2b9311446796949324e3673312d86b68ee
pilot_code: 0f596f0c36cc
pilot_ok: []
changes_asked: lane-pilot
changes_asked_at: 2026-11-27T16:37:39Z
changes_asked_tree: 54af8e303848
pilot_outcome: exception
pilot_reason: tip moved during review (lane was at 604d19057f77, now no commit); nothing accepted, rerun the pilot
resume_why: the lane pilot asked for changes (intent, adversary, edge, operator, maintainer after 1 fix round) and nothing took them up; open findings: (intent): HIGH plugin/lib/sampo/release.py:801 After a push is refused for a missing workflow scope, the refusal is writ / +17 more findings (sampo task show T-6756); the pilot's findings: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the re
recoveries: [run_unfinished@2026-11-27T18:47:00Z]
builder_returned: 2026-11-27T20:36:30Z
returned_tip: 604d19057f77fad899f629b62c76b42e1a06740c
lane_stop: merged 2026-11-27T20:38:30Z
---
# Batch: FIX: kith's CI workflow could not be pu…; FIX: T-4524 follow-ups: plans.json is r…
## Raw request
> T-4521: FIX: kith's CI workflow could not be pushed (the GitHub token has no workflow scope), so the session moved it to a local branch and went on; the plan gates the next phase on CI and the user was told only in passing. A push refused for a missing scope is a 'needs you' line at the top of the reply, with the one login command, and a concern that stays open until the push lands
> T-4530: FIX: T-4524 follow-ups: plans.json is refreshed only on the steer-meter tick (about 600 s), so a plan named on a new concern waits that long; a request that names a plan with no open concern is not covered; a done task whose Raw request merely mentions 'Phase N' counts that phase as built
## Interpretation
Reading 1: do T-4521, T-4530 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6756. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-4521: FIX: kith's CI workflow could not be pushed (the GitHub token has no workflow scope), so… works
- [x] T-4530: FIX: T-4524 follow-ups: plans.json is refreshed only on the steer-meter tick (about 600… works
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] T-4521: FIX: kith's CI workflow could not be pushed (the GitHub token has no workflow scope), so…
2. [x] T-4530: FIX: T-4524 follow-ups: plans.json is refreshed only on the steer-meter tick (about 600…
## Resume here
<!-- auto -->
- 2026-11-27T19:51:28Z steps 2/2 done
- git: foreman/T-6756; 9 uncommitted: CHANGELOG.md, MASTER.md, docs/map/ops-3.md, plugin/lib/sampo/concerns.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/release.py, plugin/tests/test_drive_plan_left.py, plugin/tests/test_push_scope.py
- touched since last checkpoint: plugin/lib/sampo/release.py, plugin/lib/sampo/core.py, CHANGELOG.md, MASTER.md, plugin/lib/sampo/concerns.py, plugin/lib/sampo/hooks.py, plugin/tests/test_drive_plan_left.py, plugin/tests/test_push_scope.py, docs/map/ops-3.md
## Docs impact
## Verification evidence
- (step 1) `cd plugin/tests && PYTHONPATH=../lib:. python3 -m unittest test_push_scope` → exit 0 · Ran 3 tests in 0.000s / OK [ran] [tree 08775ac2d687] [world c30dcdb9a4] (2026-11-27T08:23:43Z)
- (step 2) `cd plugin/tests && PYTHONPATH=../lib:. python3 -m unittest test_drive_plan_left.PlanNamedBy test_drive_plan_left` → exit 0 · Ran 15 tests in 7.890s / OK [ran] [tree 08775ac2d687] [world c30dcdb9a4] (2026-11-27T08:23:51Z)
- (ac 1) `cd plugin/tests && PYTHONPATH=../lib:. python3 -m unittest test_push_scope` → exit 0 · Ran 3 tests in 0.000s / OK [ran] [tree 08775ac2d687] [world c30dcdb9a4] (2026-11-27T08:24:12Z)
- (ac 2) `cd plugin/tests && PYTHONPATH=../lib:. python3 -m unittest test_drive_plan_left` → exit 0 · Ran 12 tests in 7.359s / OK [ran] [tree 08775ac2d687] [world c30dcdb9a4] (2026-11-27T08:24:20Z)
- (step 1) `PYTHONPATH=plugin/lib:plugin/tests python3 -m unittest test_push_scope` → exit 0 · Ran 3 tests in 0.000s / OK [ran] [tree 08775ac2d687] [world c30dcdb9a4] (2026-11-27T08:31:56Z)
- (step 2) `PYTHONPATH=plugin/lib:plugin/tests python3 -m unittest test_drive_plan_left` → exit 0 · Ran 12 tests in 5.760s / OK [ran] [tree 08775ac2d687] [world c30dcdb9a4] (2026-11-27T08:32:03Z)
- `PYTHONPATH=plugin/lib:plugin/tests python3 -m unittest test_drive_plan_left` → ✗ exit 1 · Ran 12 tests in 8.142s / FAILED (failures=1, errors=2) (start tree + this task's tests) [ran] [tree 08775ac2d687] [world c30dcdb9a4] (2026-11-27T08:32:20Z)
- `PYTHONPATH=plugin/lib:plugin/tests python3 -m unittest test_drive_plan_left` → exit 0 · Ran 12 tests in 7.588s / OK [ran] [tree 08775ac2d687] [world c30dcdb9a4] (2026-11-27T08:32:20Z)
- (ac 1) `PYTHONPATH=plugin/lib:plugin/tests python3 -m unittest test_push_scope` → 3 tests OK: a missing workflow scope is a needs-you line with the gh auth refresh command; other refusals stay plain (2026-11-27T08:32:24Z)
- (ac 2) `PYTHONPATH=plugin/lib:plugin/tests python3 -m unittest test_drive_plan_left` → 12 tests OK; on base 78b719df9 the new plan tests fail (proved) (2026-11-27T08:32:24Z)
- (audit self) `red→green: test_push_scope and test_drive_plan_left pass with the change (15 tests); the plan-test set fails on base 78b719df9 (1 failure, 2 errors) (sampo task prove). test_hooks: 8 failures identical on base 78b719df9, pre-existing (decision recorded); DurableWrites error under the full-run load only, passes alone` → no findings [tree 08775ac2d687] (2026-11-27T08:32:34Z)
- (audit self) `red→green: test_push_scope and test_drive_plan_left pass with the change (15 tests); the plan-test set fails on base 78b719df9 (sampo task prove). test_hooks: 8 failures identical on base 78b719df9, pre-existing (decision recorded); DurableWrites error under the full-run load only, passes alone` → no findings [tree 08775ac2d687] (2026-11-27T08:32:59Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 3c0bb951a9b3] (2026-11-27T08:37:40Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 9fc6b0104ab4] (2026-11-27T08:43:00Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 9fc6b0104ab4] (2026-11-27T08:43:00Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 9fc6b0104ab4] (2026-11-27T16:34:50Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 9fc6b0104ab4] (2026-11-27T16:34:51Z)
- (step 1) `cd plugin/tests && PYTHONPATH=../lib:. python3 -m unittest test_push_scope 2>&1 | tail -3` → exit 0 · Ran 11 tests in 0.181s / OK [ran] [tree 267382905895] [world c30dcdb9a4] (2026-11-27T19:52:29Z)
- (step 2) `cd plugin/tests && PYTHONPATH=../lib:. python3 -m unittest test_drive_plan_left 2>&1 | tail -3` → exit 0 · Ran 24 tests in 8.175s / OK [ran] [tree 267382905895] [world c30dcdb9a4] (2026-11-27T19:52:38Z)
- (step 1) `cd plugin/tests && PYTHONPATH=../lib:. python3 -m unittest test_push_scope.PushHeld test_push_scope.HeldLine 2>&1 | tail -3` → ✗ exit 1 · Ran 6 tests in 0.281s / FAILED (errors=5) (start tree + this task's tests) [ran] [tree 267382905895] [world c30dcdb9a4] (2026-11-27T19:52:45Z)
- (step 1) `cd plugin/tests && PYTHONPATH=../lib:. python3 -m unittest test_push_scope.PushHeld test_push_scope.HeldLine 2>&1 | tail -3` → exit 0 · Ran 6 tests in 0.139s / OK [ran] [tree 267382905895] [world c30dcdb9a4] (2026-11-27T19:52:45Z)
- (step 2) `cd plugin/tests && PYTHONPATH=../lib:. python3 -m unittest test_drive_plan_left 2>&1 | tail -3` → ✗ exit 1 · FAILED (failures=3, errors=11) / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-3996191-wpum_9nc/.runlock' mode='w' encoding='UTF-8'> (start tree + this task's tests) [ran] [tree 267382905895] [world c30dcdb9a4] (2026-11-27T19:53:04Z)
- (step 2) `cd plugin/tests && PYTHONPATH=../lib:. python3 -m unittest test_drive_plan_left 2>&1 | tail -3` → exit 0 · Ran 24 tests in 7.477s / OK [ran] [tree 267382905895] [world c30dcdb9a4] (2026-11-27T19:53:04Z)
- (audit self) `self: re-read the diff after the last change; push refusal is held in meta and cleared only by a landed push carrying the refused sha (equal or ancestor), held line shown in state and statusline; plans.json writes under c.lock, message entries deduped per doc, non-string/list/symlink plan inputs ignored; worker prompts write no plan list. Focused suites: test_push_scope and test_drive_plan_left OK; related modules: 67 failures + 1 error, the same set as base 78b719df9 except 4 Stop/drive tests that pass alone (load-sensitive)` → no findings [tree 267382905895] (2026-11-27T20:27:20Z)
- (audit self) `self: re-read the diff after the last change; push refusal is held in meta and cleared only by a landed push carrying the refused sha (equal or ancestor), held line shown in state and statusline; plans.json writes under c.lock, message entries deduped per doc, non-string/list/symlink plan inputs ignored; worker prompts write no plan list. Focused suites test_push_scope and test_drive_plan_left OK (11 and 24 tests); prove shows red without and green with the change` → no findings [tree 267382905895] (2026-11-27T20:27:49Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 267382905895] (2026-11-27T20:39:53Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 267382905895] (2026-11-27T20:39:54Z)
## Log
- 2026-11-26T01:51:01Z created
- 2026-11-27T04:32:14Z planning pass: scope .github/workflows/test.yml, .github/workflows/pages.yml
- 2026-11-27T08:17:41Z lane: ~/.claude/foreman.lanes/T-6756 on foreman/T-6756
- 2026-11-27T08:17:57Z focused
- 2026-11-27T08:17:57Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-11-27T08:19:13Z focused
- 2026-11-27T08:21:01Z set scope=['.github/workflows/test.yml', '.github/workflows/pages.yml', 'plugin/lib/sampo/concerns.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/release.py', 'plugin/tests/test_drive_plan_left.py', 'plugin/tests/test_push_scope.py']
- 2026-11-27T08:21:02Z scope widened: the batch's code is plugin/lib/sampo/{concerns,hooks,release}.py (T-4530 plans.json, T-4521 push scope refusal); the planned workflow files hold no such code
- 2026-11-27T08:33:07Z affected tests waived: the affected set is 142 test files (~5059 s on 2 workers, over the 1500 s close limit); the lane train runs the full gate on merge, and the targeted suites above pass
- 2026-11-27T08:33:10Z done
- 2026-11-27T08:33:19Z committed 84e210e47 (6 files)
- 2026-11-27T08:33:42Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T19:52:14Z scope widened: docs/map/ops-3.md edited, the map line that said plans.json is written only by the steer tick; the prompt hook now writes it too (T-6756)
- 2026-11-27T19:52:18Z scope widened: CHANGELOG.md (the Everything-else line), MASTER.md (the Plan left entry), plugin/lib/sampo/core.py (_push_held: the held line on state, render and statusline), docs/map/ops-3.md: each is the text or surface the fix changes (T-6756)
- 2026-11-27T20:27:12Z set scope=['.github/workflows/test.yml', '.github/workflows/pages.yml', 'plugin/lib/sampo/concerns.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/release.py', 'plugin/tests/test_drive_plan_left.py', 'plugin/tests/test_push_scope.py', 'CHANGELOG.md', 'MASTER.md', 'docs/map/ops-3.md']
- 2026-11-27T20:28:03Z affected tests waived: the affected set is 66% of the suite (204 of 738 files, ~14000 s): a worker lane does not run the full gate; the land train runs it once on this tree, and the related modules were run here (67 failure
- 2026-11-27T20:28:08Z done
- 2026-11-27T20:28:15Z committed 604d19057 (9 files)
- 2026-11-27T20:36:30Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T20:38:30Z merged foreman/T-6756 in merge train
- 2026-11-27T20:38:32Z lane removed: ~/.claude/foreman.lanes/T-6756
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-7026 [FEATURE M, active, 6 steps] Local models build real lanes in shadow, one local-vs-Claude parity record, and the site shows the measured results
- T-6616 [RESEARCH M, blocked, 6 steps] Batch: Improve the hooks: sampo mission + samp…; Improve fm code: sampo mission + sampo …; Improve fm: sampo mission + …
- T-6626 [FIX M, done, 8 steps] Batch: Guard over-refusal: a fed python heredo…; The edit guard reads a comparison insid…; FIX: the guard calls a read-… — lesson: a proof …
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- similar past tasks were M: consider --tier M
- likely tests for the scope: plugin/tests/test_ci_matrix.py, plugin/tests/test_ci_shards.py, plugin/tests/test_docs.py, plugin/tests/test_exam.py, plugin/tests/test_macos_portable.py, plugin/tests/test_scene.py, plugin/tests/tes…
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Files touched
- plugin/lib/sampo/concerns.py
- plugin/lib/sampo/hooks.py
- plugin/lib/sampo/release.py
- plugin/tests/test_push_scope.py
- plugin/tests/test_drive_plan_left.py
- CHANGELOG.md
- plugin/lib/sampo/core.py
- MASTER.md
- docs/map/ops-3.md
