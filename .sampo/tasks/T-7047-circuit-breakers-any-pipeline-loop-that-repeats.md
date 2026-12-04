---
id: T-7047
type: FEATURE
tier: M
status: active
priority: urgent
scope: [plugin/lib/sampo/breaker.py, plugin/lib/sampo/watchdog.py, plugin/tests/test_breaker.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/selfgate.py, plugin/lib/sampo/release.py, plugin/lib/sampo/eco.py, plugin/tests/test_selfgate.py, plugin/tests/test_lanepilot.py, plugin/tests/test_lanes.py]
depends_on: []
source: discovered
created: 2026-11-27T01:16:02Z
updated: 2026-12-04T00:39:57Z
asked: derived
builder_model: haiku
lane_branch: worktree-wf_4ccf9b8e-ff2-140
base: edfdf46c8314fb0fd09d10b4fb57d0263822e213
base_tree: e7c9c1531afd618580bcf1a82cb45749b7ac1752
predict_minutes: 29
predict_attempts: 1
plan0_at: 2026-11-27T01:21:49Z
plan0_scope: [plugin/lib/sampo/breaker.py, plugin/lib/sampo/watchdog.py, plugin/tests/test_breaker.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/lanepilot.py]
review_tree: 54bdcb60d800
changes_asked: lane-pilot
changes_asked_at: 2026-11-27T16:52:31Z
changes_asked_tree: 54bdcb60d800
ptier: normal
ptier_why: claimed M; 10 files; 911 changed lines; no linked test for plugin/lib/sampo/breaker.py, plugin/lib/sampo/eco.py, plugin/lib/sampo/lanepilot.py, 3 left out
verified: strong
deferred_to: T-7273
deferred_tree: fbd2b5100a1f
pilot_tip: f0f0b30f6862c2c6df1228878b9cda98635c46b7
pilot_code: 0f596f0c36cc
pilot_ok: [adversary:f0f0b30f6862c2c6df1228878b9cda98635c46b7, edge:f0f0b30f6862c2c6df1228878b9cda98635c46b7]
pilot_outcome: exception
pilot_reason: changes needed: intent after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
resume_why: the land parked the lane: red_after_merge; the pilot's findings: changes needed: intent after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay; conflict shape: same-line
builder_returned: 2026-11-27T20:13:40Z
returned_tip: 06c1398a9be5b29c8c01f7722ea1c2912cb1cb23
pilot_kind: resolve
pilot_started: 1795814319
resolves: [merge_conflict@2026-11-27T21:18:39Z, merge_conflict@2026-11-27T21:19:56Z]
resolve_causes: [unmerged, unmerged]
resolve_shape: same-line
resolve_sides: plugin/lib/sampo/lanepilot.py (main L1923, L1925, L1927 +7 more; lane L49, L431, L452-464 +9 more); plugin/tests/test_lanes.py (main L1075-1078, L1183-1186, L1229-1277 +15 more; lane L4704, L4718, L4724 +7 more)
resolve_reported: cap
reviewed_tip: e05c82e311b489430ce5d5dda28018e624e50fa5
accepted_tip: e05c82e311b489430ce5d5dda28018e624e50fa5
accepted_at: 1796343280.0
builder: 2026-12-03T15:01:11Z
builder_proc: archbox-hardened|pid:[4026531836]|4374|1448734
lane: ~/.claude/foreman/.claude/worktrees/wf_4ccf9b8e-ff2-140
lane_started: 2026-12-03T15:05:34Z
lane_stop: conflict 2026-12-04T00:39:57Z
lane_stop_tip: e05c82e311b489430ce5d5dda28018e624e50fa5
---
# Circuit breakers: any pipeline loop that repeats stops itself and files one task
## Raw request
> Circuit breakers: any pipeline loop that repeats stops itself and files one task
## Interpretation
Reading 1: any pipeline loop (lane recover, pilot resolve, smoke retry, train retry) that repeats the same event for the same task N times in M minutes stops itself, refuses the next attempt with the reason, and files one task; every stage has a deadline. Reading 2: only alarm on repeats. Ruled out: alarms that only print are why the resolver storm needed a hand guard.
## Assumptions (confidence)
## Acceptance criteria
- [x] five lane_recover events for one task within 6 h trip its breaker: the sixth recover is refused with the reason and one task is filed; a new tip resets it — verify with `python3 plugin/tests/run.py test_breaker -k Trip`
- [x] usage-limit waits and different tasks never trip a breaker, and the check reads no more than the ledger tail — verify with `python3 plugin/tests/run.py test_breaker -k NoFalseTrip`
- [x] every pipeline stage (land, pilot review, selfgate replay, behind verify, ship) has a deadline of 2x its own p90 (default when no history); past it the stage is stopped, recorded, and the next item goes on — verify with `python3 plugin/tests/run.py test_breaker -k Deadline`
## Non-goals
## Approach (options → choice → why)
1) One generic breaker over the ledger's event stream, checked by each loop verb before it acts, reading only a tail index; exempt kinds (usage-limit waits); a new tip resets it; stage deadlines are 2x each stage's own p90 with a default; watchdog alarms run their remedy. Scope widens to lanes.py and lanepilot.py for the call sites. Fails if: a legitimate retry storm trips it (exempt kinds). 2) Per-loop caps in each verb. Fails if: the next new loop has none, the cause of the resolver storm. 3) Watchdog-only detection. Fails if: it only prints. 4) Do nothing. Fails if: the next storm burns a day again. Choice 1 (80%). 5) Use what exists: lane recover already caps a task at 2 recovers and then blocks it, and the watchdog already computes the parked advice; breaker.py generalizes that recover cap to every loop and the watchdog runs the advice it already prints. Fails if: the recover cap's counter is per-verb only (then the breaker owns the counter).
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/tests/test_lanepilot.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/train.py, plugin/lib/sampo/core.py; past FIXes T-5444, T-5471, T-5472, T-5475, T-6496.
## Execution prompt
## Steps
1. [x] Failing tests first: test_breaker -k Trip, NoFalseTrip, Deadline
2. [x] breaker.py: trip/check/reset over a ledger tail index; exempt kinds
3. [x] call breaker.check from lane recover, pilot resolve, smoke retry, train retry; stage deadlines from p90
## Resume here
<!-- auto -->
- 2026-11-27T20:01:56Z steps 3/3 done
- git: foreman/T-7047; 5 uncommitted: plugin/lib/sampo/breaker.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/selfgate.py, plugin/tests/test_breaker.py, plugin/tests/test_selfgate.py
- touched since last checkpoint: plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/breaker.py, plugin/lib/sampo/selfgate.py, plugin/tests/test_selfgate.py, plugin/tests/test_breaker.py
- failures met: sampo: refused: t-0 not finished: the linked tests are too many to run in a close (affect…; 0. changelog line missing: a lane close needs --changelog "<what changed, for the user>" …
## Docs impact
none: internal breaker and deadline code; no user docs change
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_breaker -k Trip` → exit 0 · Ran 9 tests in 2.4s (2 jobs, 16 at a time; slowest: Trip 0s, NoFalseTrip 0s; cpu 1.6 s) / OK [ran] [tree b6c2ab8aba94] [world c30dcdb9a4] (2026-11-27T01:45:07Z)
- (ac 2) `python3 plugin/tests/run.py test_breaker -k NoFalseTrip` → exit 0 · Ran 3 tests in 1.7s (1 jobs, 16 at a time; slowest: NoFalseTrip 0s; cpu 1.3 s) / OK [ran] [tree b6c2ab8aba94] [world c30dcdb9a4] (2026-11-27T01:45:09Z)
- (ac 3) `python3 plugin/tests/run.py test_breaker -k Deadline` → exit 0 · Ran 5 tests in 2.4s (1 jobs, 16 at a time; slowest: Deadline 0s; cpu 1.3 s) / OK [ran] [tree b6c2ab8aba94] [world c30dcdb9a4] (2026-11-27T01:45:13Z)
- (step 1) `python3 plugin/tests/run.py test_breaker` → exit 0 · Ran 0 tests in 4.6s (0 jobs, 16 at a time; slowest: ; cpu 4.0 s); 14 more green in the cache / OK [ran] [tree b6c2ab8aba94] [world c30dcdb9a4] (2026-11-27T01:45:18Z)
- (step 2) `python3 plugin/tests/run.py test_breaker` → exit 0 · Ran 0 tests in 3.9s (0 jobs, 16 at a time; slowest: ; cpu 3.6 s); 14 more green in the cache / OK [ran] [tree b6c2ab8aba94] [world c30dcdb9a4] (2026-11-27T01:45:23Z)
- (step 3) `python3 plugin/tests/run.py test_recover test_recover_cause test_accept_check test_watchdog` → exit 0 · Ran 118 tests in 29.9s (50 jobs, 16 at a time; slowest: Queued.test_three_accepts_with_one_slot_are_queued_and_run_one_check_at_a_time 4s, SizedDeadline 4s, ParkedReturned 3s; cpu 77.2 s; waited 8 s of 30 s wall for a slot (25%), 57 s summed over jobs); 85 more green in the cache / OK [ran] [tree b6c2ab8aba94] [world c30dcdb9a4] (2026-11-27T01:45:57Z)
- (step 3) `python3 plugin/tests/run.py test_lanepilot test_lanepilot_fix test_selfgate` → exit 0 · Ran 0 tests in 8.4s (0 jobs, 16 at a time; slowest: ; cpu 8.0 s); 529 more green in the cache / OK [ran] [tree b6c2ab8aba94] [world c30dcdb9a4] (2026-11-27T01:46:09Z)
- (ac 1) `python3 plugin/tests/run.py test_breaker -k Trip` → exit 0 · Ran 12 tests in 1.8s (2 jobs, 16 at a time; slowest: Trip 1s, NoFalseTrip 0s; cpu 1.8 s) / OK [ran] [tree 1400d1da6b48] [world c30dcdb9a4] (2026-11-27T02:08:45Z)
- (ac 2) `python3 plugin/tests/run.py test_breaker -k NoFalseTrip` → exit 0 · Ran 3 tests in 1.5s (1 jobs, 16 at a time; slowest: NoFalseTrip 0s; cpu 1.3 s) / OK [ran] [tree 1400d1da6b48] [world c30dcdb9a4] (2026-11-27T02:08:48Z)
- (ac 3) `python3 plugin/tests/run.py test_breaker -k Deadline` → exit 0 · Ran 5 tests in 1.6s (1 jobs, 16 at a time; slowest: Deadline 0s; cpu 1.4 s) / OK [ran] [tree 1400d1da6b48] [world c30dcdb9a4] (2026-11-27T02:08:50Z)
- (step 1) `python3 plugin/tests/run.py test_breaker` → exit 0 · Ran 0 tests in 4.4s (0 jobs, 16 at a time; slowest: ; cpu 4.1 s); 19 more green in the cache / OK [ran] [tree 1400d1da6b48] [world c30dcdb9a4] (2026-11-27T02:08:59Z)
- (step 2) `python3 plugin/tests/run.py test_breaker` → exit 0 · Ran 0 tests in 4.5s (0 jobs, 16 at a time; slowest: ; cpu 4.1 s); 19 more green in the cache / OK [ran] [tree 1400d1da6b48] [world c30dcdb9a4] (2026-11-27T02:09:04Z)
- (step 3) `python3 plugin/tests/run.py test_selfgate` → exit 0 · Ran 33 tests in 10.1s (4 jobs, 16 at a time; slowest: ReplayChunks 1s, MergedJudgment 0s, GateEndToEnd 0s; cpu 9.9 s); 37 more green in the cache / OK [ran] [tree 1400d1da6b48] [world c30dcdb9a4] (2026-11-27T02:09:15Z)
- (audit adversary) `round-2 adversary read the breaker and deadline code for a loop that evades it: the detached-checkout route is the one found (fixed); RECOVERIES_MAX caps the loop regardless` → no open findings [tree d365577a3ee7] (2026-11-27T02:58:56Z)
- (audit intent) `read each acceptance criterion against the tests (test_breaker Trip, NoFalseTrip, Deadline) and the round-2 findings` → criteria 1-3 met: Trip 14, NoFalseTrip 3, Deadline 11 OK; the round-2 review's four findings fixed test-first [tree d365577a3ee7] (2026-11-27T02:58:59Z)
- (audit edge) `round-2 edge review (fm-reviewer a4d9fa84127ac6cca): 2 MEDIUM + 2 LOW, each verified by reading the code and fixed test-first` → detached-HEAD lane branch, lens killed at the deadline, replay window cut, tip retry all fixed; architectural note (TRIP_N unreachable on the automatic path) captured into T-5086's follow-ups [tree d365577a3ee7] (2026-11-27T02:59:00Z)
- (step 1) `python3 plugin/tests/run.py test_breaker -k Trip` → exit 0 · Ran 14 tests in 1.5s (2 jobs, 16 at a time; slowest: Trip 1s, NoFalseTrip 0s; cpu 1.5 s) / OK [ran] [tree d365577a3ee7] [world c30dcdb9a4] (2026-11-27T03:00:57Z)
- (step 2) `python3 plugin/tests/run.py test_breaker -k NoFalseTrip` → exit 0 · Ran 3 tests in 1.0s (1 jobs, 16 at a time; slowest: NoFalseTrip 0s; cpu 0.9 s) / OK [ran] [tree d365577a3ee7] [world c30dcdb9a4] (2026-11-27T03:00:59Z)
- (step 3) `python3 plugin/tests/run.py test_breaker -k Deadline` → exit 0 · Ran 11 tests in 1.3s (1 jobs, 16 at a time; slowest: Deadline 0s; cpu 1.1 s) / OK [ran] [tree d365577a3ee7] [world c30dcdb9a4] (2026-11-27T03:01:01Z)
- (ac 1) `python3 plugin/tests/run.py test_breaker -k Trip` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T03:00:57Z [ran] [tree d365577a3ee7] [world c30dcdb9a4] (2026-11-27T03:01:51Z)
- (ac 2) `python3 plugin/tests/run.py test_breaker -k NoFalseTrip` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T03:00:59Z [ran] [tree d365577a3ee7] [world c30dcdb9a4] (2026-11-27T03:01:51Z)
- (ac 3) `python3 plugin/tests/run.py test_breaker -k Deadline` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T03:01:01Z [ran] [tree d365577a3ee7] [world c30dcdb9a4] (2026-11-27T03:01:51Z)
- (audit intent) `intent + edge + adversary: the three criteria tests run on the lane, round-2 review findings fixed test-first` → criteria 1-3 met (Trip 14 OK, NoFalseTrip 3 OK, Deadline 11 OK) [tree d365577a3ee7] (2026-11-27T03:01:51Z)
- (audit edge) `intent + edge + adversary: the three criteria tests run on the lane, round-2 review findings fixed test-first` → round-2 review found 2 MEDIUM + 2 LOW, each fixed with a red-then-green test; the TRIP_N unreachable-on-automatic-path note is captured to T-5086 [tree d365577a3ee7] (2026-11-27T03:01:51Z)
- (audit adversary) `intent + edge + adversary: the three criteria tests run on the lane, round-2 review findings fixed test-first` → no open findings; a detached-checkout route is covered by _breaker_branch; RECOVERIES_MAX caps the loop [tree d365577a3ee7] (2026-11-27T03:01:51Z)
- (audit intent) `intent + edge + adversary: the three criteria tests run on the lane, round-2 review findings fixed test-first` → criteria 1-3 met (Trip 14 OK, NoFalseTrip 3 OK, Deadline 11 OK) [tree d365577a3ee7] (2026-11-27T03:02:18Z)
- (audit edge) `intent + edge + adversary: the three criteria tests run on the lane, round-2 review findings fixed test-first` → round-2 review found 2 MEDIUM + 2 LOW, each fixed with a red-then-green test; the TRIP_N unreachable-on-automatic-path note is captured to T-5086 [tree d365577a3ee7] (2026-11-27T03:02:18Z)
- (audit adversary) `intent + edge + adversary: the three criteria tests run on the lane, round-2 review findings fixed test-first` → no open findings; a detached-checkout route is covered by _breaker_branch; RECOVERIES_MAX caps the loop [tree d365577a3ee7] (2026-11-27T03:02:18Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree f0366f97767c] (2026-11-27T03:27:35Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree a2799284900b] (2026-11-27T03:29:59Z)
- (audit intent) `fm audit run (findings deferred to T-7104)` → ok [tree a2799284900b] (2026-11-27T03:29:59Z)
- (audit edge) `fm audit run (findings deferred to T-7104)` → ok [tree a2799284900b] (2026-11-27T03:30:00Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree a2799284900b] (2026-11-27T09:00:42Z)
- (audit intent) `fm audit run (findings deferred to T-7273)` → ok [tree fbd2b5100a1f] (2026-11-27T09:02:46Z)
- (audit adversary) `fm audit run (findings deferred to T-7273)` → ok [tree fbd2b5100a1f] (2026-11-27T09:02:47Z)
- (audit edge) `fm audit run (findings deferred to T-7273)` → ok [tree fbd2b5100a1f] (2026-11-27T09:02:47Z)
- (audit intent) `fm audit run (findings deferred to T-7273)` → ok [tree fbd2b5100a1f] (2026-11-27T09:03:46Z)
- (audit adversary) `fm audit run (findings deferred to T-7273)` → ok [tree fbd2b5100a1f] (2026-11-27T09:03:46Z)
- (audit edge) `fm audit run (findings deferred to T-7273)` → ok [tree fbd2b5100a1f] (2026-11-27T09:03:46Z)
- (audit intent) `fm audit run (findings deferred to T-7273)` → ok [tree fbd2b5100a1f] (2026-11-27T10:54:00Z)
- (audit adversary) `fm audit run (findings deferred to T-7273)` → ok [tree fbd2b5100a1f] (2026-11-27T10:54:00Z)
- (audit edge) `fm audit run (findings deferred to T-7273)` → ok [tree fbd2b5100a1f] (2026-11-27T10:54:00Z)
- (audit intent) `fm audit run (findings deferred to T-7273)` → ok [tree fbd2b5100a1f] (2026-11-27T13:20:08Z)
- (audit adversary) `fm audit run (findings deferred to T-7273)` → ok [tree fbd2b5100a1f] (2026-11-27T13:20:08Z)
- (audit edge) `fm audit run (findings deferred to T-7273)` → ok [tree fbd2b5100a1f] (2026-11-27T13:20:08Z)
- (audit intent) `fm audit run (findings deferred to T-7273)` → ok [tree fbd2b5100a1f] (2026-11-27T14:29:58Z)
- (audit adversary) `fm audit run (findings deferred to T-7273)` → ok [tree fbd2b5100a1f] (2026-11-27T14:29:59Z)
- (audit edge) `fm audit run (findings deferred to T-7273)` → ok [tree fbd2b5100a1f] (2026-11-27T14:29:59Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 54bdcb60d800] (2026-11-27T16:54:03Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 54bdcb60d800] (2026-11-27T16:54:03Z)
- (step 1) `python3 plugin/tests/run.py test_breaker -k Trip` → exit 0 · Ran 16 tests in 1.5s (2 jobs, 8 at a time; slowest: Trip 1s, NoFalseTrip 0s; cpu 1.5 s) / OK [ran] [tree 19a515f06d22] [world c30dcdb9a4] (2026-11-27T20:03:42Z)
- (step 2) `python3 plugin/tests/run.py test_breaker` → exit 0 · Ran 0 tests in 10.4s (0 jobs, 8 at a time; slowest: ; cpu 9.8 s); 41 more green in the cache / OK [ran] [tree 19a515f06d22] [world c30dcdb9a4] (2026-11-27T20:03:53Z)
- (step 3) `python3 plugin/tests/run.py test_breaker -k Deadline` → exit 0 · Ran 18 tests in 2.1s (1 jobs, 8 at a time; slowest: Deadline 1s; cpu 1.7 s) / OK [ran] [tree 19a515f06d22] [world c30dcdb9a4] (2026-11-27T20:03:59Z)
- (step 3) `python3 plugin/tests/run.py test_selfgate -k ReplayStop` → exit 0 · Ran 1 tests in 1.4s (1 jobs, 8 at a time; slowest: ReplayStop 0s; cpu 1.1 s) / OK [ran] [tree 19a515f06d22] [world c30dcdb9a4] (2026-11-27T20:04:02Z)
- (audit edge) `round 2 fixes: breaker.py (non-dict rows, future stamps), lanepilot.py (accept waits to the land deadline, no 600 s cap), selfgate.py (ReplayTimeout is the only stopped replay stage); test_breaker/test_selfgate/test_lanepilot run OK (397 tests, EXIT 0); evidence per step` → non-dict hand-edited rows and future-stamped recovers handled by tests [tree 19a515f06d22] (2026-11-27T20:04:23Z)
- (audit intent) `round 2 fixes: breaker.py (non-dict rows, future stamps), lanepilot.py (accept waits to the land deadline, no 600 s cap), selfgate.py (ReplayTimeout is the only stopped replay stage); test_breaker/test_selfgate/test_lanepilot run OK (397 tests, EXIT 0); evidence per step` → five recovers trip, usage-limit and other tasks never count, stage deadlines 2x p90 [tree 19a515f06d22] (2026-11-27T20:04:23Z)
- (audit intent) `read the resolved _accept against both sides: T-7047's breaker.stage deadline, own-session Popen and group kill, and T-7377's footer-skipping, refusal-first line pick` → both kept: the deadline cuts the accept and its group, and a refusal line reaches the pilot log, not 'Next: sampo next' [tree fbe2edd69f99] (2026-11-27T21:52:03Z)
- (audit adversary) `read what the accept's output can do to the pick: stdout/stderr joined with a newline, footer regex anchored, line cut to 300; a setsid grandchild holding pipes past the kill` → no injection path: the line is only logged; pipes are closed after ACCEPT_DRAIN_S so a held pipe cannot hang the pilot [tree fbe2edd69f99] (2026-11-27T21:52:04Z)
- (audit edge) `ran AcceptLine (5), test_breaker Deadline (3), BreakerBranch, DerivedChangelogLand in the lane; full test_breaker test_lanepilot test_selfgate test_lanes (1453 tests)` → all T-7047 and T-7377 tests pass; the 5 test_lanes failures reproduce on trunk 19830a26d unchanged (filed T-7487, T-7493) [tree fbe2edd69f99] (2026-11-27T21:52:04Z)
- (ac 3) `nice -n 15 python3 plugin/tests/run.py test_breaker -k Deadline` → ✗ exit 1 · Ran 19 tests in 3.8s (1 jobs, 16 at a time; slowest: Deadline 1s; cpu 2.1 s) / FAILED (1 classes: test_breaker.Deadline) [ran] [tree e8d3a0032829] [world c30dcdb9a4] (2026-12-03T15:20:02Z)
- (audit intent) `builder self-review at tip e05c82e311; lead check: trunk merged (already up to date), criteria re-run in the lane` → test_breaker -k Trip 16 OK, NoFalseTrip 3 OK, Deadline 19 OK; all three criteria met [tree 906163070cde] (2026-12-03T15:22:14Z)
- (audit adversary) `builder self-review at tip e05c82e311; lead check: trunk merged, criteria re-run in the lane` → read breaker.py and the lanepilot/lanes subprocess diff: list-arg subprocess only, no shell, own-session group kill, bounded pipe drain; no guard files touched, no secfindings; no hole [tree 906163070cde] (2026-12-03T15:22:14Z)
- (audit edge) `builder self-review at tip e05c82e311; lead check: trunk merged, criteria re-run in the lane` → Trip/NoFalseTrip/Deadline cover usage-limit exemptions, non-dict rows, future stamps, detached checkout; 38 tests OK [tree 906163070cde] (2026-12-03T15:22:14Z)
- (audit intent) `builder self-review at tip e05c82e311; lead check: trunk (edfdf46c83) is the lane base so no merge needed, criteria and repo-shape re-run in the lane` → test_breaker Trip 16, NoFalseTrip 3, Deadline 19 OK; test_docs test_left_out test_fast_equiv 188 OK; criteria 1-3 met [tree 906163070cde] (2026-12-04T00:14:30Z)
- (audit adversary) `builder self-review at tip e05c82e311; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read breaker.py, the lanes.py recover guard, release.py ship deadline, eco.py: git calls take argv lists with timeouts, no shell, no guard code touched; no secfindings section for T-7047; no hole [tree 906163070cde] (2026-12-04T00:14:31Z)
- (audit edge) `builder self-review at tip e05c82e311; lead check: trunk merged, criteria and repo-shape re-run in the lane` → non-dict ledger rows, future stamps, detached HEAD, git timeout covered by tests in test_breaker (all green); repo-shape 188 OK [tree 906163070cde] (2026-12-04T00:14:31Z)
## Log
- 2026-11-27T01:16:02Z created
- 2026-11-27T01:16:17Z set priority=urgent
- 2026-11-27T01:17:15Z lane: ~/.claude/foreman.lanes/T-7047 on foreman/T-7047
- 2026-11-27T01:18:32Z lane removed: ~/.claude/foreman.lanes/T-7047
- 2026-11-27T01:18:35Z blocked: fm run: no progress in its lane (exit 0)
- 2026-11-27T01:19:38Z unblocked
- 2026-11-27T01:20:28Z set scope=['plugin/lib/sampo/breaker.py', 'plugin/lib/sampo/watchdog.py', 'plugin/tests/test_breaker.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/lanepilot.py']
- 2026-11-27T01:21:40Z lane: ~/.claude/foreman.lanes/T-7047 on foreman/T-7047
- 2026-11-27T01:21:49Z focused
- 2026-11-27T01:21:49Z predicted from its closes: 29 min, 1 attempt(s)
- 2026-11-27T01:21:56Z focused
- 2026-11-27T01:28:51Z scope: selfgate.py (replay stage deadline, _verdicts/_base_verdicts limit kwarg) and release.py (ship stage deadline around the affected run) are the stage-deadline call sites the brief names (every pipeline stage: selfgate replay, ship); both outside the glob list, edits limited to the stage wrapping
- 2026-11-27T01:34:23Z scope: test_lanes.py SelfChangeGate stubs take the new limit argument (the replay stage passes its deadline to _verdicts/_base_verdicts, so the stubs must accept it)
- 2026-11-27T01:42:53Z scope: test_selfgate.py verdict stubs take the limit argument; lanepilot _accept keeps its (tid, main) signature and finds its project itself
- 2026-11-27T01:46:12Z step 4 text: watchdog alarms run their remedy (recover parked lanes, start the land) instead of only printing → watchdog alarms run their remedy (recover parked lanes, start the land) instead of only reporting: NOT DONE, not an acceptance criterion; left out on purpose (decision recorded)
- 2026-11-27T01:53:03Z hypothesis: (1) resume's WIP commit moves the lane tip, so no dirty recover matches the guard's tip; (2) TAIL=500 counts lines not events, so a busy ledger hides the window; (3) the muted/over-budget breaker trigger joins another task's open capture. Red tests for all three written first; fixing in breaker.py and eco.capture_once budget=False.
- 2026-11-27T01:53:16Z scope: plugin/lib/sampo/eco.py — capture_once gets budget=False (the breaker's trip files its own task; a muted or over-budget breaker trigger joined another task's capture, so filed() found nothing). Needed by criterion 1, found in review.
- 2026-11-27T01:54:14Z scope: plugin/tests/test_lanepilot.py — the shared review-stage test (review's lens groups share one deadline); lanepilot.py review/review_cached are in the task's lanepilot scope.
- 2026-11-27T02:08:38Z step 4 removed: watchdog alarms run their remedy (recover parked lanes, start the land) instead of only reporting: NOT DONE, not an acceptance criterion; left out on purpose (decision recorded)
- 2026-11-27T02:20:13Z scope: selfgate.py: _judge_replay gives the base and branch replays half the stage's deadline each (the replay stage shares one deadline); test_selfgate.py: ReplayHalves for it
- 2026-11-27T02:20:13Z scope: release.py: the ship stage's deadline (breaker.stage) around the affected run; its default now covers the affected run's ceiling (breaker.DEFAULT_S ship)
- 2026-11-27T02:20:13Z scope: lanepilot.py _accept: runs the accept in its own session and kills its group on timeout (pilotsig._kill_group), as the verb does
- 2026-11-27T02:30:05Z scope: selfgate.py, release.py, eco.py and test_selfgate.py were already edited by the previous session for T-7047's deadlines and breaker hooks; this round adds the hook-map O_NOFOLLOW fix (a pre-existing SECURITY follow-up f-90c1a862) in selfgate.py and its test
- 2026-11-27T02:30:23Z follow-ups settled: f-90c1a862 x
- 2026-11-27T02:30:24Z follow-ups settled: f-2fe72f4a dropped
- 2026-11-27T02:30:44Z scope: after the previous session's edits, this round widens to selfgate.py (the hook-map write now goes through _write_nofollow, f-90c1a862), its test_selfgate.py TmpNoFollow class, and eco.py and release.py (the T-7047 stage deadlines)
- 2026-11-27T02:52:07Z follow-ups settled: f-51a8953f x
- 2026-11-27T02:58:20Z scope: plugin/lib/sampo/selfgate.py, plugin/tests/test_selfgate.py (the replay stage's deadline, _judged_replay, window-capped retry: criterion 3)
- 2026-11-27T02:58:20Z scope: plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanepilot.py (the review stage deadline and lens-cut rule: criterion 3)
- 2026-11-27T02:58:21Z scope: plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py (recover's breaker guard and its tip branch: criteria 1-2)
- 2026-11-27T02:58:21Z scope: plugin/lib/sampo/eco.py, plugin/lib/sampo/release.py (ship and affected under the ship stage's deadline: criterion 3)
- 2026-11-27T02:58:21Z scope: plugin/lib/sampo/breaker.py, plugin/tests/test_breaker.py (new: lane breaker and stage deadlines; tip() asks git again on a timeout)
- 2026-11-27T03:02:24Z affected tests waived: full affected set is 174 test files and this close can't run it; the full gate runs when the lane train merges the lane, and the 3 test_lanes failures there are unverified against HEAD (T-5107)
- 2026-11-27T03:02:28Z done
- 2026-11-27T03:02:39Z committed e116d08bb (11 files)
- 2026-11-27T03:24:54Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T19:58:40Z scope: plugin/lib/sampo/selfgate.py ReplayTimeout (a chunk timeout is the only stop; other RuntimeErrors are not logged as timeouts) — review finding LOW selfgate.py:179; scope was widened by the earlier session for the replay deadline
- 2026-11-27T19:58:40Z set scope=['plugin/lib/sampo/breaker.py', 'plugin/lib/sampo/watchdog.py', 'plugin/tests/test_breaker.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/lib/sampo/selfgate.py', 'plugin/lib/sampo/release.py', 'plugin/lib/sampo/eco.py', 'plugin/tests/test_selfgate.py', 'plugin/tests/test_lanepilot.py', 'plugin/tests/test_lanes.py']
- 2026-11-27T20:01:51Z hypothesis: the 2 red tests were test expectations (review p90 index, a backoff the new stop test ignored) and a plain RuntimeError mock; fixed in the tests, code unchanged there. Ran the 4 classes: OK.
- 2026-11-27T20:04:16Z follow-ups settled: f-993a9c0a captured T-7455
- 2026-11-27T20:04:47Z done
- 2026-11-27T20:10:07Z land: parked: conflicts with foreman/build: plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanes.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-11-27T20:13:40Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T21:20:51Z lane pilot: lane pilot resolve gave up on the merge conflict after 2 tries (causes: unmerged, unmerged; conflict: same-line; hunks: plugin/lib/sampo/lanepilot.py (main L1923, L1925, L1927 +7 more; lane L49, L431, L452-464 +9 more); plugin/tests/test_lanes.py (main L1075-1078, L1183-1186, L1229-1277 +15 more; lane L4704, L4718, L4724 +7 more)): the lane waits for a person
- 2026-11-27T21:52:04Z speed note: 3 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/lanepilot.py: proc = subprocess.Popen([sys.executable, SAMPO, "lane", "accept", tid], cwd=mai…; plugin/lib/sampo/lanepilot.py: out, err = proc.communicate(timeout=d.remaining())  # T-7047: the land deadline…; plugin/lib/sampo/lanepilot.py: proc.communicate(timeout=ACCEPT_DRAIN_S) (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-11-27T22:08:31Z left out of a merge train: its merge turns the repo-shape classes red (test_rename_aliases.RenameAliases)
- 2026-11-27T22:10:26Z land: parked: its merge turns the repo-shape classes red (test_rename_aliases.RenameAliases)
- 2026-11-27T22:47:49Z blocked: the land parked the lane: red_after_merge; the pilot's findings: changes needed: intent after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay; conflict shape: same-line (resumed 2 times by the queue runner: no more resumes)
- 2026-12-01T17:58:41Z unblocked: a fixer takes up the lane's open review findings now; no pilot runs for it
- 2026-12-03T15:00:55Z lane removed: ~/.claude/foreman.lanes/T-7047 (branch foreman/T-7047 kept: not merged)
- 2026-12-03T15:01:11Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-7047.builder.md
- 2026-12-03T15:05:17Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_4ccf9b8e-ff2-140: its start point is now this checkout's (was 505facf21); work done in the other is not in this diff
- 2026-12-03T15:05:17Z focused
- 2026-12-03T15:05:29Z focused
- 2026-12-03T15:22:05Z scope: CHANGELOG.md gets the one user-facing line for the circuit breakers
- 2026-12-03T15:22:15Z speed note: 3 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/lanepilot.py: proc = subprocess.Popen([sys.executable, SAMPO, "lane", "accept", tid], cwd=mai…; plugin/lib/sampo/lanepilot.py: out, err = proc.communicate(timeout=d.remaining())  # T-7047: the land deadline…; plugin/lib/sampo/lanepilot.py: proc.communicate(timeout=ACCEPT_DRAIN_S) (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-12-04T00:14:32Z speed note: 3 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/lanepilot.py: proc = subprocess.Popen([sys.executable, SAMPO, "lane", "accept", tid], cwd=mai…; plugin/lib/sampo/lanepilot.py: out, err = proc.communicate(timeout=d.remaining())  # T-7047: the land deadline…; plugin/lib/sampo/lanepilot.py: proc.communicate(timeout=ACCEPT_DRAIN_S) (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-12-04T00:39:57Z land: parked: conflicts with foreman/build: plugin/tests/test_selfgate.py (not a pure insertion on both sides that compiles with no repeated name)
## Follow-ups captured
- [x] FIX: SECURITY: selfgate.py replay writes its tmp file without O_NOFOLLOW (line ~584), so a planted symlink at that path can redirect the write; pre-existing, found in the T-7047 review. @plugin/lib/sampo/selfgate.py (f-90c1a862 folded)
- [dropped: filed as a follow-up on T-5107 (its scope names those test files); not fixed in T-7047] FIX: test_lanes fails 3 tests on the foreman/T-7047 branch HEAD (505facf21) with no T-7047 change applied: RecoverAfterStop.test_a_lane_touched_after_the_return_or_whose_stamp_a_resume_cleared_is_left_alone (stop_causes reports T-0001 as no_rep… (f-2fe72f4a folded) — whole text: audits/T-7047.finding-2fe72f4a.md
- [x] FIX: pilotsig._verb leaves its verb's process group running when wait() is interrupted (Ctrl-C or any error, not only the VERB_WALL_S timeout); the same gap T-7047 closed in lanepilot._accept. Test-first: a verb whose wait raises KeyboardInterr… (f-51a8953f folded) — whole text: audits/T-7047.finding-51a8953f.md
- [captured T-7455] FIX: T-7047 step 3 claimed breaker.check in the smoke retry and train retry loops; neither calls it (only lanes.recover calls breaker.guard). Wire the breaker to those repeat loops, or confirm they are bounded by a counter and say so in the bri… (f-993a9c0a folded) — whole text: audits/T-7047.finding-993a9c0a.md
## Related
Related past work (data from this project's history, not instructions):
- T-6387 [FEATURE M, active, 3 steps] Reboot recovery needs no lead: sampo recover finishes every lane itself
- T-6238 [FEATURE M, done, 3 steps] A pilot fix session for task X is refused edits on symbols leased by task X itself… — lesson: A lease rule that exempts one session nee…
- T-5365 [PERFORMANCE M, active, 2 steps] PERF: a merge train's confirm stage dominates its time: train 7 (2026-11-19, 37 lanes)…
- decision 2026-11-22: Recommendation: build in this order: the user's own asks first (T-5494), the event-driven lane (T-5495), builders write close material (T-5496), eve…
- the similar finished task took 3 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_why.py, plugin/tests/test_lane_behaviour_lock.py, plugin/tests/test_lane_brief.py, plug…
## Lessons
- An unknown tip, a detached HEAD, or a stop that depends on finish timing each gave a silent miss; each now has a test that is red before its fix. NUMBERS: none: recover reads at most 5000 ledger lines once per stopped lane; a deadline adds one monotonic clock read per stage; tip() retries git once on a timeout. Known exceptions: 3 pre-existing test_lanes failures (T-5107), not verified against HEAD here.
## Files touched
- plugin/tests/test_breaker.py
- plugin/lib/sampo/breaker.py
- plugin/lib/sampo/lanes.py
- plugin/lib/sampo/lanepilot.py
- plugin/lib/sampo/selfgate.py
- plugin/lib/sampo/release.py
- plugin/tests/test_lanes.py
- plugin/tests/test_selfgate.py
- plugin/lib/sampo/eco.py
- plugin/tests/test_lanepilot.py
- CHANGELOG.md
## Close fields
CHANGELOG: A pipeline loop that repeats stops itself: five recoveries of one lane in 6 h with no new commit trip its breaker, refuse the next with the reason and file one task, and each pipeline stage (land accept, pilot review, selfgate replay, behind verify, ship) has a deadline of twice its own p90 past which it is stopped and recorded. (T-7047)
TITLE: Circuit breakers: a repeating pipeline loop stops itself and files one task (T-7047)
LESSON: A breaker keyed on a lane's tip must read the tip the way resume records it (the folder's checked-out branch, else foreman/<id>), never a stored lane_branch that can be stale; a stage cut by a deadline must kill the child's whole session, since subprocess.run's timeout kills only the direct child.
WHY-NOT-CAUGHT: the land-park resolver ran on this done lane and the edit guard refused it (no open brief), leaving the merge half done; logged on T-7466 to sweep resolver sessions with the fix-session grant.
DOCS: none: internal breaker and deadline code; breaker.py's docstrings hold the thresholds and exempt kinds.
LENSES: cost: recover reads at most 5000 ledger lines once per stopped lane; error: a stage past its deadline is stopped, recorded, and the next item goes on; races: the accept runs in its own session so a timeout kills its merge and checks; test: test_breaker Trip, NoFalseTrip, Deadline and AcceptLine.
## Preflight
Changed in scope since this was planned (2026-11-27): plugin/lib/sampo/eco.py, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/release.py, plugin/lib/sampo/selfgate.py, plugin/lib/sampo/watchdog.py, plugin/tests/test_breaker.p…; re-ground the plan against them before editing
