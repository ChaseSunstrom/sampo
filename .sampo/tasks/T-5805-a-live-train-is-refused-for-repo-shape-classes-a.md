---
id: T-5805
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T09:58:04Z
updated: 2026-11-22T20:01:26Z
builder_model: haiku
base: a8dbf161c34e2fb0fde52e4b81be8a6b114137c7
base_tree: 3d07ae8f0cd5eb9b24ae4fbf303148bc75613605
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-22T09:58:48Z
plan0_scope: []
pilot_for: 2026-11-22T10:03:41Z
pilot_kind: resolve
resolves: [uncommitted@2026-11-22T18:09:35Z, uncommitted@2026-11-22T18:10:52Z]
resolve_reported: cap
recoveries: [uncommitted@2026-11-22T18:58:39Z]
builder: 2026-11-22T18:58:40Z
builder_proc: archbox-hardened|pid:[4026531836]|1917135|243432
ptier: risky
ptier_why: sensitive: exec(, sha1(
verified: strong
---
# A live train is refused for repo-shape classes already red on trunk: _live_shape (T-5590) judges the merged tree alone, so one shape red on trunk stops every train and the land drains its leftovers instead (nothing landed 02:00-04:00 on 2026-11-22)
## Raw request
> A live train is refused for repo-shape classes already red on trunk: _live_shape (T-5590) judges the merged tree alone, so one shape red on trunk stops every train and the land drains its leftovers instead (nothing landed 02:00-04:00 on 2026-11-22)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] a live train whose merged tree is red only on repo-shape classes that are red on its base lands, and the base's red classes are named once with an express FIX filed for them; a class red on the merged tree but green on the base still refuses the train — verify with `python3 plugin/tests/run.py test_lane_train -k shape_base`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: a base red on one shape class plus a lane that adds nothing new lands; a lane that adds a new red class is refused; then in _live_shape run the base's shape only when the merged tree is red (cache the base verdict per base sha in meta), refuse only for classes not red on the base, and file one express trunk-red FIX via capture_once keyed on the class set
## Resume here
## Docs impact
none: internal train gate, no doc names _live_shape
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lane_train -k shape_base` → exit 0 · Ran 2 tests in 3.6s (2 jobs, 16 at a time; slowest: Train.test_live_land_shape_base_red_lands_a_batch_red_only_where_its_base_is_and_refuses_a_new_class 2s, Train.test_live_shape_base_red_classes_do_not_stop_a_train_only_new_ones_do 0s; cpu 2.0 s) / OK [ran] [tree 432bcefbd614] [world c30dcdb9a4] (2026-11-22T10:01:30Z)
- `python3 plugin/tests/run.py test_lane_train -k shape_base` → ✗ exit 1 · Ran 2 tests in 9.6s (2 jobs, 16 at a time; slowest: Train.test_live_land_shape_base_red_lands_a_batch_red_only_where_its_base_is_and_refuses_a_new_class 1s, Train.test_live_shape_base_red_classes_do_not_stop_a_train_only_new_ones_do 0s; cpu 6.0 s) / FAILED (2 classes: test_lane_train.Train.test_live_land_shape_base_red_lands_a_batch_red_only_where_its_base_is_and_refuses_a_new_class, test_lane_train.Train.test_live_shape_base_red_classes_do_not_stop_a_train_only_new_ones_do) (start tree + this task's tests) [ran] [tree 432bcefbd614] [world c30dcdb9a4] (2026-11-22T10:01:45Z)
- `python3 plugin/tests/run.py test_lane_train -k shape_base` → exit 0 · Ran 2 tests in 3.8s (2 jobs, 16 at a time; slowest: Train.test_live_land_shape_base_red_lands_a_batch_red_only_where_its_base_is_and_refuses_a_new_class 2s, Train.test_live_shape_base_red_classes_do_not_stop_a_train_only_new_ones_do 0s; cpu 2.1 s) / OK [ran] [tree 432bcefbd614] [world c30dcdb9a4] (2026-11-22T10:01:45Z)
- (audit intent) `read the diff and ran test_lane_train -k shape_base` → pass: a live train lands past repo-shape classes already red on its base and refuses only new ones [tree 432bcefbd614] (2026-11-22T10:05:56Z)
- (audit adversary) `tried no base verdict, a cut base run, and a merge adding a new class` → pass: no base verdict forgives nothing; a class the merge adds still refuses [tree 432bcefbd614] (2026-11-22T10:05:57Z)
- (audit edge) `checked the cache key and cleanup paths` → pass: base verdict cached per sha in meta; scratch worktree removed in finally; a failed capture never changes the verdict [tree 432bcefbd614] (2026-11-22T10:05:57Z)
- (audit operator) `read the capture path` → pass: one urgent trunk-red FIX keyed on the sorted class set, so a set is asked once [tree 432bcefbd614] (2026-11-22T10:05:57Z)
- (audit maintainer) `read the call site and docstrings` → pass: _run passes p, main, base; old single-arg callers keep the old behaviour [tree 432bcefbd614] (2026-11-22T10:05:57Z)
- `.venv/bin/python -m unittest plugin.tests.test_lane_train -k live_shape -k shape_base_red` → ✗ exit 127 · bash: line 1: .venv/bin/python: No such file or directory (start tree + this task's tests) [ran] [tree 432bcefbd614] [world c30dcdb9a4] (2026-11-22T18:10:04Z)
- `.venv/bin/python -m unittest plugin.tests.test_lane_train -k live_shape -k shape_base_red` → ✗ exit 127 · bash: line 1: .venv/bin/python: No such file or directory [ran] [tree 432bcefbd614] [world c30dcdb9a4] (2026-11-22T18:10:04Z)
- `python3 -m unittest plugin.tests.test_lane_train -k live_shape -k shape_base_red` → ✗ exit 1 · Ran 3 tests in 26.9s (3 jobs, 16 at a time; slowest: Train.test_live_land_shape_base_red_lands_a_batch_red_only_where_its_base_is_and_refuses_a_new_cl … n.test_live_shape_runs_the_repo_shape_classes_once_and_only_on_a_sampo_tree 1s; cpu 6.5 s; waited 7 s of 27 s wall for a slot (25%), 11 s summed over jobs; left free slots to others: a priority run 3 s of 27 s wall) / FAILED (2 classes: test_lane_train.Train.test_live_land_shape_base_red_lands_a_batch_red_only_where_its_base_is_and_refuses_a_new_class, test_lane_train.Train.test_live_shape_base_red_classes_do_not_stop_a_train_only_new_ones_do) (start tree + this task's tests) [ran] [tree 432bcefbd614] [world c30dcdb9a4] (2026-11-22T18:10:39Z)
- `python3 -m unittest plugin.tests.test_lane_train -k live_shape -k shape_base_red` → exit 0 · Ran 3 tests in 3.6s (3 jobs, 16 at a time; slowest: Train.test_live_land_shape_base_red_lands_a_batch_red_only_where_its_base_is_and_refuses_a_new_class 1s, Train.test_live_shape_base_red_classes_do_not_stop_a_train_only_new_ones_do 1s, Train.test_live_shape_runs_the_repo_shape_classes_once_and_only_on_a_sampo_tree 0s; cpu 2.3 s) / OK [ran] [tree 432bcefbd614] [world c30dcdb9a4] (2026-11-22T18:10:39Z)
- (ac 1) `python3 plugin/tests/run.py test_lane_train -k shape_base` → exit 0 · Ran 2 tests in 3.4s (2 jobs, 16 at a time; slowest: Train.test_live_land_shape_base_red_lands_a_batch_red_only_where_its_base_is_and_refuses_a_new_class 2s, Train.test_live_shape_base_red_classes_do_not_stop_a_train_only_new_ones_do 0s; cpu 2.3 s) / OK [ran] [tree 126b103cc2cc] [world c30dcdb9a4] (2026-11-22T19:21:00Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip )` → as recorded before the merge, after lane tip [tree 126b103cc2cc] (2026-11-22T19:21:00Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip )` → as recorded before the merge, after lane tip [tree 126b103cc2cc] (2026-11-22T19:21:00Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip )` → as recorded before the merge, after lane tip [tree 126b103cc2cc] (2026-11-22T19:21:00Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip )` → as recorded before the merge, after lane tip [tree 126b103cc2cc] (2026-11-22T19:21:00Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip )` → as recorded before the merge, after lane tip [tree 126b103cc2cc] (2026-11-22T19:21:00Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip )` → as recorded before the merge, after lane tip [tree 126b103cc2cc] (2026-11-22T19:21:00Z)
## Log
- 2026-11-22T09:58:04Z created
- 2026-11-22T09:58:11Z set priority=urgent
- 2026-11-22T09:58:21Z criterion 1 verify: `python3 plugin/tests/run.py test_live_train -k shape_base` → `python3 plugin/tests/run.py test_lane_train -k shape_base`
- 2026-11-22T09:58:28Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5805.builder.md
- 2026-11-22T09:58:48Z focused
- 2026-11-22T09:58:48Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-22T10:03:42Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught
- 2026-11-22T18:09:47Z focused
- 2026-11-22T18:10:56Z focused
- 2026-11-22T18:11:19Z lane pilot: lane pilot resolve gave up on the stopped lane after 2 tries: the lane waits for a person
- 2026-11-22T18:58:39Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-ae21f56abbf6c5b25 removed, work kept on worktree-agent-ae21f56abbf6c5b25 — recovery 1 of 2: process ended with work uncommitted
- 2026-11-22T18:58:40Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5805.builder.md
- 2026-11-22T19:21:03Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T19:21:12Z done
- 2026-11-22T19:21:12Z land: close commit pending
- 2026-11-22T20:01:14Z committed 953bbaf40 (1 file)
- 2026-11-22T20:01:26Z land: close committed
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5590 [FEATURE S, active, 3 steps] Catch it earlier (T-5506): the live train lands lanes without the repo-shape classes…
- T-5506 [FIX M, done, 3 steps] Trunk is red in five places, which makes every lane's run noisy and starts bisects:… — lesson: A red trunk class that every builder notices…
- T-5518 [FIX M, done, 3 steps] FIX: one red behind-verify whose automatic revert conflicted stopped every land for… — lesson: A gate that blocks all work must be able to …
- decision 2026-11-18: [confidence: 85%] [revisit: after 2026-11-19] Land the backlog in hand trains of about 20 lanes, each after one repo-shape run on a merge of all its…
- similar past tasks were M: consider --tier M
## Close fields
CHANGELOG: A live train now lands past repo-shape classes already red on its base, files one express trunk-red FIX for them, and still refuses a class the merge itself turns red (T-5805).
TITLE: Live train forgives repo-shape classes red on its base (T-5805)
LESSON: A gate that judges a merged tree alone makes one red on trunk stop every landing; compare against the base and refuse only what the change adds.
NUMBERS: none: a gate-logic fix, no metric moved
DOCS: none: internal train gate, no doc names _live_shape
WHY-NOT-CAUGHT: T-5590's test only covered a green base, so a red-base trunk never reached _live_shape in any test
## Measurements
none: a gate-logic fix, no metric moved
## Why not caught
T-5590's test only covered a green base, so a red-base trunk never reached _live_shape in any test
## Lessons
- A gate that judges a merged tree alone makes one red on trunk stop every landing; compare against the base and refuse only what the change adds.
## Files touched
- plugin/tests/test_lane_train.py
- plugin/lib/sampo/train.py
