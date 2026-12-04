---
id: T-5067
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/tests/test_land_back_to_back.py]
depends_on: [T-5066]
source: user
created: 2026-11-19T05:01:26Z
updated: 2026-11-25T19:15:30Z
parent: T-4307
big_key: c2
big_sig: 302ff1cc
harness_plan: big
builder_model: haiku
base: 50a0ae3baa964f3d078d2d2155022f07ba715c98
base_tree: 6440e8134e77e33f380f54ee96de6fea9714cd2f
predict_minutes: 32
predict_attempts: 1
plan0_at: 2026-11-25T18:34:43Z
plan0_scope: [plugin/tests/test_land_back_to_back.py]
review_tree: 54d5dae752dc
ptier: trivial
ptier_why: tests only
verified: strong
builder_returned: 2026-11-25T18:47:30Z
reviewed_tip: 8027375b0beb0269b2aa7240da99e663a0e30d6a
accepted_tip: 8027375b0beb0269b2aa7240da99e663a0e30d6a
accepted_at: 1795632654.1
pilot_outcome: accepted
lane_stop: merged 2026-11-25T19:15:24Z
---
# A second land starts while the first ship runs
## Raw request
> Child c2 of T-4307 (The land never waits for a ship): A second land starts while the first ship runs
## Interpretation
T-4307's Design, the interfaces this child touches:
- none names its files: read T-4307's Design
## Assumptions (confidence)
## Acceptance criteria
- [x] two lands run back to back while one slow ship runs: the second train merges before that ship ends, one more ship follows, not two — verify with `python3 plugin/tests/run.py test_land_back_to_back`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] build the two-land fixture with a slow fake ship and assert merge times precede ship_done and the ship_done count
## Resume here
## Docs impact
none: test-only change, no user-facing docs
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_land_back_to_back` → exit 0 · Ran 0 tests in 12.1s (0 jobs, 16 at a time; slowest: ; cpu 11.4 s); 1 more green in the cache / OK [ran] [tree 2f7a44d6dfab] [world c30dcdb9a4] (2026-11-25T18:36:33Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_land_back_to_back` → exit 0 · Ran 1 tests in 10.4s (1 jobs, 16 at a time; slowest: BackToBack 9s; cpu 4.8 s) / OK [ran] [tree 2f7a44d6dfab] [world c30dcdb9a4] (2026-11-25T18:36:47Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_land_back_to_back` → exit 0 · Ran 1 tests in 14.7s (1 jobs, 16 at a time; slowest: BackToBack 13s; cpu 4.5 s) / OK [ran] [tree 9474de50dc13] [world c30dcdb9a4] (2026-11-25T18:39:39Z)
- (audit intent) `sampo:fm-reviewer ab6c2cd15b4d74530` → approve with nits, 4 findings [tree 9474de50dc13] (2026-11-25T18:42:26Z)
- (audit adversary) `sampo:fm-reviewer ab6c2cd15b4d74530` → approve with nits, 0 findings [tree 9474de50dc13] (2026-11-25T18:42:26Z)
- (step 1) `FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_land_back_to_back` → exit 0 · Ran 1 tests in 15.0s (1 jobs, 16 at a time; slowest: BackToBack 14s; cpu 4.5 s) / OK [ran] [tree 44cb407e8ef9] [world c30dcdb9a4] (2026-11-25T18:43:10Z)
- (ac 1) `python3 plugin/tests/run.py test_land_back_to_back` → exit 0 · Ran 1 tests in 33.7s (1 jobs, 16 at a time; slowest: BackToBack 14s; cpu 21.3 s) / OK [ran] [tree 44cb407e8ef9] [world c30dcdb9a4] (2026-11-25T18:44:02Z)
- (audit intent) `two reviewer passes (intent, adversary); findings fixed: two real land calls, pushes race waits, duplicate grant assertion removed; final run green uncached` → two separate lane land calls; the second merges while the first ship is held; one follow-up push; ledger order checked [tree 44cb407e8ef9] (2026-11-25T18:44:02Z)
- (audit adversary) `two reviewer passes (intent, adversary); findings fixed: two real land calls, pushes race waits, duplicate grant assertion removed; final run green uncached` → test-only; no untrusted input; uses the existing bounded pre-receive hold [tree 44cb407e8ef9] (2026-11-25T18:44:02Z)
- (audit self) `two reviewer passes (intent, adversary); findings fixed: two real land calls, pushes race waits, duplicate grant assertion removed; final run green uncached` → no findings [tree 44cb407e8ef9] (2026-11-25T18:44:02Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 54d5dae752dc] (2026-11-25T18:50:50Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 54d5dae752dc] (2026-11-25T18:50:50Z)
## Log
- 2026-11-19T05:01:26Z created
- 2026-11-25T18:34:29Z lane: ~/.claude/foreman.lanes/T-5067 on foreman/T-5067
- 2026-11-25T18:34:43Z focused
- 2026-11-25T18:34:43Z predicted from its closes: 32 min, 1 attempt(s)
- 2026-11-25T18:34:49Z focused
- 2026-11-25T18:46:51Z done
- 2026-11-25T18:47:01Z committed 8027375b0 (2 files)
- 2026-11-25T18:47:30Z fm run: its session returned; the lane pilot reviews it
- 2026-11-25T19:15:24Z merged foreman/T-5067 in merge train
- 2026-11-25T19:15:30Z lane removed: ~/.claude/foreman.lanes/T-5067
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5066 [FEATURE S, done, 1 steps] Status JSON carries the day's land medians
- T-5094 [PERFORMANCE S, done, 2 steps] Focus playbook and card notes are no input of a class that does not test them
- T-5289 [FEATURE M, done, 2 steps] Model prompt site inventory — lesson: An allowlist scan that skips one module, or matches a call by its literal base, misses the spelli…
- decision 2026-11-17: T-4581 stays open: the ship pushed through 49c11e7a6 (T-4822), and four commits that landed while it ran (T-4823, T-4543, T-4827) wait for the next …
- similar finished tasks took 1–2 steps
- start here (files T-5066 touched): plugin/tests/test_status_land_json.py, plugin/lib/sampo/measure.py, plugin/lib/sampo/cli.py
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
## Lessons
- --batch N lands every ready lane in one call: a test of two back-to-back lands must call lane land twice, with the second lane readied between the calls
## Files touched
- plugin/tests/test_land_back_to_back.py
