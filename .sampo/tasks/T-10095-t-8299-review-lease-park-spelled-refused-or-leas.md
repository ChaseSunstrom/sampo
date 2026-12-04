---
id: T-10095
type: FIX
tier: S
status: active
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, plugin/lib/sampo/serve.py, CHANGELOG.md]
depends_on: []
source: user
created: 2026-12-02T16:30:47Z
updated: 2026-12-03T18:17:56Z
asked: derived
lane: ~/.claude/foreman.lanes/T-8299
lane_branch: foreman/T-8299
base: ac3c2406c287369d9f63bf7cda3d5928a4e0fa9f
base_tree: 9891611a279222a7434e6a6d2bf6ef86972350ee
predict_minutes: 18
predict_attempts: 1
plan0_at: 2026-12-02T16:30:55Z
plan0_scope: []
lane_started: 2026-12-02T16:31:13Z
ptier: small
ptier_why: claimed S
verified: strong
review_tree: 56a67fed4c3f
pilot_tip: 3389d639813bcb01fcbc2b78d80f05aa0e57790b
pilot_inputs: 3b135fdb6b7b0e5c89f10da56b32ac9293da27b9ff3a360931211a6cd551e400
pilot_code: 689ba8f5e534
pilot_ok: [adversary:3389d639813bcb01fcbc2b78d80f05aa0e57790b]
pilot_reason: reviewed at 3389d639813b, changes needed: waiting for the builder's next commit
pilot_for: tip:3389d639813bcb01fcbc2b78d80f05aa0e57790b
pilot_done_at: 2026-12-03T18:17:56Z
pilot_exc_tip: 3389d639813bcb01fcbc2b78d80f05aa0e57790b
pilot_exc_tries: 3
pilot_exc_code: 689ba8f5e534
pilot_exc_at: 2026-12-03T18:17:56Z
run_kept: ~/.claude/foreman.lanes/T-8299
resume_why: the lane pilot left it at 'changes needed: waiting for the builder's next commit'; open findings: +2 more findings (sampo task show T-10095); its andon: # ANDON: T-8299 fix round 1: which runner additions are this lane's to remove? (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane); the pilot's findings: reviewed at 561cab7e1ab6, changes needed: waiting for the builder's next commit
recoveries: [run_unfinished@2026-12-02T17:14:19Z]
deferred_to: T-10434
deferred_tree: 56a67fed4c3f
changes_asked: lane-pilot
changes_asked_at: 2026-12-03T16:23:32Z
changes_asked_tree: 56a67fed4c3f
pilot_relayed: 2026-12-03T16:24:56Z
pilot_done_for: tip:3389d639813bcb01fcbc2b78d80f05aa0e57790b
pilot_done_tip: 3389d639813bcb01fcbc2b78d80f05aa0e57790b
pilot_outcome: exception
---
# T-8299 review: lease park spelled refused or leased is one wait (held_back, resume_cause)
## Raw request
> T-8299 review: lease park spelled refused or leased is one wait (held_back, resume_cause)
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] LeasedSpelling passes — verify with `python3 plugin/tests/run.py test_lanes -k LeasedSpelling`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] one _leased helper used by held_back, resume_cause, stop_causes; test drives the train's Log line
## Resume here
## Docs impact
none: lane internals
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanes -k LeasedSpelling` → exit 0 · Ran 1 tests in 3.2s (1 jobs, 14 at a time; slowest: LaneRecovery 1s; cpu 1.7 s) / OK [ran] [tree 4c3be5ded8f6] [world c30dcdb9a4] (2026-12-02T16:34:13Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes -k LeasedSpelling` → exit 0 · reused: the same command passed on this tree and world at 2026-12-02T16:34:13Z [ran] [tree 4c3be5ded8f6] [world c30dcdb9a4] (2026-12-02T16:34:25Z)
- (audit intent) `sampo:fm-reviewer pass on the merged lane (intent, edge): lease spelling bug fixed test-first (LeasedSpelling red on awaiting_merge, green after _leased helper); CHANGELOG reworded; _hot_numbers_gap base validated; follow-ups captured (T-8389, T-10096)` → carry stays clean-merge only, recorded in CHANGELOG [tree 4c3be5ded8f6] (2026-12-02T16:34:25Z)
- (audit edge) `sampo:fm-reviewer pass on the merged lane (intent, edge): lease spelling bug fixed test-first (LeasedSpelling red on awaiting_merge, green after _leased helper); CHANGELOG reworded; _hot_numbers_gap base validated; follow-ups captured (T-8389, T-10096)` → both lease stamp spellings offered again when the lease ends and held while it lasts [tree 4c3be5ded8f6] (2026-12-02T16:34:25Z)
- (audit adversary) `sampo:fm-reviewer pass on the merged lane (intent, edge): lease spelling bug fixed test-first (LeasedSpelling red on awaiting_merge, green after _leased helper); CHANGELOG reworded; _hot_numbers_gap base validated; follow-ups captured (T-8389, T-10096)` → base hash check closes option injection into git diff; no new sink [tree 4c3be5ded8f6] (2026-12-02T16:34:25Z)
- (audit self) `sampo:fm-reviewer pass on the merged lane (intent, edge): lease spelling bug fixed test-first (LeasedSpelling red on awaiting_merge, green after _leased helper); CHANGELOG reworded; _hot_numbers_gap base validated; follow-ups captured (T-8389, T-10096)` → no findings [tree 4c3be5ded8f6] (2026-12-02T16:34:25Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 4c3be5ded8f6] (2026-12-02T16:41:56Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 4c3be5ded8f6] (2026-12-02T16:41:57Z)
- (ac 1) `cd ~/.claude/foreman.lanes/T-8299 && timeout 600 python3 plugin/tests/run.py test_lanes -k LeasedSpelling 2>&1 | tail -8` → exit 0 · Ran 1 tests in 30.9s (1 jobs, 14 at a time; slowest: LaneRecovery 2s; cpu 2.2 s; waited 20 s of 31 s wall for a slot (65%), 20 s summed over jobs) / OK [ran] [tree 4c3be5ded8f6] [world c30dcdb9a4] (2026-12-03T06:06:31Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 56a67fed4c3f] (2026-12-03T16:24:23Z)
- (audit intent) `fm audit run (findings deferred to T-10434)` → ok [tree 56a67fed4c3f] (2026-12-03T16:24:26Z)
## Log
- 2026-12-02T16:30:47Z created
- 2026-12-02T16:30:55Z focused
- 2026-12-02T16:30:55Z predicted from its closes: 18 min, 1 attempt(s)
- 2026-12-02T16:31:07Z focused
- 2026-12-02T16:34:14Z set scope=['plugin/lib/sampo/lanes.py', 'plugin/tests/test_lanes.py', 'plugin/lib/sampo/serve.py', 'CHANGELOG.md']
- 2026-12-02T16:34:56Z done
- 2026-12-02T16:35:16Z committed 561cab7e1a (4 files)
- 2026-12-02T17:10:15Z lane pilot: reviewed at 561cab7e1ab6, changes needed: waiting for the builder's next commit
- 2026-12-02T19:27:55Z lane pilot: reviewed at 561cab7e1ab6, changes needed: waiting for the builder's next commit
- 2026-12-02T21:03:12Z lane pilot: reviewed at 561cab7e1ab6, changes needed: waiting for the builder's next commit
- 2026-12-02T22:24:27Z lane pilot: reviewed at 561cab7e1ab6, changes needed: waiting for the builder's next commit
- 2026-12-02T23:24:40Z lane pilot: reviewed at 561cab7e1ab6, changes needed: waiting for the builder's next commit
- 2026-12-03T00:23:34Z lane pilot: reviewed at 561cab7e1ab6, changes needed: waiting for the builder's next commit
- 2026-12-03T01:30:37Z lane pilot: reviewed at 561cab7e1ab6, changes needed: waiting for the builder's next commit
- 2026-12-03T03:44:46Z lane pilot: reviewed at 561cab7e1ab6, changes needed: waiting for the builder's next commit
- 2026-12-03T16:25:03Z lane pilot: changes needed: intent, adversary after 1 fix round (sampo: refused: T-10095 not accepted, nothing recorded: the close would refuse this lane: edited outside scope [plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, plugin/lib/sampo/serve.py, CHANGELOG.md]: plugin/lib/sampo/pilotsig.py, plugin/t
- 2026-12-03T17:13:00Z lane pilot: reviewed at 3389d639813b, changes needed: waiting for the builder's next commit
- 2026-12-03T18:17:56Z lane pilot: reviewed at 3389d639813b, changes needed: waiting for the builder's next commit
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-9049 [FIX M, blocked, 9 steps] Bottlenecks round 2: union-file leases, merged-not-done closes, L briefs, andon brief check, trunk-red auto-fixer, ando… — lesson: A rat…
- decision 2026-12-01: A lease park is stamped leased (no stop cause), not refused: the T-8705 test in test_lanes now expects leased
- T-8969 [FIX M, active, 2 steps] A land parks gated lanes for builder leases taken mid-gate, and a lease-parked lane waits for the next land
- T-6620 [FIX M, done, 8 steps] Batch: A builder edited a file whose lease ano…; A lane's edits are credited to the sess…; A whole-file lease on cli.py… — lesson: A state …
- similar past tasks were M: consider --tier M
- the similar finished task took 8 steps
## Regression test
test_LeasedSpelling_a_lease_park_with_the_trains_log_line_is_one_wait_however_it_is_stamped: red on awaiting_merge before the helper, green after
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- a rewrite in a reader (_stop) must be mirrored by every caller that tests the raw spelling: one helper
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/sampo/lanes.py
- CHANGELOG.md
- plugin/lib/sampo/serve.py
