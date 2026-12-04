---
id: T-5848
type: PERFORMANCE
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: user
created: 2026-11-22T12:28:56Z
updated: 2026-11-22T20:00:22Z
asked: derived
builder_model: sonnet
base: 763373c9f54561e8674001fc9ec30fa9d1bc6578
base_tree: b59f4ab324c7c2bf916f5c6a1e78a7a1ddb174fd
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-22T12:29:53Z
plan0_scope: []
builder_returned: 2026-11-22T12:34:58Z
pilot_for: 2026-11-22T12:34:58Z
reviewed_tip: fdf92a347a13aa7e6fa9f085705067ac02fa0938
accepted_at: 1795350949.3
lane_stop: merged 2026-11-22T13:20:26Z
ptier: small
ptier_why: claimed S
verified: strong
unproven: [perf-typed]
---
# Live land: express lanes at the head train together uncapped, as ordinary lanes do, so an urgent lane never lands slower
## Raw request
> Live land: express lanes at the head train together uncapped, as ordinary lanes do, so an urgent lane never lands slower
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] in live mode a queue of 20 express lanes at the head trains as one train, not three of 8; gated mode is unchanged (an express --first lane trains alone); an explicit --batch still caps — verify with `python3 plugin/tests/run.py test_express_lane test_train`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] train.py _land_trains cut: in live mode take every leading express lane (the batch arg still caps when given explicitly with --batch), with a test of 20 express lanes in one train and the gated case unchanged
## Resume here
## Docs impact
none: a docstring line in train.py only
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_express_lane test_train --deadline 560` → exit 0 · Ran 187 tests in 199.2s (116 jobs, 16 at a time; slowest: ExpressLand.test_t5848_live_express_lanes_past_the_default_batch_train_as_one_train 53s, TrunkMoves 32s, ExpressTrainsTogether.test_express_live_train_is_capped_at_the_batch_size 23s; cpu 301.5 s; waited 144 s of 199 s wall for a slot (72%), 1653 s summed over jobs) / OK [ran] [tree 728c182f2b5a] [world c30dcdb9a4] (2026-11-22T12:34:15Z)
- (audit intent) `read the diff; test_express_lane test_train 187 OK` → pass: in live mode every leading express lane trains as one train unless --batch is given; gated mode unchanged [tree 728c182f2b5a] (2026-11-22T12:35:47Z)
- (audit adversary) `looked for a caller that relied on batch being an int in _land` → pass: land passes None to _land, _land_trains resolves the default first thing; only the live express cut reads asked_batch [tree 728c182f2b5a] (2026-11-22T12:35:47Z)
- (audit edge) `checked an explicit --batch, gated express, the restart passthrough` → pass: --batch 2 still caps (existing test); gated express trains alone (new test); the execv restart still forwards --batch [tree 728c182f2b5a] (2026-11-22T12:35:47Z)
- (audit operator) `checked what a big express train costs` → pass: one gate instead of seven for 54 head express lanes; a red one is bisected as any train [tree 728c182f2b5a] (2026-11-22T12:35:47Z)
- (audit maintainer) `read the cut expression and docstrings` → pass: asked_batch named for what it is; is_express docstring updated [tree 728c182f2b5a] (2026-11-22T12:35:47Z)
- (ac 1) `python3 plugin/tests/run.py test_express_lane test_train` → exit 0 · Ran 259 tests in 146.4s (143 jobs, 16 at a time; slowest: PipelineLanesTrainFirst 105s, TrunkMoves 31s, ExpressLand.test_t5848_live_express_lanes_past_the_default_batch_train_as_one_train 24s; cpu 418.4 s; waited 34 s of 146 s wall for a slot (23%), 82 s summed over jobs; left free slots to others: fair share 4 s of 146 s wall) / OK [ran] [tree cbc47aa616b4] [world c30dcdb9a4] (2026-11-22T19:49:37Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fdf92a347)` → as recorded before the merge, after lane tip fdf92a347 [tree cbc47aa616b4] (2026-11-22T19:49:37Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fdf92a347)` → as recorded before the merge, after lane tip fdf92a347 [tree cbc47aa616b4] (2026-11-22T19:49:37Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fdf92a347)` → as recorded before the merge, after lane tip fdf92a347 [tree cbc47aa616b4] (2026-11-22T19:49:37Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fdf92a347)` → as recorded before the merge, after lane tip fdf92a347 [tree cbc47aa616b4] (2026-11-22T19:49:37Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fdf92a347)` → as recorded before the merge, after lane tip fdf92a347 [tree cbc47aa616b4] (2026-11-22T19:49:37Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fdf92a347)` → as recorded before the merge, after lane tip fdf92a347 [tree cbc47aa616b4] (2026-11-22T19:49:37Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fdf92a347)` → as recorded before the merge, after lane tip fdf92a347 [tree 41d53b355d33] (2026-11-22T19:49:57Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fdf92a347)` → as recorded before the merge, after lane tip fdf92a347 [tree 41d53b355d33] (2026-11-22T19:49:57Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fdf92a347)` → as recorded before the merge, after lane tip fdf92a347 [tree 41d53b355d33] (2026-11-22T19:49:57Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fdf92a347)` → as recorded before the merge, after lane tip fdf92a347 [tree 41d53b355d33] (2026-11-22T19:49:57Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fdf92a347)` → as recorded before the merge, after lane tip fdf92a347 [tree 41d53b355d33] (2026-11-22T19:49:57Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip fdf92a347)` → as recorded before the merge, after lane tip fdf92a347 [tree 41d53b355d33] (2026-11-22T19:49:57Z)
## Log
- 2026-11-22T12:28:56Z created
- 2026-11-22T12:29:22Z set priority=urgent
- 2026-11-22T12:29:31Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5848.builder.md
- 2026-11-22T12:29:53Z focused
- 2026-11-22T12:29:53Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-22T12:34:58Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-22T13:20:26Z merged worktree-agent-a00fea6ee9f5d404e in merge train
- 2026-11-22T19:49:41Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T19:50:03Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T19:50:07Z done
- 2026-11-22T19:50:07Z land: close commit pending
- 2026-11-22T20:00:21Z committed e7c997f54 (1 file)
- 2026-11-22T20:00:22Z land: close committed
- 2026-11-22T20:00:22Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a00fea6ee9f5d404e
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5534 [PERFORMANCE S, active, 3 steps] Express lanes at the head of a land train together as one batch, not one train each: six…
- T-5726 [PERFORMANCE M, done, 2 steps] In live landing mode, express lanes (performance, security, urgent) train together in… — lesson: "Goes first" and "goes alone" are …
- T-5023 [FEATURE M, done, 2 steps] Express lane: a perf or safety lane trains alone ahead of the other queued lanes (slice of T-4310) — lesson: A priority that only sorts…
- decision 2026-11-16: [costly] T-4758 (unread scripts refused) may land: on its current head the guard reads all 726 real scripts on this machine and 381 user-owned ones …
- similar past tasks were M: consider --tier M
## Close fields
CHANGELOG: A live land trains every express lane at the head as one train, capped only by an explicit --batch, so fifty-four urgent lanes no longer take seven gates (T-5848).
TITLE: Live express lanes train uncapped (T-5848)
LESSON: A default that stands in for the user's choice must stay distinguishable from it: resolve None late, so a cap can apply only when it was asked for.
NUMBERS: gates for 54 head express lanes in live mode: 7 → 1 (cut logic; 9 express lanes in one train in the new test)
DOCS: none: a docstring line in train.py only
## Measurements
gates for 54 head express lanes in live mode: 7 → 1 (cut logic; 9 express lanes in one train in the new test)
## Lessons
- A default that stands in for the user's choice must stay distinguishable from it: resolve None late, so a cap can apply only when it was asked for.
## Files touched
- plugin/tests/test_express_lane.py
- plugin/lib/sampo/train.py
