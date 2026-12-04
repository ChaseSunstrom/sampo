---
id: T-5089
type: FEATURE
tier: S
status: done
priority: normal
scope: [plugin/lib/sampo/doctor.py, plugin/tests/test_doctor_hook_fallback.py]
depends_on: [T-5088]
source: user
created: 2026-11-19T06:10:16Z
updated: 2026-11-26T03:07:03Z
parent: T-4308
big_key: c4
big_sig: 7a4794ec
harness_plan: big
base: 59c2fa735727f36b1bfd07415ba0851ba8f6161c
base_tree: 9d741c7e7ce850141c413e45839dfa2d3f4f7042
predict_minutes: 24
predict_attempts: 1
plan0_at: 2026-11-25T23:40:56Z
plan0_scope: [plugin/lib/sampo/doctor.py, plugin/tests/test_doctor_hook_fallback.py]
review_tree: 6e8daade5be7
changes_asked: lane-pilot
changes_asked_at: 2026-11-25T23:51:55Z
changes_asked_tree: 6604c3b7dc7e
ptier: small
ptier_why: claimed S
verified: strong
builder_returned: 2026-11-25T23:49:43Z
pilot_tip: 56a08d68261e2476ad224fe8852134d995efd672
pilot_code: 39d00cbaae73
pilot_ok: [adversary:56a08d68261e2476ad224fe8852134d995efd672]
pilot_outcome: accepted
reviewed_tip: 51e94fa122b7669c9c7fb71569f8e2c335add622
accepted_tip: 51e94fa122b7669c9c7fb71569f8e2c335add622
accepted_at: 1795662028.6
lane_stop: merged 2026-11-26T03:07:01Z
---
# Doctor names a hook fallback
## Raw request
> Child c4 of T-4308 (Live at once, proved behind): Doctor names a hook fallback
## Interpretation
T-4308's Design, the interfaces this child touches:
- note: existing (code, review): doctor check_hook_errors (plugin/lib/sampo/doctor.py near 1775) already shows a committed-library fallback line as a WARN hook error; c4 adds the named FAIL for a fallback beside it.
## Assumptions (confidence)
## Acceptance criteria
- [x] a hooks.log with a fallback line in the last 24 h makes sampo doctor report hooks on fallback as FAIL naming the tree used and the error; no such line gives PASS — verify with `python3 plugin/tests/run.py test_doctor_hook_fallback`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] check_hook_fallback reads the fallback lines c2 and c3 write and registers beside the hook errors check
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_doctor_hook_fallback test_doctor test_docs` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-5089 / ✓ exit 0 (41.5 s) · OK [ran] [tree d88e151c0538] [world c30dcdb9a4] (2026-11-25T23:44:13Z)
- (step 1) `python3 plugin/tests/run.py test_doctor_hook_fallback test_doctor test_docs` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-5089 / ✓ exit 0 (41.5 s) · OK [ran] [tree d88e151c0538] [world c30dcdb9a4] (2026-11-25T23:44:13Z)
- (ac 1) `python3 plugin/tests/run.py test_doctor_hook_fallback` → exit 0 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-5089 / ✓ exit 0 (14.6 s) · OK [ran] [tree 33e5b06847dd] [world c30dcdb9a4] (2026-11-25T23:47:47Z)
- (ac 1) `python3 plugin/tests/run.py test_doctor_hook_fallback` → exit 0 · reused: the same command passed on this tree and world at 2026-11-25T23:47:47Z [ran] [tree 33e5b06847dd] [world c30dcdb9a4] (2026-11-25T23:48:51Z)
- `python3 plugin/tests/run.py test_doctor_hook_fallback test_doctor` → exit 0 · Ran 114 tests in 38.5s (44 jobs, 16 at a time; slowest: ViewsRepair 6s, Fits 4s, LockProbe 4s; cpu 55.1 s; waited 16 s of 39 s wall for a slot (41%), 133 s summed over jobs); 91 more green in the cache / OK [ran] [tree 33e5b06847dd] [world c30dcdb9a4] (2026-11-25T23:48:51Z)
- (audit intent) `self diff read plus one fm-reviewer pass (haiku); both test findings fixed with real-writer and real-doctor tests` → green-tree writers not in this base, so a writer-message drift test was added; wiring now tested through sampo doctor; 24 h FAIL kept as the criterion asks [tree 33e5b06847dd] (2026-11-25T23:48:51Z)
- (audit adversary) `self diff read plus one fm-reviewer pass (haiku); both test findings fixed with real-writer and real-doctor tests` → log text is stripped by c.plain, match anchored to the message start; unreadable or twice-rotated log passes (older gap, noted on T-5241) [tree 33e5b06847dd] (2026-11-25T23:48:51Z)
- (audit self) `self diff read plus one fm-reviewer pass (haiku); both test findings fixed with real-writer and real-doctor tests` → no findings [tree 33e5b06847dd] (2026-11-25T23:48:51Z)
- `python3 plugin/tests/run.py test_doctor_hook_fallback test_doctor` → exit 0 · reused: the same command passed on this tree and world at 2026-11-25T23:48:51Z [ran] [tree 33e5b06847dd] [world c30dcdb9a4] (2026-11-25T23:49:09Z)
- (audit intent) `self diff read plus one fm-reviewer pass (haiku); both test findings fixed with real-writer and real-doctor tests` → green-tree writers not in this base, so a writer-message drift test was added; wiring now tested through sampo doctor; 24 h FAIL kept as the criterion asks [tree 33e5b06847dd] (2026-11-25T23:49:09Z)
- (audit adversary) `self diff read plus one fm-reviewer pass (haiku); both test findings fixed with real-writer and real-doctor tests` → log text is stripped by c.plain, match anchored to the message start; unreadable or twice-rotated log passes (older gap, noted on T-5241) [tree 33e5b06847dd] (2026-11-25T23:49:09Z)
- (audit self) `self diff read plus one fm-reviewer pass (haiku); both test findings fixed with real-writer and real-doctor tests` → no findings [tree 33e5b06847dd] (2026-11-25T23:49:09Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree f48ad2f037dd] (2026-11-25T23:51:17Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 6604c3b7dc7e] (2026-11-25T23:52:38Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 6604c3b7dc7e] (2026-11-26T02:59:37Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 6e8daade5be7] (2026-11-26T03:00:27Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 6e8daade5be7] (2026-11-26T03:00:27Z)
## Log
- 2026-11-19T06:10:16Z created
- 2026-11-25T23:40:44Z lane: ~/.claude/foreman.lanes/T-5089 on foreman/T-5089
- 2026-11-25T23:40:56Z focused
- 2026-11-25T23:40:56Z predicted from its closes: 24 min, 1 attempt(s)
- 2026-11-25T23:41:03Z focused
- 2026-11-25T23:49:14Z affected tests waived: sampo run worker: the gates run once when the lane merges (T-6441); own test_doctor_hook_fallback, test_doctor and test_docs pass
- 2026-11-25T23:49:17Z done
- 2026-11-25T23:49:24Z committed c6559808d (3 files)
- 2026-11-25T23:49:43Z fm run: its session returned; the lane pilot reviews it
- 2026-11-26T03:07:01Z merged foreman/T-5089 in merge train
- 2026-11-26T03:07:03Z lane removed: ~/.claude/foreman.lanes/T-5089
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5088 [FEATURE M, done, 2 steps] A guard or gate that raises on the live tree is answered by the green tree — lesson: Test a raise path with a counting second tree, not…
- T-5085 [FEATURE M, done, 1 steps] Hook entry falls back to the green tree, not only HEAD — lesson: a fallback that reads a second copy needs its own mirror-hash and WATC…
- T-5083 [FEATURE M, blocked, 1 steps] The behind gate runs every check the front skipped
- decision 2026-10-22: [costly] Accepted the plugin supply baseline on 2026-10-22: code-review, context7, frontend-design, security-guidance, skill-creator (claude-plugins…
- similar past tasks were M: consider --tier M
- similar finished tasks took 1–2 steps
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_doctor.py, plugin/tests/test_scratch_root.py
## Preflight
Changed in scope since this was planned (2026-11-19): plugin/lib/sampo/doctor.py; re-ground the plan against them before editing
## Files touched
- plugin/tests/test_doctor_hook_fallback.py
- plugin/lib/sampo/doctor.py
