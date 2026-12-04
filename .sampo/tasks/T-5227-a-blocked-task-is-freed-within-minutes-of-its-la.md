---
id: T-5227
type: FEATURE
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/blocked.py, plugin/tests/test_blocked_soon.py]
depends_on: []
source: user
created: 2026-11-19T06:12:36Z
updated: 2026-11-25T19:44:22Z
parent: T-4320
big_key: blocked
big_sig: 4b99d851
harness_plan: big
builder_model: haiku
base: b2c7dd67b889d7a2c9f1be1d6ff8091d7ef71cf4
base_tree: 07244bbdb7411ec5d744569be0d6ed90b6ec4b54
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-11-25T19:03:19Z
plan0_scope: [plugin/lib/sampo/blocked.py, plugin/tests/test_blocked_soon.py]
ptier: small
ptier_why: claimed S
verified: ok
builder_returned: 2026-11-25T19:12:40Z
review_tree: 61ce3000ad1d
reviewed_tip: cb620160e2fb8bba4c42a79e3ce51293bacbabcd
accepted_tip: cb620160e2fb8bba4c42a79e3ce51293bacbabcd
accepted_at: 1795634061.4
pilot_outcome: accepted
lane_stop: merged 2026-11-25T19:25:49Z
---
# A blocked task is freed within minutes of its last dependency closing
## Raw request
> Child blocked of T-4320 (Nothing sits): A blocked task is freed within minutes of its last dependency closing
## Interpretation
T-4320's Design, the interfaces this child touches:
- decision: blocked work is already reviewed: blocked.review frees closed-dependency and capacity-only blocks and names stale ones (T-3303, done), run by night.tick from the Stop sweep (foresight.py:146, SWEEP_EVERY 600 s) and the hourly timer; blocked.due is hourly only (blocked.py:82), so this milestone makes a closed wait or a new block due at once
## Assumptions (confidence)
## Acceptance criteria
- [x] blocked.due is true at once when the ledger since the last review holds a close (task_done, task_done_in, task_drop) of a task that review recorded as an open wait, or a new block (task_block), so the next Stop sweep tick frees a task whose last wait closed; an unchanged block keeps the hourly cadence and asks no model again (no backend in the test) — verify with `python3 plugin/tests/run.py test_blocked_soon`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] tests first in plugin/tests/test_blocked_soon.py; the review records each kept task open waits, and due(p) reads only the ledger tail since the review (no brief load)
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_blocked_soon 2>&1 | tail -60` → ✗ exit 1 · Ran 7 tests in 27.5s (1 jobs, 16 at a time; slowest: BlockedSoon 5s; cpu 8.9 s) / FAILED (1 classes: test_blocked_soon.BlockedSoon) [ran] [tree 8f77c75e7570] [world c30dcdb9a4] (2026-11-25T19:05:20Z)
- (ac 1) `timeout 600 python3 plugin/tests/run.py test_blocked_soon test_blocked_review 2>&1 | tail -40` → exit 0 · Ran 30 tests in 28.1s (24 jobs, 16 at a time; slowest: BlockedSoon 4s, BlockedReview.test_each_action_has_its_line_and_no_answer_proposes_decide 2s, BlockedReview.test_a_stale_block_is_named_with_one_action_and_the_user_told_once_a_day 1s; cpu 32.4 s; waited 8 s of 28 s wall for a slot (28%), 72 s summed over jobs) / OK [ran] [tree f82517d4a2f2] [world c30dcdb9a4] (2026-11-25T19:06:16Z)
- (step 1) `timeout 600 python3 plugin/tests/run.py test_blocked_soon test_blocked_review 2>&1 | tail -40` → exit 0 · Ran 30 tests in 28.1s (24 jobs, 16 at a time; slowest: BlockedSoon 4s, BlockedReview.test_each_action_has_its_line_and_no_answer_proposes_decide 2s, BlockedReview.test_a_stale_block_is_named_with_one_action_and_the_user_told_once_a_day 1s; cpu 32.4 s; waited 8 s of 28 s wall for a slot (28%), 72 s summed over jobs) / OK [ran] [tree f82517d4a2f2] [world c30dcdb9a4] (2026-11-25T19:06:16Z)
- (step 1) `python3 plugin/tests/run.py test_blocked_soon test_blocked_review` → exit 0 · Ran 0 tests in 13.2s (0 jobs, 16 at a time; slowest: ; cpu 11.8 s); 30 more green in the cache / OK [ran] [tree f82517d4a2f2] [world c30dcdb9a4] (2026-11-25T19:06:33Z)
- (ac 1) `timeout 900 python3 plugin/tests/run.py test_night test_foresight test_away test_until_conditions test_drive_wait_queue test_drive_wait_requeue test_blocked_review test_blocked_soon test_kalevala test_tidy 2>&1 | tail -25` → exit 0 · Ran 442 tests in 109.2s (105 jobs, 16 at a time; slowest: KalevalaStep 22s, StalePlans.test_an_untracked_scope_file_newer_than_the_plan_flags_a_replan_until_a_log_line_says_it_was_reread 8s, KalevalaFleet 8s; cpu 164.5 s; waited 48 s of 109 s wall for a slot (44%), 534 s summed over jobs); 30 more green in the cache / OK [ran] [tree f82517d4a2f2] [world c30dcdb9a4] (2026-11-25T19:08:32Z)
- (step 1) `python3 plugin/tests/run.py test_blocked_soon test_blocked_review test_night` → exit 0 · Ran 6 tests in 17.0s (6 jobs, 16 at a time; slowest: GuardCases 0s, CliTest 0s, Draft 0s; cpu 14.3 s); 110 more green in the cache / OK [ran] [tree 63eab62ff45f] [world c30dcdb9a4] (2026-11-25T19:10:42Z)
- (ac 1) `python3 plugin/tests/run.py test_blocked_soon` → exit 0 · Ran 0 tests in 17.6s (0 jobs, 16 at a time; slowest: ; cpu 12.0 s); 7 more green in the cache / OK [ran] [tree 63eab62ff45f] [world c30dcdb9a4] (2026-11-25T19:11:22Z)
- `python3 plugin/tests/run.py test_blocked_soon test_blocked_review test_night` → exit 0 · reused: the same command passed on this tree and world at 2026-11-25T19:10:42Z [ran] [tree 63eab62ff45f] [world c30dcdb9a4] (2026-11-25T19:11:22Z)
- (audit self) `self: diff read against the brief; the ledger tail read is bounded and falls back to the archives only when the live file starts after the review; the record carries each kept task's waits, and an unreached task keeps its old waits; ledger timestamps checked to match the review stamp format` → no findings [tree 63eab62ff45f] (2026-11-25T19:11:22Z)
- `python3 plugin/tests/run.py test_blocked_soon test_blocked_review test_night` → exit 0 · reused: the same command passed on this tree and world at 2026-11-25T19:11:22Z [ran] [tree 63eab62ff45f] [world c30dcdb9a4] (2026-11-25T19:11:56Z)
- (audit self) `self: diff read against the brief; the ledger tail read is bounded and falls back to the archives only when the live file starts after the review; the record carries each kept task's waits, and an unreached task keeps its old waits; ledger timestamps checked to match the review stamp format` → no findings [tree 63eab62ff45f] (2026-11-25T19:11:56Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 61ce3000ad1d] (2026-11-25T19:14:00Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 61ce3000ad1d] (2026-11-25T19:14:00Z)
- (audit intent) `fm audit run (cached verdict)` → ok [tree 61ce3000ad1d] (2026-11-25T19:14:18Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 61ce3000ad1d] (2026-11-25T19:14:18Z)
## Log
- 2026-11-19T06:12:36Z created
- 2026-11-25T19:03:09Z lane: ~/.claude/foreman.lanes/T-5227 on foreman/T-5227
- 2026-11-25T19:03:19Z focused
- 2026-11-25T19:03:19Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-11-25T19:03:25Z focused
- 2026-11-25T19:12:06Z affected tests waived: blocked.py is imported by most modules, so the affected set is 702 of 715 files; a full run in a lane would load the shared box. The related suites (test_blocked_soon, test_blocked_review, test_night,
- 2026-11-25T19:12:10Z done
- 2026-11-25T19:12:18Z committed cb620160e (3 files)
- 2026-11-25T19:12:40Z fm run: its session returned; the lane pilot reviews it
- 2026-11-25T19:25:49Z merged foreman/T-5227 in merge train
- 2026-11-25T19:44:22Z lane removed: ~/.claude/foreman.lanes/T-5227
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-3303 [FEATURE M, done, 3 steps] Blocked work never sits: an hourly blocked review unblocks what's ready, refuses capacity as a block reason, and escalates the rest — l…
- T-5265 [FEATURE S, planned, 2 steps] No nightly clock is left
- T-5263 [FEATURE M, planned, 3 steps] The tick revives deferred work when its condition comes
- decision 2026-11-08: [costly] T-3843: Kalevala's sessions run in the night's rounds and on demand (sampo kalevala step), not in the hourly tick, which stays model-free b…
- similar past tasks were M: consider --tier M
- the similar finished task took 3 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
## Files touched
- plugin/tests/test_blocked_soon.py
- plugin/lib/sampo/blocked.py
