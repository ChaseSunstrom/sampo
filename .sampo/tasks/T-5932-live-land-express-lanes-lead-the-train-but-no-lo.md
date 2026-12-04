---
id: T-5932
type: PERFORMANCE
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-22T18:48:09Z
updated: 2026-11-22T20:01:01Z
asked: derived
base: fb3ffa186cbdeed5a4e28d1b7799fe091a65b8f7
base_tree: 126b103cc2ccbb7026b0a4aa7f1c284c579e189b
predict_minutes: 20
predict_attempts: 1
plan0_at: 2026-11-22T18:48:12Z
plan0_scope: []
builder_model: sonnet
pilot_for: 2026-11-22T19:18:34Z
review_tree: f19cadb569d6
changes_asked: a3eca16b1821f98c5
changes_asked_at: 2026-11-22T19:15:15Z
changes_asked_tree: 0d728ca401e8
builder_returned: 2026-11-22T19:18:34Z
reviewed_tip: 9c10106f4cf9bc1b2111e40768eac54d1e70ac25
ptier: small
ptier_why: claimed S
accepted_at: 1795375123.8
lane_stop: merged 2026-11-22T19:27:30Z
verified: strong
unproven: [docs, perf-typed]
---
# Live land: express lanes lead the train but no longer train alone; the train fills with ordinary lanes up to the batch, so express arrivals and restarts on new code can't starve the ordinary queue
## Raw request
> Live land: express lanes lead the train but no longer train alone; the train fills with ordinary lanes up to the batch, so express arrivals and restarts on new code can't starve the ordinary queue
## Interpretation
12:08-12:47 today the land ran one 1-3 lane express train per land run, restarted on new code after each, and 24 accepted ordinary lanes never trained; each train ran a full test-suite gate (CPU at 100%) for one to three lanes
## Assumptions (confidence)
## Acceptance criteria
- [x] in live mode a train whose head is express takes the ordinary lanes behind it up to the batch (default 8) in the same train, express first; a train of express lanes only happens when no ordinary lane is ready — verify with `python3 plugin/tests/run.py test_train -k Express`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: a live land with 2 express and 5 ordinary ready lanes runs one train of 7 (express first); with --batch 4 it runs 4 then 3; then change the cut at train.py:~4100 (cut = len(ready)/asked_batch in live mode regardless of the head)
## Resume here
## Docs impact
docs/map/files-lib-6.md (the express-lane line)
## Verification evidence
- (audit intent) `fm-reviewer haiku full read + 2 delta reads to c618cc11f; round 3 (docs+test) read by the lead` → met: express lanes lead one live train filled with ordinary lanes, default uncapped (decision logged), explicit --batch reserves an ordinary slot, --batch 1 strict priority documented and pinned [tree 384c009a78b5] (2026-11-22T19:18:41Z)
- (audit adversary) `fm-reviewer haiku` → ok: no gate bypass; a lane's self-labelled type/priority deciding express is pre-existing and documented [tree 384c009a78b5] (2026-11-22T19:18:41Z)
- (audit self) `read the three rounds' diffs and tests` → ok: the queue is partitioned with no lane lost or doubled; gated mode unchanged [tree 384c009a78b5] (2026-11-22T19:18:42Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k Express` → exit 0 · Ran 9 tests in 14.8s (9 jobs, 16 at a time; slowest: ExpressTrainsTogether.test_express_live_default_batch_does_not_cap_the_train 13s, ExpressTrainsTogether.test_express_live_train_of_an_explicit_batch_4_runs_4_then_3 13s, ExpressTrainsTogether.test_express_live_train_fills_with_the_ordinary_lanes_up_to_the_batch 12s; cpu 57.3 s) / OK [ran] [tree a42f1fde24f3] [world c30dcdb9a4] (2026-11-22T19:33:30Z)
- (step 1) `python3 plugin/tests/run.py test_train -k Express` → exit 0 · Ran 9 tests in 14.8s (9 jobs, 16 at a time; slowest: ExpressTrainsTogether.test_express_live_default_batch_does_not_cap_the_train 13s, ExpressTrainsTogether.test_express_live_train_of_an_explicit_batch_4_runs_4_then_3 13s, ExpressTrainsTogether.test_express_live_train_fills_with_the_ordinary_lanes_up_to_the_batch 12s; cpu 57.3 s) / OK [ran] [tree a42f1fde24f3] [world c30dcdb9a4] (2026-11-22T19:33:30Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9c10106f4)` → as recorded before the merge, after lane tip 9c10106f4 [tree a42f1fde24f3] (2026-11-22T19:33:30Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9c10106f4)` → as recorded before the merge, after lane tip 9c10106f4 [tree a42f1fde24f3] (2026-11-22T19:33:30Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 9c10106f4)` → as recorded before the merge, after lane tip 9c10106f4 [tree a42f1fde24f3] (2026-11-22T19:33:30Z)
## Log
- 2026-11-22T18:48:09Z created
- 2026-11-22T18:48:12Z focused
- 2026-11-22T18:48:12Z predicted from its closes: 20 min, 1 attempt(s)
- 2026-11-22T18:48:42Z set priority=urgent
- 2026-11-22T18:48:47Z set status=planned
- 2026-11-22T18:48:49Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5932.builder.md
- 2026-11-22T18:48:58Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a06061ce778fbb24f: its start point is now this checkout's (was a4f64bcec); work done in the other is not in this diff
- 2026-11-22T18:48:58Z focused
- 2026-11-22T18:54:52Z steer: T-5857 (cdfe90c97, parked 10:14 on a train.py conflict) is the same fix; this lane ports it onto trunk; drop T-5857 as superseded when this lands
- 2026-11-22T19:04:24Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-22T19:07:34Z steer/decision: AC1's 'default 8' was the lead's error; live default stays uncapped per T-5444 (one train for all, gate cost is size-independent); explicit --batch caps and reserves one ordinary slot
- 2026-11-22T19:13:49Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T19:18:34Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, lenses)
- 2026-11-22T19:27:30Z merged worktree-agent-a06061ce778fbb24f in merge train
- 2026-11-22T19:33:33Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T19:33:38Z done
- 2026-11-22T19:33:38Z land: close commit pending
- 2026-11-22T20:01:00Z committed c131c32a5 (1 file)
- 2026-11-22T20:01:01Z land: close committed
- 2026-11-22T20:01:01Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a06061ce778fbb24f
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5857 [PERFORMANCE M, active, 2 steps] Live land: express lanes lead one train with the ordinary lanes instead of a train of their own (ordinary lanes starved behind si…
- T-5023 [FEATURE M, done, 2 steps] Express lane: a perf or safety lane trains alone ahead of the other queued lanes (slice of T-4310) — lesson: A priority that only sorts…
- T-5534 [PERFORMANCE S, dropped, 3 steps] Express lanes at the head of a land train together as one batch, not one train each: six…
- decision 2026-11-19: [revisited: still holds: train 5 (42 lanes) gated for 6 h at load 26-60 and is merging; train 6 is three trains of 18, 21 and 26 lanes, infra first …
- similar past tasks were M: consider --tier M
## Close fields
CHANGELOG: A live land trains the express lanes and the ordinary ready lanes as one train, express first, up to an explicit --batch (the default does not cap it), so express arrivals and restarts on new code no longer starve the ordinary queue; gated mode keeps express lanes alone; supersedes T-5857 (T-5932).
TITLE: Live land: express lanes lead one train filled with the ordinary lanes (T-5932)
LESSON: A live train's gate costs the same whatever its size, so priority belongs in the merge order, not in separate small trains that starve the rest.
NUMBERS: none: a scheduling rule, pinned by the train-shape tests
DOCS: docs/map/files-lib-6.md (the express-lane line)
LENSES: cost: no new calls, one slice and min per train; error: fails closed, the cut is at least 1 and at most len(ready); races: none, ready is the land's own list; test: test_train.ExpressTrainsTogether.test_express_live_train_of_an_explicit_batch_4_runs_4_then_3 fails without the change; input: lane ids and types from briefs only
## Measurements
none: a scheduling rule, pinned by the train-shape tests
## Lessons
- A live train's gate costs the same whatever its size, so priority belongs in the merge order, not in separate small trains that starve the rest.
## Files touched
- MASTER.md
- docs/map/files-lib-8.md
- plugin/lib/sampo/bisecthunk.py
- plugin/lib/sampo/callcards.py
- plugin/lib/sampo/concerns.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/fastbuild.py
- plugin/lib/sampo/find.py
- plugin/lib/sampo/hooks.py
- plugin/lib/fmkillsafe.py
- plugin/lib/sampo/killsafe.py
- plugin/lib/sampo/train.py
- plugin/tests/test_train.py
- docs/map/files-lib-6.md
- plugin/tests/test_express_lane.py
