---
id: T-5023
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-18T20:59:48Z
updated: 2026-11-30T02:52:27Z
builder_model: haiku
base: 1bf0703d1545c4d0b81cd4b15fe10d1e99ff70e5
base_tree: aaa47a933b2b5ee8ed397ca42d47fd797522de59
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-19T03:40:25Z
plan0_scope: []
reviewed_tip: 442d1dce6b617cd4416fa12a48feb392ef72af41
lane_stop_tip: 8c982b520584d985e6ab7123d3f620fc78dd5f8b
recoveries: [merge_conflict@2026-11-21T21:34:54Z, uncommitted@2026-11-22T01:13:09Z]
builder_returned: 2026-11-22T01:54:15Z
accepted_at: 1795312470.2
lane_stop: merged 2026-11-22T02:28:18Z
verified: strong
unproven: [docs]
---
# Express lane: a perf or safety lane trains alone ahead of the other queued lanes (slice of T-4310)
## Raw request
> Express lane: a perf or safety lane trains alone ahead of the other queued lanes (slice of T-4310)
## Interpretation
Reading 1 (chosen): perf/security lanes already sort first in land_key (train.py:2033) but a --first queue (every accepted lane, train.py:2998) is FIFO and batches ordinary lanes with them; express means they train next and alone. Reading 2 (ruled out): a separate express branch that skips the gate, because origin must only receive full-suite-passed heads.
## Assumptions (confidence)
## Acceptance criteria
- [x] an accepted PERFORMANCE, SECURITY or urgent lane in a land's --first queue trains next, alone as a batch of 1, ahead of earlier-queued ordinary lanes — verify with `python3 plugin/tests/run.py test_express_lane`
## Non-goals
## Approach (options → choice → why)
1) use what exists: land_key plus the jump/front logic in _land_trains (train.py:2186-2217); add is_express(b) and reorder front by it, cutting ids to the express lane alone when one leads; likely outcome: small, testable by calling the helper and a mocked land. 2) do less: only reorder, no batch of one; fails if: an express lane still waits on the batch gate of ordinary lanes. 3) new express queue file; fails if: a second queue duplicates first_ids and drifts. Choice 1 (85%): smallest change on the existing queue.
## Risks and rollback
## Execution prompt
## Steps
1. [x] add train.is_express(b) beside land_key and use it to order the --first front and cut the next train's ids in _land_trains
2. [x] tests in plugin/tests/test_express_lane.py
## Resume here
## Docs impact
none: an internal land-queue rule, no user-facing doc names it
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_express_lane` → ✗ exit 1 · Ran 5 tests in 31.9s (2 jobs, 8 at a time; slowest: ExpressLand 24s, IsExpress 0s; cpu 22.6 s) / FAILED (1 classes: test_express_lane.ExpressLand) [ran] [tree 602b8be8febe] [world c30dcdb9a4] (2026-11-19T03:41:57Z)
- (step 1) `python3 plugin/tests/run.py test_express_lane` → exit 0 · Ran 5 tests in 17.9s (5 jobs, 8 at a time; slowest: ExpressLand.test_security_and_urgent_lanes_each_train_alone_before_the_ordinary_ones 7s, ExpressLand.test_an_ordinary_first_queue_still_trains_as_one_batch 5s, ExpressLand.test_a_performance_lane_queued_last_trains_first_and_alone 5s; cpu 20.4 s; waited 6 s of 18 s wall for a slot (34%), 17 s summed over jobs; left free slots to others: a priority run 1 s of 18 s wall) / OK [ran] [tree ffa86125b2e1] [world c30dcdb9a4] (2026-11-19T03:42:22Z)
- (step 1) `python3 plugin/tests/run.py test_express_lane` → exit 0 · Ran 0 tests in 6.0s (0 jobs, 8 at a time; slowest: ; cpu 2.8 s); 6 more green in the cache / OK [ran] [tree 42d97dc3e3dc] [world c30dcdb9a4] (2026-11-19T04:08:12Z)
- (step 2) `cd ~/.claude/foreman/.claude/worktrees/wf_5b385324-e6f-6 && python3 plugin/tests/run.py test_express_lane` → exit 0 · Ran 0 tests in 2.7s (0 jobs, 8 at a time; slowest: ; cpu 2.1 s); 6 more green in the cache / OK [ran] [tree 5594a56bf914] [world c30dcdb9a4] (2026-11-19T04:08:28Z)
- (audit intent) `Compared diff with criterion; read _land_trains and first_ids; tests 1-2 fail without change` → ok: criterion met; readmit gap fixed in 27aae4dc0 [tree 5594a56bf914] (2026-11-19T04:08:29Z)
- (audit adversary) `Checked gate skip and spoofing: only batch cut and order change, train/ship untouched` → ok: no bypass; cost only, opt-in via --first [tree 5594a56bf914] (2026-11-19T04:08:29Z)
- (audit edge) `Traced first_ids, recheck, readmit, sort, restart requeue` → readmit finding fixed with test; restart requeue and newest-first order are low, accepted [tree 5594a56bf914] (2026-11-19T04:08:29Z)
- (audit operator) `Multiplied cost: one gate per express lane, opt-in per land` → ok: no always-on cost; help text nit low [tree 5594a56bf914] (2026-11-19T04:08:29Z)
- (audit maintainer) `Compared neighbours, naming, tests black-box` → ok with nits: duplicated trains() helper, low [tree 5594a56bf914] (2026-11-19T04:08:30Z)
- (audit intent) `Compared diff with criterion; read _land_trains and first_ids; tests 1-2 fail without change` → ok: criterion met; readmit gap fixed in 27aae4dc0 [tree 42d97dc3e3dc] (2026-11-19T07:00:35Z)
- (audit adversary) `Checked gate skip and spoofing: only batch cut and order change, train/ship untouched` → ok: no bypass; cost only, opt-in via --first [tree 42d97dc3e3dc] (2026-11-19T07:00:35Z)
- (audit edge) `Traced first_ids, recheck, readmit, sort, restart requeue` → readmit finding fixed with test; restart requeue and newest-first order are low, accepted [tree 42d97dc3e3dc] (2026-11-19T07:00:35Z)
- (audit operator) `Multiplied cost: one gate per express lane, opt-in per land` → ok: no always-on cost; help text nit low [tree 42d97dc3e3dc] (2026-11-19T07:00:35Z)
- (audit maintainer) `Compared neighbours, naming, tests black-box` → ok with nits: duplicated trains() helper, low [tree 42d97dc3e3dc] (2026-11-19T07:00:35Z)
- (audit intent) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer intent pass covers it: Compared the diff with the criterion: an accepted PERFORMANCE, SECURITY or urgent lane in --first trains next, alone, ahead of earlier-queued ordinary lanes. Read '_` → ok with a gap. The criterion is met on the main path. Two paths fall short: a readmitted express lane can batch (medium), and the 'earlier express stays ahead' comment is wrong (low). [tree 3a2b01b1a13f] (2026-11-19T16:51:41Z)
- (audit adversary) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer adversary pass covers it: Checked whether express status skips the gate or lets unfinished heads reach origin: only the batch cut and order change, 'train()' and 'ship' are untouched, and` → ok. No guard bypass or self-authorization. A task marked urgent or PERFORMANCE can force one gate run per lane (cost, not safety), and only when someone names it --first. [tree 3a2b01b1a13f] (2026-11-19T16:51:42Z)
- (audit edge) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer edge pass covers it: Traced 'first_ids' (read-and-empty), 'recheck', 'readmit', 'sort' (appends to the end), the restart re-queue at 2277, and the parked 'again' path (2195-2201, those ids` → changes needed. A readmitted express lane is not reordered and can batch (medium). The restart re-queue turns batched express lanes into singles (low). A newly named express lane jumps ahead of an older waiting one (low). Ordering among the express lanes named together is stable (test 2). I found no [tree 3a2b01b1a13f] (2026-11-19T16:51:42Z)
- (audit operator) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer operator pass covers it: Multiplied out the cost: each express lane costs one 'train()', so one full gate plus one 'ship(False)'; K express lanes in --first cost K gates where one batched` → ok with a nit. No always-on cost growth. The --first help is not updated (low). Restart can add unrequested single trains. [tree 3a2b01b1a13f] (2026-11-19T16:51:42Z)
- (audit maintainer) `the lane's own patch (git patch-id --stable) is unchanged by today's trunk merge, so the build-time fm-reviewer maintainer pass covers it: Compared the new code with its neighbours: the 'is_express' and 'land_key' conditions are consistent (is_express just repeats the first two terms of land_key and` → ok with nits. `trains()` is duplicated (low). The comment at 2221 states a false invariant (low). No test covers the readmit, restart or mid-run paths. [tree 3a2b01b1a13f] (2026-11-19T16:51:42Z)
- (step 2) `python3 plugin/tests/run.py test_express_lane` → ✗ exit 1 · Ran 7 tests in 126.2s (7 jobs, 16 at a time; slowest: ExpressLand.test_an_express_lane_held_by_the_recheck_and_readmitted_still_trains_alone_ahead_of_ … ses: test_express_lane.ExpressLand.test_an_express_lane_held_by_the_recheck_and_readmitted_still_trains_alone_ahead_of_the_rest, test_express_lane.ExpressLand.test_security_and_urgent_lanes_each_train_alone_before_the_ordinary_ones, test_express_lane.ExpressLand.test_an_express_lane_still_trains_alone_when_the_project_is_live, test_express_lane.ExpressLand.test_a_performance_lane_queued_last_trains_first_and_alone, test_express_lane.IsExpress) [ran] [tree 0d0d60a281e6] [world c30dcdb9a4] (2026-11-21T21:40:48Z)
- (step 2) `python3 plugin/tests/run.py test_express_lane` → exit 0 · Ran 0 tests in 5.7s (0 jobs, 16 at a time; slowest: ; cpu 3.1 s); 7 more green in the cache / OK [ran] [tree 22fa1d776403] [world c30dcdb9a4] (2026-11-22T01:22:59Z)
- (ac 1) `python3 plugin/tests/run.py test_express_lane` → exit 0 · Ran 6 tests in 58.9s (6 jobs, 16 at a time; slowest: ExpressLand.test_security_and_urgent_lanes_each_train_alone_before_the_ordinary_ones 22s, ExpressLand.test_an_express_lane_held_by_the_recheck_and_readmitted_still_trains_alone_ahead_of_the_rest 17s, ExpressLand.test_an_express_lane_still_trains_alone_when_the_project_is_live 14s; cpu 39.3 s; waited 20 s of 59 s wall for a slot (34%), 86 s summed over jobs); 1 more green in the cache / OK [ran] [tree 22fa1d776403] [world c30dcdb9a4] (2026-11-22T01:23:59Z)
- (ac 1) `python3 plugin/tests/run.py test_express_lane` → exit 0 · Ran 0 tests in 3.9s (0 jobs, 16 at a time; slowest: ; cpu 2.9 s); 12 more green in the cache / OK [ran] [tree 965ce7a1eacc] [world c30dcdb9a4] (2026-11-22T01:54:03Z)
- (audit intent) `sampo:fm-reviewer (Sonnet) + lead read of 442d1dce6` → a --first PERF/SECURITY/urgent lane trains next and alone; a restart keeps only lanes that were express from --first [tree 965ce7a1eacc] (2026-11-22T01:54:28Z)
- (audit edge) `sampo:fm-reviewer + builder tests` → restart carry tested with _code_stamp forced (fails without the fix); re-entry via moved/again and a red express train tested; a bad carry file reads as empty [tree 965ce7a1eacc] (2026-11-22T01:54:28Z)
- (ac 1) `python3 plugin/tests/run.py test_express_lane` → exit 0 · Ran 12 tests in 30.0s (12 jobs, 16 at a time; slowest: ExpressLand.test_an_express_lane_held_by_the_recheck_and_readmitted_still_trains_alone_ahead_of_the_rest 14s, ExpressLand.test_an_express_lane_parked_on_a_conflict_trains_alone_when_its_tip_moves_past_it 12s, ExpressLand.test_security_and_urgent_lanes_each_train_alone_before_the_ordinary_ones 12s; cpu 59.6 s; waited 14 s of 30 s wall for a slot (46%), 57 s summed over jobs) / OK [ran] [tree 4e175067f709] [world c30dcdb9a4] (2026-11-22T02:33:07Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 442d1dce6)` → as recorded before the merge, after lane tip 442d1dce6 [tree 4e175067f709] (2026-11-22T02:33:07Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 442d1dce6)` → as recorded before the merge, after lane tip 442d1dce6 [tree 4e175067f709] (2026-11-22T02:33:07Z)
## Log
- 2026-11-18T20:59:48Z created
- 2026-11-18T21:00:13Z criterion 1 verify: `placeholder` → `python3 plugin/tests/run.py test_express_lane`
- 2026-11-19T03:40:08Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5023.builder.md
- 2026-11-19T03:40:25Z focused
- 2026-11-19T03:40:25Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-19T03:57:27Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-19T12:53:13Z builder_returned set by hand: its workflow agent returned long ago (lane clean, last commit 525 min old); lane accept can't say so for a wf lane until T-5359 lands
- 2026-11-19T16:51:43Z check started on 8c982b520 (pid 972040, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-5023.log)
- 2026-11-19T16:51:43Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T22:36:12Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-21T21:22:29Z land: parked: conflicts with foreman/build: plugin/lib/sampo/train.py
- 2026-11-21T21:34:54Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/wf_5b385324-e6f-6 removed, work kept on worktree-wf_5b385324-e6f-6 — recovery 1 of 2: merge conflict
- 2026-11-21T21:34:57Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5023.builder.md
- 2026-11-21T21:36:18Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-a4a57647870765451: its start point is now this checkout's (was fdf50b3b0); work done in the other is not in this diff
- 2026-11-21T21:36:18Z focused
- 2026-11-22T00:36:59Z land --merged: left active: its lane has uncommitted work (ANDON.md and more): commit it or remove it, nothing is discarded
- 2026-11-22T01:13:09Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-a4a57647870765451 removed, work kept on worktree-agent-a4a57647870765451 — recovery 2 of 2: process ended with work uncommitted
- 2026-11-22T01:13:11Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5023.builder.md
- 2026-11-22T01:21:13Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-af6dd659aa2a826a2: its start point is now this checkout's (was 11a7f66f9); work done in the other is not in this diff
- 2026-11-22T01:21:13Z focused
- 2026-11-22T01:43:36Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T01:54:16Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T02:28:18Z merged worktree-agent-af6dd659aa2a826a2 in merge train
- 2026-11-22T02:33:11Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T02:33:13Z done
- 2026-11-22T02:33:18Z committed e45de9a56 (1 file)
- 2026-11-22T02:33:21Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-af6dd659aa2a826a2
- 2026-11-30T02:52:27Z not reverted for test_design_lint.Site, test_docexamples.DocExamples, test_docs.PluginFiles, test_docs.Skills, test_guard.DataPythonAfter, test_guard.DataTools, test_guard.FrictionFalseBlocks, test_guard.InterpreterCd, 28 left out: already fail on 726b7e521's first parent (trunk-red)
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4528 [PERFORMANCE M, done, 3 steps] PERF: accepted lanes land at about two an hour: each lane's own affected check runs… — lesson: a serial queue of near-identical che…
- T-5004 [FEATURE S, active, 1 steps] land_train lines split live from pushed: lane_live ledger event and accept-to-pushed in sampo status (slice of T-4307)
- T-5024 [FEATURE S, planned, 2 steps] Express lane: perf and safety lanes are briefed past the unmerged cap, by rule (slice of T-4310)
- decision 2026-11-18: [confidence: 85%] [revisit: after 2026-11-19] Land the backlog in hand trains of about 20 lanes, each after one repo-shape run on a merge of all its…
- the similar finished task took 3 steps
## Close fields
CHANGELOG: A performance, security or urgent lane named in a land's --first queue now trains next and alone as a batch of one, ahead of earlier-queued ordinary lanes, with the full gate still run (T-5023).
TITLE: Express lane: perf, security and urgent --first lanes train alone (T-5023)
LESSON: A priority that only sorts a queue is not a priority when the queue is then cut into batches: give the urgent item its own batch boundary, and keep the gate.
NUMBERS: none: a queue-ordering change, no metric measured
DOCS: none: an internal land-queue rule, no user-facing doc names it
## Measurements
none: a queue-ordering change, no metric measured
## Lessons
- A priority that only sorts a queue is not a priority when the queue is then cut into batches: give the urgent item its own batch boundary, and keep the gate.
## Plan gaps
- failed first: step 1 add train.is_express(b) beside land_key and use it to order the --first front and cut the next trai…
## Files touched
- plugin/tests/test_express_lane.py
- plugin/lib/sampo/train.py
- ANDON.md
- docs/map/files-lib-6.md
- plugin/tests/test_lane_land.py
