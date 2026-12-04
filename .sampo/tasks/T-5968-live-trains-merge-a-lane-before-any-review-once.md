---
id: T-5968
type: SECURITY
tier: M
status: done
priority: urgent
scope: []
depends_on: [T-5706]
source: discovered
created: 2026-11-22T20:03:57Z
updated: 2026-11-22T23:27:49Z
asked: derived
builder_model: sonnet
base: 4bc2f601ceba4174edfee199be446e3e9e9a9a98
base_tree: 1720cc58a551fe0bf9bde47536d56880e351cf1f
predict_minutes: 32
predict_attempts: 1
plan0_at: 2026-11-22T21:51:01Z
plan0_scope: []
pilot_for: 2026-11-22T23:15:28Z
review_tree: ddf4767843a1
pilot_done_for: 2026-11-22T23:15:28Z
changes_asked: a8e32b5c568a596c7
changes_asked_at: 2026-11-22T22:43:43Z
changes_asked_tree: d45519256d23
lane_stop: merged 2026-11-22T23:22:25Z
builder_returned: 2026-11-22T23:15:28Z
reviewed_tip: c1b52638be8e222a032eb12b5c52e4e9c0be33fd
accepted_tip: c1b52638be8e222a032eb12b5c52e4e9c0be33fd
ptier: risky
ptier_why: SECURITY; sensitive: plugin/hooks/hooks.json, plugin/lib/fmguard.py, plugin/tests/test_guard.py, 1 left out; hook, guard, schema or migration path: plugin/hooks/hooks.json, plugin/lib/fmguard.py, plugin/tests/test_guard.py
accepted_at: 1795389349.6
verified: strong
---
# Live trains merge a lane before any review: once the pilot reviews headlessly, a lane trains only after its review is recorded
## Raw request
> Live trains merge a lane before any review: once the pilot reviews headlessly, a lane trains only after its review is recorded
## Interpretation
Seen 2026-11-22 14:01: T-5963 trained 20 s after its builder stopped, with no audit on its brief (train.py:1160 _lane_hold: in live mode only a red check holds a lane; audits are judged at the close, so 52 merged lanes waited for a hand close). Its round-1 tip renamed a report file past a Claude Code refusal; review caught it after the tip was in a train. Unreviewed merges sit on foreman/build, which sampo ship pushes once tests are green. Reading 1 (chosen): once T-5706's pilot reviews returned lanes headlessly (minutes), live mode holds a lane until its tier's audits are recorded at its tip, so speed stays and nothing unreviewed lands. Reading 2 (ruled out): ship holds back heads whose merges lack audits; ruled out as the main fix because trunk would still carry unreviewed code that later lanes build on and that other sessions run.
## Assumptions (confidence)
## Acceptance criteria
- [x] in live mode a lane with no audits at its tip is held with 'held: not reviewed at this tip' and the pilot is asked to review it; once its audits are recorded at the tip it trains; an accepted lane trains as today — verify with `python3 plugin/tests/run.py test_train -k ReviewBeforeTrain`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: _lane_hold adds the close's own audit rule (_accept_gaps against the tip) in live mode, with the pilot started for any held unreviewed lane. fails if: the pilot is off or broken (lanes wait; the hold line names it and sampo lane accept still queues by hand). 2) Ship-side hold only. fails if: trunk still carries unreviewed code that later lanes build on. 3) Do less: document it. fails if: the gap stays. Choice 1 (80%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first in test_train with a live-mode fixture; implement in _lane_hold
## Resume here
<!-- auto -->
- 2026-11-22T22:55:52Z steps 1/1 done
- git: worktree-agent-a6fe4560c08a6fa1b; 12 uncommitted: plugin/lib/sampo/big.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/pilotsig.py, plugin/lib/sampo/serve.py, plugin/lib/sampo/train.py, plugin/tests/helpers.py, plugin/tests/test_accept_check.py, plugin/tests/test_big_close.py, plugin/tests/test_lanepilot_trigger.py, plugin/tests/test_lanes.py
- touched since last checkpoint: plugin/tests/test_accept_check.py, plugin/tests/helpers.py, plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, plugin/tests/test_train.py, plugin/tests/test_lanepilot_trigger.py
## Docs impact
none: the hold's message names the fix; no doc lists the train's holds
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_train -k ReviewBeforeTrain` → exit 0 · Ran 7 tests in 5.2s (1 jobs, 16 at a time; slowest: ReviewBeforeTrain 4s; cpu 3.7 s) / OK [ran] [tree d45519256d23] [world c30dcdb9a4] (2026-11-22T22:39:19Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k ReviewBeforeTrain 2>&1 | tail -50` → ✗ exit 1 · Ran 12 tests in 13.6s (1 jobs, 16 at a time; slowest: ReviewBeforeTrain 6s; cpu 5.3 s) / FAILED (1 classes: test_train.ReviewBeforeTrain) [ran] [tree f3c053b5c171] [world c30dcdb9a4] (2026-11-22T22:53:07Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k ReviewBeforeTrain 2>&1 | tail -40` → exit 0 · Ran 12 tests in 6.7s (1 jobs, 16 at a time; slowest: ReviewBeforeTrain 6s; cpu 5.0 s) / OK [ran] [tree bd2a8aa88966] [world c30dcdb9a4] (2026-11-22T22:53:19Z)
- (step 1) `python3 plugin/tests/run.py test_train -k ReviewBeforeTrain -k EveryPathToTrunk` → exit 0 · Ran 16 tests in 7.5s (16 jobs, 16 at a time; slowest: EveryPathToTrunkIsReviewed.test_the_paths_that_reach_no_trunk_stay_that_way 6s, EveryPathToTrunkIsReviewed.test_the_gated_roots_really_reach_the_review_hold 6s, EveryPathToTrunkIsReviewed.test_every_call_site_is_placed 6s; cpu 27.6 s) / OK [ran] [tree a2ecdc24e07f] [world c30dcdb9a4] (2026-11-22T23:04:05Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k ReviewBeforeTrain 2>&1 | tail -4` → exit 0 · Ran 12 tests in 2.8s (12 jobs, 16 at a time; slowest: ReviewBeforeTrain.test_lane_train_and_first_and_merge_hold_it_in_live_mode 1s, ReviewBeforeTrain.test_audits_on_the_lane_tree_or_an_accept_release_it 1s, ReviewBeforeTrain.test_an_accepted_lane_trains_as_before 1s; cpu 7.2 s) / OK [ran] [tree a2ecdc24e07f] [world c30dcdb9a4] (2026-11-22T23:04:12Z)
- (step 1) `python3 plugin/tests/run.py test_big_close test_big_run -k lane_was_cut -k merge -k below_a_childs -k hand_commit` → exit 0 · Ran 14 tests in 7.9s (13 jobs, 16 at a time; slowest: Green 2s, Stages.test_a_clean_merge_of_reviewed_work_passes 1s, Stages.test_a_merge_that_adds_content_of_its_own_is_held 1s; cpu 9.6 s) / OK [ran] [tree 7a0b41a6f3af] [world c30dcdb9a4] (2026-11-22T23:14:32Z)
- (audit intent) `fm-reviewer round 1 (sonnet, all lenses) + one fix round (9 items + 2 automated-security items)` → every path to trunk holds a lane without a review at its tip (ReviewBeforeTrain 12 OK, EveryPathToTrunk 16 OK incl. smith undo, recover, resolver commits); a returned-unaccepted lane never trains live [tree ddf4767843a1] (2026-11-22T23:15:47Z)
- (audit adversary) `fm-reviewer round 1 + automated security review (serve TOCTOU, big patch-id range, merge exemption)` → review_hold accepts audits only for tree(tip); serve re-checks the post-rebase tip by patch-id; big counts a child's commits from lane_cut along first parent; merges re-merged with merge-tree and held on own content, octopus or unreadable; fails closed [tree ddf4767843a1] (2026-11-22T23:15:47Z)
- (audit edge) `fm-reviewer round 1 edge + fix` → pilot in-flight counted in wait_checks, re-ask when tip moved, hold line names pilot state; review_hold cached per (lane, tip); accepted_tip stamped only when queued, popped on reset [tree ddf4767843a1] (2026-11-22T23:15:48Z)
- (audit operator) `fm-reviewer round 1 operator` → no wedge: in-flight pilots awaited; cost a few dozen git calls per big close/serve integrate [tree ddf4767843a1] (2026-11-22T23:15:48Z)
- (audit maintainer) `fm-reviewer round 1 maintainer` → helper logs exceptions; bypass reasons in the allowlist table [tree ddf4767843a1] (2026-11-22T23:15:48Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree ddf4767843a1] (2026-11-22T23:17:37Z)
- (ac 1) `python3 plugin/tests/run.py test_train -k ReviewBeforeTrain` → exit 0 · Ran 12 tests in 3.4s (12 jobs, 16 at a time; slowest: ReviewBeforeTrain.test_audits_on_the_lane_tree_or_an_accept_release_it 1s, ReviewBeforeTrain.test_a_land_of_only_review_held_lanes_waits_for_the_pilot_and_trains_the_lane_it_accepted 1s, ReviewBeforeTrain.test_lane_train_and_first_and_merge_hold_it_in_live_mode 1s; cpu 7.3 s) / OK [ran] [tree ddf4767843a1] [world c30dcdb9a4] (2026-11-22T23:22:40Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c1b52638b)` → as recorded before the merge, after lane tip c1b52638b [tree ddf4767843a1] (2026-11-22T23:22:40Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c1b52638b)` → as recorded before the merge, after lane tip c1b52638b [tree ddf4767843a1] (2026-11-22T23:22:40Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c1b52638b)` → as recorded before the merge, after lane tip c1b52638b [tree ddf4767843a1] (2026-11-22T23:22:40Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c1b52638b)` → as recorded before the merge, after lane tip c1b52638b [tree ddf4767843a1] (2026-11-22T23:22:40Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip c1b52638b)` → as recorded before the merge, after lane tip c1b52638b [tree ddf4767843a1] (2026-11-22T23:22:40Z)
## Log
- 2026-11-22T20:03:57Z created
- 2026-11-22T20:53:45Z evidence 2026-11-22 14:51: the live land's train 1 carried T-5974 (two HIGH review findings, fix round in progress, never accepted), T-5706 round 6 (final review pending), T-5965 and T-5907 (local-builder lanes, no review); live mode trains on builder_mark alone. Urgent after T-5706 lands.
- 2026-11-22T20:53:49Z set priority=urgent
- 2026-11-22T21:50:46Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-5968.builder.md
- 2026-11-22T21:51:01Z focused
- 2026-11-22T21:51:01Z predicted from its closes: 32 min, 1 attempt(s)
- 2026-11-22T21:54:13Z focused
- 2026-11-22T22:40:40Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught, lenses
- 2026-11-22T22:41:43Z lane pilot: pilot could not run: exit 1: sampo: T-5968: exception: fm audit run: no verdict for intent, adversary, edge, operator, maintainer
- 2026-11-22T22:42:16Z security-review (automated, MEDIUM): serve.py _integrate_lane checks review_hold on the pre-rebase HEAD, then rebases, gates and ff-merges the post-rebase tip with land_holds(review=False): commits added between check and merge reach trunk unreviewed; fold into the fix round: verify the post-rebase tip carries only rebased copies of the reviewed commits (patch-id) or re-check review_hold at the merge tip
- 2026-11-22T22:51:34Z merged worktree-agent-a6fe4560c08a6fa1b in merge train
- 2026-11-22T23:15:28Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-22T23:17:38Z lane pilot: fm audit run: no verdict for maintainer (no '## <lens>: ok | changes needed' section in its reply (ended: ...cut. - The truncated bodies of `task_close`, `resume` and `_hand_out`. ## maintainer: changes needed))
- 2026-11-22T23:22:25Z merged worktree-agent-a6fe4560c08a6fa1b in merge train
- 2026-11-22T23:22:55Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T23:23:00Z done
- 2026-11-22T23:23:00Z land: close commit pending
- 2026-11-22T23:27:47Z committed 6f48dce33 (1 file)
- 2026-11-22T23:27:48Z land: close committed
- 2026-11-22T23:27:49Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a6fe4560c08a6fa1b
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5590 [FEATURE S, done, 3 steps] Catch it earlier (T-5506): the live train lands lanes without the repo-shape classes… — lesson: A front check that lands a merged tree …
- T-4596 [FIX M, done, 2 steps] FIX: 55 lanes hold tasks still 'active' though their work is on the trunk: a hand train… — lesson: A step that lands work must close its ta…
- T-4767 [FIX M, done, 3 steps] Train 1115k ran 100 minutes and landed nothing: each of four lanes carried one red its… — lesson: A hold that returns None when no record e…
- decision 2026-11-22: [costly] Parked T-5736 at a one-way, ambiguous step: Add the cpu_per_lane measure in measure.py from the run cache, close records, train ledger and …
## Close fields
CHANGELOG: A lane no longer reaches trunk before its review: the live land, the gated train, --first, lane merge, lane pick and fm serve's integrate hold a lane with no review at its tip as 'held: not reviewed at this tip', and the live land asks the pilot to review it (T-5968).
TITLE: Hold every lane without a review at its tip from every path to trunk (T-5968)
LESSON: A gate added to one path to trunk is the gate of the path it was found on: put it in the function every path calls (land_holds) and pin the call sites with an allowlist test.
NUMBERS: none: a hold, not a measured speed or size
DOCS: none: the hold's message names the fix; no doc lists the train's holds
WHY-NOT-CAUGHT: no test trained a returned-only lane in live mode; fixtures stamped no review, so nothing asked for one
LENSES: cost: one review_hold per lane per land, plus one pilot ask per lane, about 100 lanes; error: a review_hold failure is a hold (fails closed); races: a tip that moves after the check is re-read at the merge tip; test: test_train.ReviewBeforeTrain (fails without the change); input: lane tip and meta stamps, compared as exact commit strings, no paths from outside text
## Measurements
none: a hold, not a measured speed or size
## Why not caught
no test trained a returned-only lane in live mode; fixtures stamped no review, so nothing asked for one
## Lessons
- A gate added to one path to trunk is the gate of the path it was found on: put it in the function every path calls (land_holds) and pin the call sites with an allowlist test.
## Files touched
- .fm-scratch/enc.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/train.py
- plugin/lib/sampo/lanepilot.py
- plugin/lib/sampo/big.py
- plugin/lib/sampo/pr.py
- plugin/lib/sampo/serve.py
- plugin/tests/test_lane_train.py
- plugin/tests/test_lane_land.py
- plugin/tests/test_train.py
- plugin/tests/test_express_lane.py
- plugin/tests/test_conflict_history.py
- plugin/tests/helpers.py
- plugin/tests/test_lanes.py
- plugin/tests/test_parallel.py
- plugin/tests/test_slots.py
- plugin/tests/test_big_close.py
- plugin/lib/sampo/pilotsig.py
- plugin/tests/test_accept_check.py
- plugin/tests/test_lanepilot_trigger.py
- plugin/tests/test_big_run.py
