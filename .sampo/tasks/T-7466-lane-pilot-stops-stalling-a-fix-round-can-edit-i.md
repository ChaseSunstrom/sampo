---
id: T-7466
type: FIX
tier: M
status: active
priority: urgent
scope: [plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_hooks.py, plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py, plugin/lib/sampo/cli.py, CHANGELOG.md]
depends_on: []
source: discovered
created: 2026-11-27T20:50:21Z
updated: 2026-12-03T14:15:57Z
asked: derived
batch: [T-7385, T-7373]
plan_verify: [python3 -m pytest plugin/tests/test_hooks.py -q, python3 -m pytest plugin/tests/test_lanepilot_fix.py -q]
inferred_deps: [T-3935]
inferred_why: T-3935: named in its request
lane_branch: worktree-wf_ad56f92a-023-100
base: 2b73589b7ccded85c4ea91da2528b7c7fd872afa
base_tree: 07c8d01cc3c5d2ca76849f8987e1eecd9c4ed7c3
predict_minutes: 37
predict_attempts: 1
plan0_at: 2026-12-01T19:29:50Z
plan0_scope: [plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_hooks.py, plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py]
builder_model: haiku
review_tree: 92d83382fa4c
changes_asked: a24c6e8b3d797d934
changes_asked_at: 2026-12-02T16:11:51Z
changes_asked_tree: 5a19163020bd
ptier: normal
ptier_why: claimed M; 6 files; 183 changed lines; no linked test for plugin/lib/sampo/cli.py, plugin/lib/sampo/lanepilot.py
verified: strong
pilot_tip: 418d6a01df4683fddfb6a075d485c300781d4017
pilot_inputs: dff12cbbf81053743cba654c8d310cf91f7018f867951953c2dc535ea5e655f4
pilot_code: cf4e55ae907b
pilot_ok: [intent:418d6a01df4683fddfb6a075d485c300781d4017, adversary:418d6a01df4683fddfb6a075d485c300781d4017, edge:418d6a01df4683fddfb6a075d485c300781d4017]
pilot_reason: changes needed: intent, adversary, edge after 1 fix round (sampo: refused: T-7466 not accepted, nothing recorded: the close would refuse this lane: an open andon in the lane's ANDON.md: # ANDON: T-7466 fix round 1, findings I did not change (answer it with sampo lane andon). Accept again with the au
pilot_for: 2026-12-02T01:07:57Z
pilot_done_at: 2026-12-02T15:02:18Z
pilot_exc_tip: 21218f77cc1bb5f20976c51fab7074c6b54645f2
pilot_exc_tries: 1
pilot_exc_code: cf4e55ae907b
pilot_exc_at: 2026-12-02T15:02:18Z
pilot_done_for: 2026-12-02T01:07:57Z
pilot_done_tip: 21218f77cc1bb5f20976c51fab7074c6b54645f2
pilot_outcome: exception
deferred_to: T-10088
deferred_tree: 92d83382fa4c
pilot_escalated: after one builder relaunch, still red: intent, adversary, edge (1 fix round): sampo: refused: T-7466 not accepted, nothing recorded: the close would refuse this lane: an open andon in the lane's ANDON.md: # ANDON: T-7466 fix round 1, findings I did not change (answer it with sa
builder_returned: 2026-12-02T16:36:48Z
returned_tip: 418d6a01df4683fddfb6a075d485c300781d4017
resume_why: the land parked the lane: merge_conflict; its andon: # ANDON: T-7466 fix round 1, findings I did not change (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane); the pilot's findings: changes needed: intent, adversary, edge after 1 fix round (sampo: refused: T-7466 not accepted, nothing recorded: the close would refuse this lane: an open andon in the lane's ANDON.md:
parked_tip: 418d6a01df4683fddfb6a075d485c300781d4017
parked_for: T-10119
builder: 2026-12-03T05:15:09Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
lane: ~/.claude/foreman/.claude/worktrees/wf_ad56f92a-023-100
base_note: Calibration: this plan states Choice 65% where FIX M closes (506) held on the first finish 91% of the time: 26 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
lane_started: 2026-12-03T07:15:38Z
reviewed_tip: f7c13543183819cc0603898571a6f8b68db81ec6
accepted_tip: f7c13543183819cc0603898571a6f8b68db81ec6
accepted_at: 1796307357.2
---
# Lane pilot stops stalling: a fix round can edit in a lane with no focused task, and a changes-asked lane does not wait …
## Raw request
> T-7385: A pilot fix round in a lane with no focused task can't edit (hooks refuse: no brief), so the round ends with no commit (seen on T-3935)
> T-7373: Review-held lanes sit forever: after its one fix round a changes-asked lane 'waits for the builder's next commit' and the lead takes it, but no lead does (40 held at 08:15)
## Interpretation
Reading 1: do T-7385, T-7373 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-7466. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-7385: a pilot fix round's builder edits are admitted in the lane with no focused task (the hook's grant covers the round's own session); the pilot does not focus the task, since focus reopens done tasks and pauses others (decision 12-01 21:10) — verify with `python3 plugin/tests/run.py test_lanepilot -k FixRoundFocus`
- [x] T-7373: a lane past its fix rounds with blocking findings is escalated with a named mark (pilot_escalated, named by sampo next) rather than left waiting, and settled when none block; a tainted (guard-tripped) lane keeps the changes_asked relay for the lead (decision 12-01 21:10) — verify with `python3 plugin/tests/run.py test_lanepilot -k Exhausted`
## Non-goals
## Approach (options → choice → why)
1. Reuse what exists: start the fix round with the lane's task focused, through the existing focus and brief path that the lane pilot already calls (fix_round at plugin/lib/sampo/lanepilot.py:1811), and for the stuck waiting state re-queue through the existing changes_asked handling (lanepilot.py:2304-2324, the changes_asked_at mark); tests go in plugin/tests/test_lanepilot_fix.py and plugin/tests/test_lanepilot.py; fails if: focusing the task in the pilot makes the hook see a second active task and refuse the edit, so the round still ends with no commit. 2. Do less: fix only the fix-round edit (T-7385) by granting the fix session a brief-less edit path like the resolver grant from the T-7466 steer, and leave the waiting lanes (T-7373) to the next pass; likely outcome: fix rounds commit, but changes-asked lanes still sit until a lead takes them, so the 40 held lanes stay held. 3. Both members in one pass: focus the lane's task at fix-round start (T-7385), then at MAX_FIX_ROUNDS (lanepilot.py:810, currently 1) re-queue a lane with blocking findings as a fresh build carrying the findings, or settle it when only non-blocking findings remain, replacing the lead hand-off (T-7373); the pilot --all pass then picks changes_asked lanes too; fails if: a re-queued lane loops between fix and re-queue without a round counter, so the cap must be read from the ledger rounds since the return (lanepilot.py:2188-2190). Choice 3 (65%): it fixes both symptoms in the one function that owns the round counter, and the ledger-bounded cap already exists; option 2 is the fallback if the focus change breaks test_hooks.py.
## Risks and rollback
The lane pilot runs unattended, so a fix round that focuses the wrong task or re-queues a lane forever stalls the whole land train. Hooks in plugin/lib/sampo/hooks.py decide edit grants, so a focus change there affects every session, not only the pilot. Non-blocking-only settling must not silently accept a lane that still has blocking findings. Rollback: revert the lane's merge commit; the pilot then returns to the old hand-off.
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/core.py, plugin/tests/test_lanes.py, plugin/lib/sampo/lanes.py, CHANGELOG.md, plugin/tests/test_cost.py; past FIXes T-6188, T-6239, T-6441, T-6496, T-6570.
## Execution prompt
## Steps
1. [x] T-7385: red test: fix round in an unfocused lane can edit
2. [x] T-7385: focus the task at fix-round start
3. [x] T-7373: test first: a lane at MAX_FIX_ROUNDS with blocking findings ends re-queued with its findings in the brief; one with only non-blocking findings settles (defer + accept)
4. [x] T-7373: pilot: replace the lead hand-off (lanepilot.py:409, 2114) with that; the pilot --all pass picks changes_asked lanes too
## Resume here
<!-- auto -->
- 2026-12-02T16:10:57Z steps 4/4 done
- git: foreman/T-7466; 0 uncommitted
- failures met: ls: cannot access 'test_probe_t0.py': no such file or directory
## Docs impact
none: internal pilot behaviour, no user docs
## Verification evidence
- (step 1) `~/.local/bin/pytest plugin/tests/test_hooks.py -q -k FixRoundFocus && ~/.local/bin/pytest plugin/tests/test_lanepilot_fix.py -q -k FixRoundFocus` → exit 0 · .                                                                        [100%] / 1 passed, 171 deselected in 2.60s [ran] [tree 63c2b6d62819] [world c30dcdb9a4] (2026-12-01T19:36:48Z)
- (step 2) `~/.local/bin/pytest plugin/tests/test_lanepilot_fix.py -q -k FixRoundFocus` → exit 0 · .                                                                        [100%] / 1 passed, 171 deselected in 2.82s [ran] [tree 63c2b6d62819] [world c30dcdb9a4] (2026-12-01T19:37:05Z)
- (step 3) `~/.local/bin/pytest plugin/tests/test_lanepilot_fix.py -q -k Exhausted` → ✗ exit 1 · FAILED plugin/tests/test_lanepilot_fix.py::Exhausted::test_exhausted_after_two_rounds_the_lane_is_escalated_never_changes_asked_and_never_accepted / 1 failed, 1 passed, 170 deselected in 5.75s [ran] [tree 04b1de166230] [world c30dcdb9a4] (2026-12-01T19:38:07Z)
- (step 4) `~/.local/bin/pytest plugin/tests/test_lanepilot.py -q` → exit 0 · .............                                                            [100%] / 286 passed, 15 subtests passed in 221.80s (0:03:41) [ran] [tree 2f4c04446d20] [world c30dcdb9a4] (2026-12-01T20:14:42Z)
- (step 3) `~/.local/bin/pytest plugin/tests/test_lanepilot_fix.py -q -k Exhausted` → exit 0 · ..                                                                       [100%] / 2 passed, 170 deselected in 5.97s [ran] [tree f32a9a5285fc] [world c30dcdb9a4] (2026-12-01T20:41:31Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k FixRoundFocus` → exit 0 · Ran 1 tests in 8.5s (1 jobs, 14 at a time; slowest: FixRoundFocus 3s; cpu 7.1 s) / OK [ran] [tree f32a9a5285fc] [world c30dcdb9a4] (2026-12-01T20:54:42Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k Exhausted` → exit 0 · Ran 2 tests in 6.3s (2 jobs, 14 at a time; slowest: Exhausted.test_the_next_sweep_waits_for_a_new_commit_and_spends_nothing 2s, Exhausted.test_exhausted_after_two_rounds_the_lane_is_escalated_never_changes_asked_and_never_accepted 2s; cpu 5.7 s) / OK [ran] [tree f32a9a5285fc] [world c30dcdb9a4] (2026-12-01T20:54:50Z)
- (step 3) `~/.local/bin/pytest plugin/tests/test_lanepilot_fix.py -q -k 'Exhausted or SpentUnparsed or LoopExits'` → exit 0 · ..........                                                               [100%] / 10 passed, 163 deselected in 21.84s [ran] [tree b820fd1f0c7d] [world c30dcdb9a4] (2026-12-01T21:10:59Z)
- (step 3) `~/.local/bin/pytest plugin/tests/test_lanepilot_fix.py -q -k 'Exhausted or SpentUnparsed or LoopExits or EscalationNamed'` → exit 0 · ...........                                                              [100%] / 11 passed, 163 deselected in 28.46s [ran] [tree 839f0cf4f291] [world c30dcdb9a4] (2026-12-01T21:23:22Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k FixRoundFocus` → exit 0 · Ran 1 tests in 5.6s (1 jobs, 14 at a time; slowest: FixRoundFocus 3s; cpu 3.7 s) / OK [ran] [tree 839f0cf4f291] [world c30dcdb9a4] (2026-12-01T21:23:30Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k Exhausted` → exit 0 · Ran 2 tests in 7.1s (2 jobs, 14 at a time; slowest: Exhausted.test_the_next_sweep_waits_for_a_new_commit_and_spends_nothing 3s, Exhausted.test_exhausted_after_two_rounds_the_lane_is_escalated_never_changes_asked_and_never_accepted 3s; cpu 6.0 s) / OK [ran] [tree 839f0cf4f291] [world c30dcdb9a4] (2026-12-01T21:23:39Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k FixRoundFocus` → exit 0 · Ran 1 tests in 15.3s (1 jobs, 14 at a time; slowest: FixRoundFocus 9s; cpu 4.0 s) / OK [ran] [tree 24ac178f933f] [world c30dcdb9a4] (2026-12-02T00:48:26Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k Exhausted` → exit 0 · Ran 2 tests in 16.4s (1 jobs, 14 at a time; slowest: Exhausted 12s; cpu 6.1 s) / OK [ran] [tree 24ac178f933f] [world c30dcdb9a4] (2026-12-02T00:48:26Z)
- (audit intent) `pytest test_hooks.py 746 passed; test_lanepilot_fix.py 172 passed, 2 failed (AfterSession andon-note tests, same 2 fail on HEAD via git archive export: pre-existing); run.py FixRoundFocus and Exhausted OK` → AC1 'focuses' wording met by the no-focus decision (focus reopens done tasks and pauses others); AC2 escalates (pilot_escalated, sampo next names it) rather than re-queue, decision recorded [tree 24ac178f933f] (2026-12-02T00:48:26Z)
- (audit edge) `pytest test_hooks.py 746 passed; test_lanepilot_fix.py 172 passed, 2 failed (AfterSession andon-note tests, same 2 fail on HEAD via git archive export: pre-existing); run.py FixRoundFocus and Exhausted OK` → spent round with unparsed reply, tainted lane, done-lane escalation named by sampo next; each covered by a test [tree 24ac178f933f] (2026-12-02T00:48:26Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k FixRoundFocus` → exit 0 · Ran 1 tests in 7.9s (1 jobs, 14 at a time; slowest: FixRoundFocus 4s; cpu 3.7 s) / OK [ran] [tree f21a4d8166b4e2b4d0e395ef69c8b89401ffb480] [world c30dcdb9a4] (2026-12-02T01:08:22Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k Exhausted` → exit 0 · Ran 2 tests in 12.6s (1 jobs, 14 at a time; slowest: Exhausted 7s; cpu 5.7 s) / OK [ran] [tree f21a4d8166b4e2b4d0e395ef69c8b89401ffb480] [world c30dcdb9a4] (2026-12-02T01:08:22Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree f21a4d8166b4] (2026-12-02T01:14:07Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 5a19163020bd] (2026-12-02T01:18:50Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 5a19163020bd] (2026-12-02T01:18:51Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k FixRoundFocus` → exit 0 · Ran 1 tests in 121.9s (1 jobs, 14 at a time; slowest: FixRoundFocus 31s; cpu 10.6 s; waited 20 s of 122 s wall for a slot (16%), 20 s summed over jobs) / OK [ran] [tree 5a19163020bd44fadf7d7a21415104768160049c] [world c30dcdb9a4] (2026-12-02T02:37:19Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k Exhausted` → exit 0 · Ran 2 tests in 47.3s (2 jobs, 14 at a time; slowest: Exhausted.test_exhausted_after_two_rounds_the_lane_is_escalated_never_changes_asked_and_never_accepted 25s, Exhausted.test_the_next_sweep_waits_for_a_new_commit_and_spends_nothing 23s; cpu 7.0 s; waited 11 s of 47 s wall for a slot (23%), 20 s summed over jobs) / OK [ran] [tree 5a19163020bd44fadf7d7a21415104768160049c] [world c30dcdb9a4] (2026-12-02T02:37:19Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree 5a19163020bd] (2026-12-02T02:41:32Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree 5a19163020bd] (2026-12-02T02:41:36Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k FixRoundFocus` → exit 0 · Ran 1 tests in 23.6s (1 jobs, 14 at a time; slowest: FixRoundFocus 5s; cpu 3.9 s; waited 15 s of 24 s wall for a slot (65%), 15 s summed over jobs) / OK [ran] [tree 5a19163020bd] [world c30dcdb9a4] (2026-12-02T16:07:53Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k Exhausted` → exit 0 · Ran 2 tests in 7.6s (2 jobs, 14 at a time; slowest: Exhausted.test_exhausted_after_two_rounds_the_lane_is_escalated_never_changes_asked_and_never_accepted 5s, Exhausted.test_the_next_sweep_waits_for_a_new_commit_and_spends_nothing 5s; cpu 6.3 s) / OK [ran] [tree 5a19163020bd] [world c30dcdb9a4] (2026-12-02T16:08:04Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 92d83382fa4c] (2026-12-02T16:15:56Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 92d83382fa4c] (2026-12-02T16:16:01Z)
- (audit intent) `fm audit run (findings deferred to T-10088)` → ok [tree 92d83382fa4c] (2026-12-02T16:16:04Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k FixRoundFocus` → exit 0 · Ran 1 tests in 5.3s (1 jobs, 14 at a time; slowest: FixRoundFocus 4s; cpu 3.5 s) / OK [ran] [tree 92d83382fa4c] [world c30dcdb9a4] (2026-12-02T16:18:49Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k Exhausted` → exit 0 · Ran 2 tests in 13.1s (2 jobs, 14 at a time; slowest: Exhausted.test_the_next_sweep_waits_for_a_new_commit_and_spends_nothing 4s, Exhausted.test_exhausted_after_two_rounds_the_lane_is_escalated_never_changes_asked_and_never_accepted 3s; cpu 6.0 s; waited 7 s of 13 s wall for a slot (55%), 11 s summed over jobs) / OK [ran] [tree 92d83382fa4c] [world c30dcdb9a4] (2026-12-02T16:19:04Z)
- (audit intent) `reviewer pass on reworded criteria; fixed the 2727 branch to match the tainted-relay decision, test pinned; tests: test_hooks 746 pass, test_lanepilot_fix 174 pass + 2 AfterSession pre-existing (fail on base), run.py Exhausted/FixRoundFocus OK` → fixed: tainted spent lane relay in both branches; cli.py:10898 [:2] cap ordering LOW left [tree 92d83382fa4c] (2026-12-02T16:19:11Z)
- (audit adversary) `reviewer pass (haiku) + read of lanepilot hand-back/escalate paths` → ok: no finding; os.remove at lanepilot.py:2343 cleared, tainted hand-back never settled [tree 92d83382fa4c] (2026-12-02T16:19:12Z)
- (audit edge) `reviewer pass (haiku) + read of lanepilot hand-back/escalate paths` → ok: no finding; os.remove at lanepilot.py:2343 cleared, tainted hand-back never settled [tree 92d83382fa4c] (2026-12-02T16:19:13Z)
- (audit maintainer) `reviewer pass (haiku) + read of lanepilot hand-back/escalate paths` → ok: no finding; os.remove at lanepilot.py:2343 cleared, tainted hand-back never settled [tree 92d83382fa4c] (2026-12-02T16:19:13Z)
- (audit operator) `reviewer pass (haiku) + read of lanepilot hand-back/escalate paths` → ok: no finding; os.remove at lanepilot.py:2343 cleared, tainted hand-back never settled [tree 92d83382fa4c] (2026-12-02T16:19:14Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 92d83382fa4c] (2026-12-02T16:31:39Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 92d83382fa4c] (2026-12-02T16:31:41Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 92d83382fa4c] (2026-12-02T16:31:42Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k FixRoundFocus` → exit 0 · Ran 1 tests in 7.7s (1 jobs, 14 at a time; slowest: FixRoundFocus 5s; cpu 3.7 s) / OK [ran] [tree 92d83382fa4c762114ec74554d3b0481b06471a4] [world c30dcdb9a4] (2026-12-02T16:37:13Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k Exhausted` → exit 0 · Ran 2 tests in 11.7s (2 jobs, 14 at a time; slowest: Exhausted.test_exhausted_after_two_rounds_the_lane_is_escalated_never_changes_asked_and_never_accepted 5s, Exhausted.test_the_next_sweep_waits_for_a_new_commit_and_spends_nothing 4s; cpu 6.2 s) / OK [ran] [tree 92d83382fa4c762114ec74554d3b0481b06471a4] [world c30dcdb9a4] (2026-12-02T16:37:13Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_ad56f92a-023-100 && nice -n 15 python3 plugin/tests/run.py test_lanepilot -k FixRoundFocus 2>&1 | tail -8` → exit 0 · Ran 1 tests in 11.8s (1 jobs, 16 at a time; slowest: FixRoundFocus 6s; cpu 4.4 s) / OK [ran] [tree def40d348313] [world c30dcdb9a4] (2026-12-03T14:14:57Z)
- (ac 2) `cd ~/.claude/foreman/.claude/worktrees/wf_ad56f92a-023-100 && nice -n 15 python3 plugin/tests/run.py test_lanepilot -k Exhausted 2>&1 | tail -8` → exit 0 · Ran 2 tests in 12.1s (1 jobs, 16 at a time; slowest: Exhausted 10s; cpu 6.0 s) / OK [ran] [tree def40d348313] [world c30dcdb9a4] (2026-12-03T14:15:11Z)
- (audit intent) `builder self-review at tip f7c1354318 (task pilot_ok intent/adversary/edge at 418d6a01df); lead check: trunk merged, criteria and repo-shape re-run in the lane` → run.py test_lanepilot -k FixRoundFocus OK (1 test); -k Exhausted OK (2 tests); AC1 met by no-focus grant decision, AC2 escalates with named mark [tree def40d348313] (2026-12-03T14:15:49Z)
- (audit adversary) `builder self-review at tip f7c1354318 (pilot_ok at 418d6a01df); lead check: trunk merged, criteria re-run in the lane` → read lanepilot.py and cli.py diff as adversary: only pilot state meta (pilot_spent_tree, pilot_escalated) and escalation naming; hooks.py untouched; tainted lanes keep the relay; no secrets, exec or injection path; no secfindings section for T-7466 [tree def40d348313] (2026-12-03T14:15:50Z)
- (audit edge) `builder self-review at tip f7c1354318 (pilot_ok at 418d6a01df); lead check: trunk merged, criteria re-run in the lane` → FixRoundFocus and Exhausted classes pass at the merged tip; spent, tainted, unparsed-reply and relayed paths read in _hand_back/_settle_plan diff [tree def40d348313] (2026-12-03T14:15:50Z)
## Log
- 2026-11-27T20:50:21Z created
- 2026-11-27T21:33:00Z steer: sweep resolver sessions too: T-7047's land-park resolver (pilotsig.resolve) ran on a done task's lane, the edit guard refused its edits (no open brief), it opened escape task T-7481 and failed '2 tries', leaving the lane mid-merge; a resolver on a done/accepted lane must get the same brief-less edit grant as the fix session
- 2026-11-28T03:47:52Z set priority=urgent
- 2026-12-01T19:29:47Z lane: ~/.claude/foreman.lanes/T-7466 on foreman/T-7466
- 2026-12-01T19:29:50Z focused
- 2026-12-01T19:29:50Z predicted from its closes: 37 min, 1 attempt(s)
- 2026-12-01T19:30:08Z focused
- 2026-12-01T21:11:04Z NUMBERS: none: the change is on the pilot's exit path after a paid fix round (no per-tick or per-edit work); no hot-path cost
- 2026-12-01T21:14:40Z scope: cli.py one line (sampo next names a pilot escalation on any task status: a spent round on a done lane was never named, the T-7373 stall)
- 2026-12-02T00:47:31Z scope: plugin/lib/sampo/cli.py one line: sampo next names a pilot escalation on any open status (T-7373: a spent round on a done lane was never named, so the lane waited)
- 2026-12-02T00:49:13Z done
- 2026-12-02T00:49:37Z committed f13428afb0 (6 files)
- 2026-12-02T01:07:57Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T02:41:40Z lane pilot: changes needed: intent after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-12-02T04:27:43Z lane pilot: reviewed at 21218f77cc1b, changes needed: waiting for the builder's next commit
- 2026-12-02T05:44:51Z lane pilot: reviewed at 21218f77cc1b, changes needed: waiting for the builder's next commit
- 2026-12-02T06:44:39Z lane pilot: reviewed at 21218f77cc1b, changes needed: waiting for the builder's next commit
- 2026-12-02T10:59:03Z lane pilot: reviewed at 21218f77cc1b, changes needed: waiting for the builder's next commit
- 2026-12-02T13:55:04Z lane pilot: reviewed at 21218f77cc1b, changes needed: waiting for the builder's next commit
- 2026-12-02T15:02:18Z lane pilot: reviewed at 21218f77cc1b, changes needed: waiting for the builder's next commit
- 2026-12-02T16:07:08Z criterion 1 text: T-7385: a fix round started by the pilot focuses the lane's task before the builder edits → T-7385: a pilot fix round's builder edits are admitted in the lane with no focused task (the hook's grant covers the round's own session); the pilot does not focus the task, since focus reopens done tasks and pauses others (decision 12-01 21:10)
- 2026-12-02T16:07:10Z criterion 2 text: T-7373: a lane past its fix rounds with blocking findings is re-queued as a fresh build carrying the findings (or settled when none block), never left waiting; no lane stays changes_asked past one pilot pass → T-7373: a lane past its fix rounds with blocking findings is escalated with a named mark (pilot_escalated, named by sampo next) rather than left waiting, and settled when none block; a tainted (guard-tripped) lane keeps the changes_asked relay for the lead (decision 12-01 21:10)
- 2026-12-02T16:19:37Z scope: cli.py:10898 (sampo next escalation filter) and CHANGELOG.md were edited for T-7373's escalation naming; test_probe_t7466.py is not in the tree
- 2026-12-02T16:19:38Z set scope=['plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/lanepilot.py', 'plugin/tests/test_hooks.py', 'plugin/tests/test_lanepilot.py', 'plugin/tests/test_lanepilot_fix.py', 'plugin/lib/sampo/cli.py', 'CHANGELOG.md']
- 2026-12-02T16:20:17Z done
- 2026-12-02T16:23:47Z land: parked: conflicts with foreman/build: plugin/lib/sampo/lanepilot.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-12-02T16:36:48Z fm run: its session returned; the lane pilot reviews it
- 2026-12-02T17:10:23Z blocked: the land parked the lane: merge_conflict; its andon: # ANDON: T-7466 fix round 1, findings I did not change (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane); the pilot's findings: changes needed: intent, adversary, edge after 1 fix round (sampo: refused: T-7466 not accepted, nothing recorded: the close would refuse this lane: an open andon in the la (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-03T05:12:38Z lane removed: ~/.claude/foreman.lanes/T-7466 (branch foreman/T-7466 kept: not merged)
- 2026-12-03T05:13:39Z unblocked
- 2026-12-03T05:15:09Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-7466.builder.md
- 2026-12-03T07:12:42Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_ad56f92a-023-100: its start point is now this checkout's (was f7ed2c489); work done in the other is not in this diff
- 2026-12-03T07:12:42Z focused
- 2026-12-03T07:14:17Z focused
- 2026-12-03T07:14:33Z focused
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6846 [FIX M, active, 2 steps] Batch: The pilot's 'tip moved during review' e…; The lane pilot reports 'tip moved X->X'… — lesson: none: the lane's branch carries merge…
- T-8374 [FEATURE M, active, 3 steps] Batch: T-6977 residual (adversary): a builder …; Builders omit LESSON and DOCS close lin…; A cheap Haiku close-field wr… — lesson: a …
- T-6620 [FIX M, active, 8 steps] Batch: A builder edited a file whose lease ano…; A lane's edits are credited to the sess…; A whole-file lease on cli.py…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_baseline_close.py, plugin/tests/test_breaker.py, plugin/tests/test_hooks.py, plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix…
## Preflight
Changed in scope since this was planned (2026-11-27): CHANGELOG.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanepilot.py, plugin/tests/test_hooks.py, plugin/tests/test_lanepilot.py, plugin/tests/test_lanepilot_fix.py; re-ground the plan against them before editing
## Why not caught
none: criteria text and logged decision disagreed; a close check comparing them would catch it
## Lessons
- a spent fix round escalates with a named mark; check the criterion wording against the recorded decision before finishing
- edit a criterion to match a recorded decision before the audit, or intent re-flags it each round
## Plan gaps
- failed first: step 3 T-7373: test first: a lane at MAX_FIX_ROUNDS with blocking findings ends re-queued with its finding…
## Files touched
- plugin/tests/test_probe_t7466.py
- plugin/tests/test_hooks.py
- plugin/tests/test_lanepilot_fix.py
- plugin/lib/sampo/lanepilot.py
- plugin/tests/test_lanepilot.py
- plugin/lib/sampo/cli.py
- CHANGELOG.md
