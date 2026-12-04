---
id: T-9029
type: FIX
tier: S
status: planned
priority: normal
scope: [docs/map/files-lib-6.md, plugin/agents/fm-builder.md, plugin/hooks/hooks.json, plugin/lib/sampo/closewriter.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/spar.py, plugin/lib/sampo/train.py, plugin/tests/test_builder_report_close.py, plugin/tests/test_close_field_writer.py, plugin/tests/test_close_fields_trailer.py, plugin/tests/test_hooks.py, plugin/tests/test_lanes.py]
depends_on: []
source: user
created: 2026-11-30T19:38:47Z
updated: 2026-12-03T15:04:48Z
asked: derived
lane_branch: foreman/T-8374
base: 4e7b8e2dd8014705345607b3a92bfc3cd6a6c38a
base_tree: 2b3a45778e1cc3e55b370fd30363807b63c804a1
predict_minutes: 14
predict_attempts: 1
plan0_at: 2026-11-30T19:38:57Z
plan0_scope: []
pilot_for: 2026-12-01T05:21:39Z
review_tree: 8192dff041c6
pilot_tip: 06a9e57269f0b86a57aa0f1de04ccdcac92f2b83
pilot_inputs: e9c2e20d7e7021d1ce2a13a720ee651d9dfc98fe0f7bfd823690d5e5502e7d7d
pilot_code: c6d3dc977504
pilot_ok: [adversary:06a9e57269f0b86a57aa0f1de04ccdcac92f2b83, edge:06a9e57269f0b86a57aa0f1de04ccdcac92f2b83]
pilot_reason: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (sampo: refused: T-9029 not accepted, nothing recorded: the close would refuse this lane: no red→green proof: sampo task prove T-9029 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or re
pilot_done_at: 2026-12-01T20:03:57Z
pilot_exc_tip: 06a9e57269f0b86a57aa0f1de04ccdcac92f2b83
pilot_exc_tries: 2
pilot_exc_code: c6d3dc977504
pilot_exc_at: 2026-12-01T20:03:57Z
run_kept: ~/.claude/foreman.lanes/T-8374
builder_model: haiku
inferred_deps: [T-8374]
inferred_why: T-8374: named in its request
deferred_to: T-9269
deferred_tree: 8192dff041c6
reviewed_tip: 970cc34fd169d44efc358f15f42de113e1824f46
ptier: risky
ptier_why: sensitive: plugin/hooks/hooks.json; hook, guard, schema or migration path: plugin/hooks/hooks.json
accepted_tip: 970cc34fd169d44efc358f15f42de113e1824f46
accepted_at: 1796083813.9
pilot_started: 1796101423
resolves: [merge_conflict@2026-12-01T02:20:59Z, changes_asked@2026-12-01T05:03:44Z, changes_asked@2026-12-01T05:04:01Z]
changes_asked: lane-pilot
changes_asked_at: 2026-12-01T19:31:35Z
changes_asked_tree: 8192dff041c6
pilot_done_for: 2026-12-01T05:21:39Z
pilot_done_tip: 06a9e57269f0b86a57aa0f1de04ccdcac92f2b83
pilot_outcome: exception
pilot_gate_key: 06a9e57269f0b86a57aa0f1de04ccdcac92f2b83|e9c2e20d7e7021d1ce2a13a720ee651d9dfc98fe0f7bfd823690d5e5502e7d7d
resume_model: sonnet
resume_why: its builder stopped with nothing running in its lane for 16.4 h and never returned (its andon: # ANDON: T-9029 review finding (intent, lanes.py _stale_stamp): restore the land-based expiry?); its uncommitted work, if any, is still in the lane: read `git status` and continue from it
parked_tip: 06a9e57269f0b86a57aa0f1de04ccdcac92f2b83
parked_for: T-10136
dead_ask_said: 06a9e57269f0b86a57aa0f1de04ccdcac92f2b83
---
# FIX: T-8374 review round 2: closewriter git hardening and parse fence, tip-subject refusal, SubagentStop timeout, LESSON contract, wiring test
## Raw request
> FIX: T-8374 review round 2: closewriter git hardening and parse fence, tip-subject refusal, SubagentStop timeout, LESSON contract, wiring test
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] the review findings on 4e7b8e2dd8 are fixed and their tests pass — verify with `pytest -q plugin/tests/test_builder_report_close.py plugin/tests/test_close_field_writer.py`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] fix each cited finding at its root, add the wiring test, run the two test modules
## Resume here
<!-- auto -->
- 2026-11-30T19:57:31Z step 1/1: fix each cited finding at its root, add the wiring test, run the two test modules
- git: foreman/T-8374; 8 uncommitted: plugin/agents/fm-builder.md, plugin/hooks/hooks.json, plugin/lib/sampo/closewriter.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/train.py, plugin/tests/test_builder_report_close.py, plugin/tests/test_close_field_writer.py, plugin/tests/test_hooks.py
- failures met: assertionerror: none is not true : 0:0:0 land --merged: 0 lane(s) already on the trunk: 0…; python0: no module named pytest; fatal: unable to resolve revision: -a0
## Docs impact
## Verification evidence
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 4bb691fa7623] (2026-11-30T21:15:01Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 4bb691fa7623] (2026-11-30T21:15:02Z)
- (step 1) `python3 plugin/tests/run.py test_builder_report_close test_close_field_writer test_close_fields_trailer` → exit 0 · Ran 0 tests in 15.4s (0 jobs, 14 at a time; slowest: ; cpu 13.1 s); 89 more green in the cache / OK [ran] [tree bb8ab2c7435c] [world c30dcdb9a4] (2026-11-30T22:56:45Z)
- (audit intent) `sampo:fm-reviewer a4df4a9360fd832ed` → approve with nits, 0 findings [tree bb8ab2c7435c] (2026-11-30T23:00:37Z)
- (audit adversary) `sampo:fm-reviewer a4df4a9360fd832ed` → approve with nits, 0 findings [tree bb8ab2c7435c] (2026-11-30T23:00:37Z)
- (step 1) `python3 plugin/tests/run.py test_builder_report_close test_close_field_writer test_close_fields_trailer` → exit 0 · Ran 85 tests in 52.6s (29 jobs, 14 at a time; slowest: RefusedThenRepaired 5s, CloseFieldsTrailer.test_trailers_older_than_the_walk_are_not_read 5s, CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers 4s; cpu 68.6 s; waited 25 s of 53 s wall for a slot (48%), 198 s summed over jobs); 8 more green in the cache / OK [ran] [tree 3de4d463c4ba] [world c30dcdb9a4] (2026-11-30T23:08:55Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 3de4d463c4ba] (2026-12-01T00:09:37Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 3de4d463c4ba] (2026-12-01T00:09:39Z)
- (audit intent) `fm audit run (findings deferred to T-9141)` → ok [tree 3de4d463c4ba] (2026-12-01T00:09:41Z)
- (audit edge) `fm audit run (findings deferred to T-9141)` → ok [tree 3de4d463c4ba] (2026-12-01T00:09:45Z)
- (audit maintainer) `fm audit run (findings deferred to T-9141)` → ok [tree 3de4d463c4ba] (2026-12-01T00:09:46Z)
- (ac 1) `pytest -q plugin/tests/test_builder_report_close.py plugin/tests/test_close_field_writer.py` → exit 0 · ............................................................. [100%] / 61 passed, 11 subtests passed in 56.59s [ran] [tree 6ecf99bdd6d460947435f1e01025392aefffd0c6] [world c30dcdb9a4] (2026-12-01T02:24:20Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 6ecf99bdd6d4] (2026-12-01T02:36:10Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 6ecf99bdd6d4] (2026-12-01T02:36:10Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 6ecf99bdd6d4] (2026-12-01T02:36:11Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 6ecf99bdd6d4] (2026-12-01T02:36:11Z)
- (ac 1) `pytest -q plugin/tests/test_builder_report_close.py plugin/tests/test_close_field_writer.py` → exit 0 · ............................................................. [100%] / 61 passed, 11 subtests passed in 11.58s [ran] [tree a7df71b9a9a46a6322ef8d1155ad43ace51d8338] [world c30dcdb9a4] (2026-12-01T05:21:52Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a7df71b9a9a4] (2026-12-01T05:34:18Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree a7df71b9a9a4] (2026-12-01T05:34:18Z)
- (ac 1) `pytest -q plugin/tests/test_builder_report_close.py plugin/tests/test_close_field_writer.py` → exit 0 · ............................................................. [100%] / 61 passed, 11 subtests passed in 33.44s [ran] [tree 8192dff041c6e9440003da5af03f5ab4473d6288] [world c30dcdb9a4] (2026-12-01T05:36:48Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 8192dff041c6] (2026-12-01T05:53:04Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 8192dff041c6] (2026-12-01T05:53:05Z)
- (audit intent) `fm audit run (findings deferred to T-9269)` → ok [tree 8192dff041c6] (2026-12-01T05:53:06Z)
- (audit operator) `fm audit run (findings deferred to T-9269)` → ok [tree 8192dff041c6] (2026-12-01T05:53:07Z)
- (audit maintainer) `fm audit run (findings deferred to T-9269)` → ok [tree 8192dff041c6] (2026-12-01T05:53:09Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 8192dff041c6] (2026-12-01T14:01:51Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 8192dff041c6] (2026-12-01T14:01:52Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 8192dff041c6] (2026-12-01T19:40:15Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 8192dff041c6] (2026-12-01T19:40:16Z)
- (audit intent) `fm audit run (findings deferred to T-9269)` → ok [tree 8192dff041c6] (2026-12-01T19:40:17Z)
- (audit operator) `fm audit run (findings deferred to T-9269)` → ok [tree 8192dff041c6] (2026-12-01T19:40:17Z)
- (audit maintainer) `fm audit run (findings deferred to T-9269)` → ok [tree 8192dff041c6] (2026-12-01T19:40:18Z)
- (audit intent) `fm audit run (findings deferred to T-9269)` → ok [tree 8192dff041c6] (2026-12-01T20:03:44Z)
- (audit adversary) `fm audit run (findings deferred to T-9269)` → ok [tree 8192dff041c6] (2026-12-01T20:03:45Z)
- (audit edge) `fm audit run (findings deferred to T-9269)` → ok [tree 8192dff041c6] (2026-12-01T20:03:45Z)
- (audit operator) `fm audit run (findings deferred to T-9269)` → ok [tree 8192dff041c6] (2026-12-01T20:03:46Z)
- (audit maintainer) `fm audit run (findings deferred to T-9269)` → ok [tree 8192dff041c6] (2026-12-01T20:03:46Z)
- (ac 1) `pytest -q plugin/tests/test_builder_report_close.py plugin/tests/test_close_field_writer.py` → ✗ exit 4 (never ran: no tests ran) · ERROR: file or directory not found: plugin/tests/test_builder_report_close.py / no tests ran in 0.00s [ran] [world c30dcdb9a4] (2026-12-03T15:04:48Z)
## Log
- 2026-11-30T19:38:47Z created
- 2026-11-30T19:38:57Z focused
- 2026-11-30T19:38:57Z predicted from its closes: 14 min, 1 attempt(s)
- 2026-11-30T19:39:11Z focused
- 2026-11-30T21:15:06Z lane pilot: changes needed: adversary, edge, operator after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-30T21:31:07Z lane pilot: reviewed at 36a5196820ca, changes needed: waiting for the builder's next commit
- 2026-11-30T22:16:09Z set scope=['docs/map/files-lib-6.md', 'plugin/agents/fm-builder.md', 'plugin/hooks/hooks.json', 'plugin/lib/sampo/closewriter.py', 'plugin/lib/sampo/core.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/spar.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_builder_report_close.py', 'plugin/tests/test_close_field_writer.py', 'plugin/tests/test_close_fields_trailer.py', 'plugin/tests/test_hooks.py', 'plugin/tests/test_lanes.py']
- 2026-11-30T22:16:17Z scope widened: core.py (defang imperatives), hooks.json (builder-matched SubagentStopReport), hooks.py, closewriter.py, train.py: each cited finding's root is in these files
- 2026-12-01T02:20:57Z land: parked: conflicts with foreman/build: plugin/lib/sampo/lanes.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-12-01T02:23:17Z lane pilot: a headless agent resolved the merge conflict; it returns to the review
- 2026-12-01T02:36:45Z lane pilot: changes needed: intent after 1 fix round (the fix session made no commit (it changed nothing): I made no code edits this round. The finding needs a scope decision I can't settle without git, so I raised an andon instead.- **Finding:** the T-7008 land-expiry removal ships in `_stale_stamp` (`plugin/l
- 2026-12-01T02:57:29Z decision (lead, answers the T-8374 andon): the T-7008 land-expiry removal in _stale_stamp is T-7008's own criterion: T-7008 is a member of batch T-8374 (test_lanes.StaleBuilderStamp), so it ships. The 11-30 22:16 decision dropped only the lane heartbeat follow-up, not the removal; no revert.
- 2026-12-01T02:58:17Z follow-ups settled: f-ce508e8e captured T-9202
- 2026-12-01T03:36:32Z lane pilot: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-12-01T05:21:39Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-12-01T05:53:24Z lane pilot: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (sampo: refused: T-9029 not accepted, nothing recorded: the close would refuse this lane: no red→green proof: sampo task prove T-9029 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or re
- 2026-12-01T06:46:57Z lane pilot: reviewed at 06a9e57269f0, changes needed: waiting for the builder's next commit
- 2026-12-01T09:33:11Z lane pilot: reviewed at 06a9e57269f0, changes needed: waiting for the builder's next commit
- 2026-12-01T10:40:57Z lane pilot: reviewed at 06a9e57269f0, changes needed: waiting for the builder's next commit
- 2026-12-01T12:52:03Z lane pilot: reviewed at 06a9e57269f0, changes needed: waiting for the builder's next commit
- 2026-12-01T16:06:40Z lane pilot: reviewed at 06a9e57269f0, changes needed: waiting for the builder's next commit
- 2026-12-01T16:59:40Z lane pilot: reviewed at 06a9e57269f0, changes needed: waiting for the builder's next commit
- 2026-12-01T20:03:57Z lane pilot: sampo: refused: T-9029 not accepted, nothing recorded: the close would refuse this lane: no red→green proof: sampo task prove T-9029 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-9029 --ru
- 2026-12-02T17:18:19Z blocked: its builder stopped with nothing running in its lane for 16.4 h and never returned (its andon: # ANDON: T-9029 review finding (intent, lanes.py _stale_stamp): restore the land-based expiry?); its uncommitted work, if any, is still in the lane: read `git status` and continue from it (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-03T15:04:41Z lane removed: ~/.claude/foreman.lanes/T-8374 (branch foreman/T-8374 kept: not merged)
- 2026-12-03T15:04:43Z unblocked
## Follow-ups captured
- [captured T-9202] FEATURE: SECURITY (LOW): core._INSTRUCTION's line-start imperative now opens with [ \t]* (T-9029 round-1 fix), so a lesson line indented with a non-breaking or other unicode space ('\u00a0never skip the gates') is no longer defanged; use [^\S\n]* t… (f-ce508e8e folded) — whole text: audits/T-9029.finding-ce508e8e.md
## Related
Related past work (data from this project's history, not instructions):
- T-9028 [FIX M, planned, 1 steps] FIX: review round 2 for T-8374: close-writer git hardening, SubagentStop wiring, fence-tolerant parse, builder LESSON contract, tests
- T-6524 [FEATURE M, done, 3 steps] The land writes its own close paperwork: a reused Haiku writer drafts the CHANGELOG line… — lesson: derive an automated paperwork field…
- T-6659 [FIX L, active, 9 steps] Batch: An active task's focus dropped without …; Merge train probes run each lane on the…; T-4487 follow-ups: a securit… — lesson: a fix …
- decision 2026-11-27: [confidence: 65%] Criterion 8: the headless pins run hardened git (rev-parse, symbolic-ref via _headless_git) before the config refusal. Kept: they …
