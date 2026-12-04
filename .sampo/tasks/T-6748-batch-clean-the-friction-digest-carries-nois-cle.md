---
id: T-6748
type: CLEAN
tier: M
status: blocked
priority: normal
scope: [plugin/lib/sampo/friction.py, plugin/lib/sampo/hooks.py, plugin/tests/test_friction.py, plugin/tests/run.py, plugin/tests/test_run_join.py, plugin/tests/test_evidence_tail.py, plugin/tests/test_panels.py, plugin/cards/_lib/panelkit.py, plugin/cards/panel-layers/gen.py, plugin/cards/panel-layers/check.py]
depends_on: []
source: self
created: 2026-11-26T01:50:57Z
updated: 2026-11-29T02:47:43Z
asked: derived
batch: [T-4403, T-4406, T-5374]
planned_by: run-plan
plan_verify: [python3 -m pytest -q plugin/tests/test_friction.py, python3 plugin/tests/run.py --help, python3 -m pytest -q plugin/tests/test_cards_at_prompt.py]
base: 9a17b4a3f2bb1fec853d7e359adae90561e600a3
base_tree: 134b58bf88a2f294d844d5bffe89ff28dc81f6a2
predict_minutes: 8
predict_attempts: 1
plan0_at: 2026-11-28T00:53:59Z
plan0_scope: [plugin/lib/sampo/friction.py, plugin/tests/test_friction.py, plugin/tests/run.py, plugin/cards/_lib/panelkit.py, plugin/cards/panel-layers/gen.py, plugin/cards/panel-layers/check.py]
base_note: Calibration: this plan states Choice 66% where CLEAN M closes (24) held on the first finish 95% of the time: 29 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
builder_model: haiku
review_tree: 27473b5b85a7
changes_asked: a61eeb46ed05ee4bf
changes_asked_at: 2026-11-28T05:24:48Z
changes_asked_tree: 79cb25cf9c60
ptier: normal
ptier_why: claimed M; 7 files; 144 changed lines; no linked test for plugin/cards/_lib/panelkit.py, plugin/lib/sampo/friction.py, plugin/lib/sampo/hooks.py
verified: strong
unproven: [meaning]
pilot_for: tip:bf2780005be09ace4ebe0bc9099ab641664f5a99
pilot_tip: bf2780005be09ace4ebe0bc9099ab641664f5a99
pilot_code: a7a5d43c8df2
pilot_ok: []
pilot_reason: 
pilot_done_at: 2026-11-28T04:48:50Z
pilot_exc_tip: bf2780005be09ace4ebe0bc9099ab641664f5a99
pilot_exc_tries: 3
pilot_started: 1795836679
resolves: [changes_asked@2026-11-28T03:31:20Z, changes_asked@2026-11-28T03:31:41Z]
resolve_causes: [no-commit, no-commit]
resolve_reported: cap
pilot_done_for: tip:bf2780005be09ace4ebe0bc9099ab641664f5a99
pilot_done_tip: bf2780005be09ace4ebe0bc9099ab641664f5a99
pilot_outcome: accepted
run_kept: ~/.claude/foreman.lanes/T-6748
resume_why: the lane pilot gave up resolving its park; its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it
recoveries: [run_unfinished@2026-11-28T04:45:13Z, run_unfinished@2026-11-28T10:32:29Z]
deferred_to: T-7660
deferred_tree: 27473b5b85a7
reviewed_tip: bf2780005be09ace4ebe0bc9099ab641664f5a99
accepted_tip: bf2780005be09ace4ebe0bc9099ab641664f5a99
accepted_at: 1795861013.6
lane_stop: merged 2026-11-28T11:18:56Z
---
# Batch: CLEAN: the friction digest carries nois…; CLEAN: plugin/tests/run.py joins anothe…; CLEAN: panelkit's layers kin…
## Raw request
> T-4403: CLEAN: the friction digest carries noise: a hook error from a lane worktree caught mid-edit, Reads of a mistyped path, a Grep on another session's scratchpad, 'gates slow under load'. Leave out what one retry fixed and what happened in a lane's own worktree mid-edit; say how many were left out
> T-4406: CLEAN: plugin/tests/run.py joins another lane's running run of the same classes and prints that run's totals (578 and 211 tests where 13 were asked): say in the summary line which classes were joined from another run and count only the caller's own (noticed by T-4386's builder)
> T-5374: CLEAN: panelkit's layers kind draws each layer's top face twice: plugin/cards/_lib/panelkit.py ~1436 has the same path(...) call repeated on one line, so the face's .3 fill renders at about .51 and the SVG carries a duplicate element per layer; drop the copy and check the layers render still reads (noticed by the T-3737 builder)
## Interpretation
Reading 1: do T-4403, T-4406, T-5374 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6748. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-4403: CLEAN: the friction digest carries noise: a hook error from a lane worktree caught… works — verify with `python3 plugin/tests/run.py -k friction_digest_noise`
- [x] T-4406: CLEAN: plugin/tests/run.py joins another lane's running run of the same classes and… works — verify with `python3 plugin/tests/run.py -k run_joined_count`
- [x] T-5374: CLEAN: panelkit's layers kind draws each layer's top face twice:… works — verify with `python3 plugin/tests/run.py -k panelkit_layer_top_face_once`
## Non-goals
## Approach (options → choice → why)
1. Batch as Reading 1: write the failing tests for T-4403, T-4406 and T-5374 together, then fix the digest filter, the run.py joined-run count and the panelkit duplicate path in turn, each with its own -k tests. Likely outcome: the three changes sit in unrelated files, so the shared gate run is the only coupling. 2. use what exists: reuse the digest's existing filter and run.py's summary line, and delete the duplicated path(...) call in panelkit.py. Fails if: the digest records no worktree or session origin for a hook error, so the lane filter needs a new tag written at capture time. 3. do less: fix only T-5374, a one-line deletion, and defer the digest noise and the run.py join. Likely outcome: two of the three findings stay open. Choice 1 (66%): the three members are independent and small, so one plan read and one gate run is cheaper, and the origin gap in option 2 is the one check that could change the plan, so the T-4403 failing test is written first to expose it.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/train.py, plugin/lib/sampo/lanes.py, plugin/tests/test_run_cache.py, docs/map/ops-1.md, plugin/lib/sampo/cli.py; past FIXes T-5386, T-6896.
## Execution prompt
## Steps
1. [x] T-4403: CLEAN: the friction digest carries noise: a hook error from a lane worktree caught…
2. [x] T-4406: CLEAN: plugin/tests/run.py joins another lane's running run of the same classes and…
3. [x] T-5374: CLEAN: panelkit's layers kind draws each layer's top face twice:…
## Resume here
<!-- auto -->
- 2026-11-28T05:24:12Z steps 3/3 done
- git: foreman/T-6748; 5 uncommitted: plugin/lib/sampo/friction.py, plugin/lib/sampo/hooks.py, plugin/tests/test_evidence_tail.py, plugin/tests/test_friction.py, plugin/tests/test_run_join.py
- touched since last checkpoint: plugin/lib/sampo/friction.py, plugin/lib/sampo/hooks.py, plugin/tests/test_friction.py
## Docs impact
CHANGELOG.md: the T-6748 entry under Everything else (already on trunk); no other docs describe the digest's left-out lines or the joined wording.
## Verification evidence
- (ac 1) `timeout 900 python3 plugin/tests/run.py -k friction_digest_noise 2>&1 | tail -30` → ✗ exit 1 · Ran 1 tests in 2.8s (1 jobs, 16 at a time; slowest: Friction 0s; cpu 1.6 s) / FAILED (1 classes: test_friction.Friction) [ran] [tree aa9c0609461a] [world c30dcdb9a4] (2026-11-28T00:58:48Z)
- (step 1) `python3 plugin/tests/run.py -k friction_digest_noise` → exit 0 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: Friction 0s; cpu 1.3 s) / OK [ran] [tree 19e9ff392275] [world c30dcdb9a4] (2026-11-28T01:01:01Z)
- (step 2) `python3 plugin/tests/run.py -k run_joined_count` → exit 0 · Ran 1 tests in 1.4s (1 jobs, 16 at a time; slowest: JoinedNote 0s; cpu 1.2 s) / OK [ran] [tree 19e9ff392275] [world c30dcdb9a4] (2026-11-28T01:01:04Z)
- (step 3) `python3 plugin/tests/run.py -k panelkit_layer_top_face_once` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: LayersTopFace 0s; cpu 1.5 s) / OK [ran] [tree 19e9ff392275] [world c30dcdb9a4] (2026-11-28T01:01:06Z)
- (audit intent) `fm-reviewer pass` → changes needed, fixed: retry = same tool and program; scratchpad by whole path in the hook; lane = innermost frame; decisions logged [tree 93d2ab466f58] (2026-11-28T01:19:16Z)
- (audit edge) `fm-reviewer pass` → innermost traceback frame only; failed calls under a lane's path still counted (decision logged) [tree 93d2ab466f58] (2026-11-28T01:19:16Z)
- (audit maintainer) `fm-reviewer pass` → layers test counts one top face per layer; joined_note tested by helper, the summary call site is one line not run end to end [tree 93d2ab466f58] (2026-11-28T01:19:17Z)
- (audit operator) `fm-reviewer pass` → NUMBERS: none: hook adds one regex match per non-Bash call on a path; digest reads the same window [tree 93d2ab466f58] (2026-11-28T01:19:17Z)
- (audit adversary) `fm-reviewer pass` → none on the diff: no new sink; the hook adds a flag only [tree 93d2ab466f58] (2026-11-28T01:19:19Z)
- (step 1) `python3 plugin/tests/run.py -k friction_digest_noise` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: Friction 0s; cpu 1.4 s) / OK [ran] [tree 93d2ab466f58] [world c30dcdb9a4] (2026-11-28T01:19:24Z)
- (step 2) `python3 plugin/tests/run.py -k run_joined_count` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: JoinedNote 0s; cpu 1.3 s) / OK [ran] [tree 93d2ab466f58] [world c30dcdb9a4] (2026-11-28T01:19:26Z)
- (step 3) `python3 plugin/tests/run.py -k panelkit_layer_top_face_once` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: LayersTopFace 0s; cpu 1.5 s) / OK [ran] [tree 93d2ab466f58] [world c30dcdb9a4] (2026-11-28T01:19:29Z)
- (ac 1) `python3 plugin/tests/run.py -k friction_digest_noise` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T01:19:24Z [ran] [tree 93d2ab466f58] [world c30dcdb9a4] (2026-11-28T01:20:04Z)
- (ac 2) `python3 plugin/tests/run.py -k run_joined_count` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T01:19:26Z [ran] [tree 93d2ab466f58] [world c30dcdb9a4] (2026-11-28T01:20:04Z)
- (ac 3) `python3 plugin/tests/run.py -k panelkit_layer_top_face_once` → exit 0 · reused: the same command passed on this tree and world at 2026-11-28T01:19:29Z [ran] [tree 93d2ab466f58] [world c30dcdb9a4] (2026-11-28T01:20:04Z)
- (ac 1) `python3 plugin/tests/run.py -k friction_digest_noise` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: Friction 0s; cpu 1.1 s) / OK [ran] [tree bda92b06671bb90b33683ec9d774887b08335dde] [world c30dcdb9a4] (2026-11-28T01:41:47Z)
- (ac 2) `python3 plugin/tests/run.py -k run_joined_count` → exit 0 · Ran 1 tests in 1.3s (1 jobs, 16 at a time; slowest: JoinedNote 0s; cpu 1.1 s) / OK [ran] [tree bda92b06671bb90b33683ec9d774887b08335dde] [world c30dcdb9a4] (2026-11-28T01:41:47Z)
- (ac 3) `python3 plugin/tests/run.py -k panelkit_layer_top_face_once` → exit 0 · Ran 1 tests in 1.5s (1 jobs, 16 at a time; slowest: LayersTopFace 0s; cpu 1.3 s) / OK [ran] [tree bda92b06671bb90b33683ec9d774887b08335dde] [world c30dcdb9a4] (2026-11-28T01:41:47Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree bda92b06671b] (2026-11-28T02:44:30Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree bda92b06671b] (2026-11-28T02:44:31Z)
- (ac 1) `python3 plugin/tests/run.py -k friction_digest_noise` → exit 0 · Ran 1 tests in 18.2s (1 jobs, 16 at a time; slowest: Friction 2s; cpu 7.0 s) / OK [ran] [tree cd501e298ec954ca0f57089a04a7b23f0b332c72] [world c30dcdb9a4] (2026-11-28T02:59:32Z)
- (ac 2) `python3 plugin/tests/run.py -k run_joined_count` → exit 0 · Ran 1 tests in 9.1s (1 jobs, 16 at a time; slowest: JoinedNote 0s; cpu 1.5 s) / OK [ran] [tree cd501e298ec954ca0f57089a04a7b23f0b332c72] [world c30dcdb9a4] (2026-11-28T02:59:32Z)
- (ac 3) `python3 plugin/tests/run.py -k panelkit_layer_top_face_once` → exit 0 · Ran 1 tests in 5.5s (1 jobs, 16 at a time; slowest: LayersTopFace 1s; cpu 1.7 s) / OK [ran] [tree cd501e298ec954ca0f57089a04a7b23f0b332c72] [world c30dcdb9a4] (2026-11-28T02:59:32Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree cd501e298ec9] (2026-11-28T03:01:36Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree cd501e298ec9] (2026-11-28T03:01:36Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree cd501e298ec9] (2026-11-28T03:14:47Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree cd501e298ec9] (2026-11-28T03:14:48Z)
- (step 2) `python3 plugin/tests/run.py -k run_joined_count` → exit 0 · Ran 3 tests in 3.3s (2 jobs, 16 at a time; slowest: Join 1s, JoinedNote 0s; cpu 2.2 s) / OK [ran] [tree 15f6544d6b13] [world c30dcdb9a4] (2026-11-28T05:09:30Z)
- (step 3) `python3 plugin/tests/run.py -k panelkit_layer_top_face_once` → exit 0 · Ran 1 tests in 2.1s (1 jobs, 16 at a time; slowest: LayersTopFace 0s; cpu 1.6 s) / OK [ran] [tree 15f6544d6b13] [world c30dcdb9a4] (2026-11-28T05:09:34Z)
- (step 1) `python3 plugin/tests/run.py -k friction` → exit 0 · Ran 74 tests in 44.7s (24 jobs, 16 at a time; slowest: Friction 10s, RunFriction.test_each_new_cause_is_logged_once_onto_foremans_own_friction_task 7s, FailureClasses 3s; cpu 25.5 s; waited 43 s of 45 s wall for a slot (95%), 363 s summed over jobs; left free slots to others: a priority run 7 s of 45 s wall) / OK [ran] [tree 15f6544d6b13] [world c30dcdb9a4] (2026-11-28T05:10:10Z)
- (step 1) `python3 plugin/tests/run.py -k friction` → exit 0 · Ran 76 tests in 66.9s (24 jobs, 16 at a time; slowest: Friction 9s, RunFriction.test_each_new_cause_is_logged_once_onto_foremans_own_friction_task 6s, Typos 3s; cpu 25.7 s; waited 64 s of 67 s wall for a slot (96%), 366 s summed over jobs; left free slots to others: a priority run 1 s of 67 s wall) / OK [ran] [tree 79cb25cf9c60] [world c30dcdb9a4] (2026-11-28T05:14:52Z)
- (step 2) `python3 plugin/tests/run.py -k run_joined_count` → exit 0 · Ran 3 tests in 4.5s (2 jobs, 16 at a time; slowest: Join 1s, JoinedNote 0s; cpu 2.2 s) / OK [ran] [tree 79cb25cf9c60] [world c30dcdb9a4] (2026-11-28T05:14:57Z)
- (step 3) `python3 plugin/tests/run.py -k panelkit_layer_top_face_once` → exit 0 · Ran 1 tests in 4.3s (1 jobs, 16 at a time; slowest: LayersTopFace 0s; cpu 1.6 s) / OK [ran] [tree 79cb25cf9c60] [world c30dcdb9a4] (2026-11-28T05:15:03Z)
- (step 1) `python3 plugin/tests/run.py -k friction` → exit 0 · Ran 77 tests in 41.2s (24 jobs, 16 at a time; slowest: Friction 8s, RunFriction.test_each_new_cause_is_logged_once_onto_foremans_own_friction_task 5s, FailureClasses 2s; cpu 25.1 s; waited 38 s of 41 s wall for a slot (91%), 345 s summed over jobs) / OK [ran] [tree 27473b5b85a7] [world c30dcdb9a4] (2026-11-28T05:26:41Z)
- (audit intent) `fm-reviewer round 2` → retry pairs by tool name, kept (recorded decision: a re-read with a corrected path changes the target); scratchpad ownership from the hook's full-path parse; mid-edit limited to file tools; round-1 findings fixed with tests [tree 27473b5b85a7] (2026-11-28T05:26:54Z)
- (audit adversary) `fm-reviewer round 2` → own-folder named scratchpad was hidden; hook marks only the Claude Code scratchpad shape; test added [tree 27473b5b85a7] (2026-11-28T05:26:55Z)
- (audit edge) `fm-reviewer round 2` → trailing-space end match fixed with strip; lane match is a folder directly under a lane home (core.py shape); tests cover them [tree 27473b5b85a7] (2026-11-28T05:26:55Z)
- (audit operator) `fm-reviewer round 2` → the added regex runs per non-Bash tool call; string regex, no subprocess or scan [tree 27473b5b85a7] (2026-11-28T05:26:56Z)
- (audit maintainer) `fm-reviewer round 1` → test gap found (no own-scratchpad Grep or non-lane Bash test); both added, friction 77 OK; round 2 did not re-examine this lens [tree 27473b5b85a7] (2026-11-28T05:26:56Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 27473b5b85a7] (2026-11-28T10:16:47Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 27473b5b85a7] (2026-11-28T10:16:48Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 27473b5b85a7] (2026-11-28T10:16:48Z)
- (audit edge) `fm audit run (findings deferred to T-7660)` → ok [tree 27473b5b85a7] (2026-11-28T10:16:49Z)
- (audit maintainer) `fm audit run (findings deferred to T-7660)` → ok [tree 27473b5b85a7] (2026-11-28T10:16:50Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip bf2780005)` → as recorded before the merge, after lane tip bf2780005 [tree a24eaee0f9c2] (2026-11-28T10:31:46Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip bf2780005)` → as recorded before the merge, after lane tip bf2780005 [tree a24eaee0f9c2] (2026-11-28T10:31:46Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip bf2780005)` → as recorded before the merge, after lane tip bf2780005 [tree a24eaee0f9c2] (2026-11-28T10:31:46Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip bf2780005)` → as recorded before the merge, after lane tip bf2780005 [tree a24eaee0f9c2] (2026-11-28T10:31:46Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip bf2780005)` → as recorded before the merge, after lane tip bf2780005 [tree a24eaee0f9c2] (2026-11-28T10:31:46Z)
- (step 1) `python3 plugin/tests/run.py test_friction` → exit 0 · Ran 48 tests in 20.3s (9 jobs, 16 at a time; slowest: Friction 7s, FailureClasses 3s, FrictionRetryRule 2s; cpu 22.9 s) / OK [ran] [tree 27473b5b85a7] [world c30dcdb9a4] (2026-11-28T10:33:23Z)
- (step 2) `python3 plugin/tests/run.py test_run_join test_evidence_tail` → exit 0 · Ran 42 tests in 13.6s (12 jobs, 16 at a time; slowest: Join.test_a_fully_joined_run_records_ok_with_its_joined_count 2s, Join.test_a_waiter_runs_the_class_itself_when_the_owner_is_killed_mid_class 2s, Join.test_sampo_no_join_0_is_off_like_the_cache_s_switch 1s; cpu 14.6 s; waited 6 s of 14 s wall for a slot (45%), 38 s summed over jobs) / OK [ran] [tree 27473b5b85a7] [world c30dcdb9a4] (2026-11-28T10:33:40Z)
- (step 3) `python3 plugin/tests/run.py -k panelkit_layer_top_face_once` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: LayersTopFace 0s; cpu 1.5 s) / OK [ran] [tree 27473b5b85a7] [world c30dcdb9a4] (2026-11-28T10:33:43Z)
- (step 1) `python3 plugin/tests/run.py -k friction_digest_noise` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: Friction 0s; cpu 1.4 s) / OK [ran] [tree 27473b5b85a7] [world c30dcdb9a4] (2026-11-28T10:33:46Z)
- (step 1) `python3 plugin/tests/run.py test_friction` → ✗ exit 1 · Ran 48 tests in 12.3s (30 jobs, 16 at a time; slowest: FailureClasses 2s, Friction.test_fm_next_calls_for_a_pass_every_n_closed_tasks_at_a_task_boundary 2s, FrictionRetryRule 2s; cpu 22.6 s); 1 more green in the cache / FAILED (1 classes: test_friction.FrictionRetryRule) [ran] [tree 42d5dcc5b710] [world c30dcdb9a4] (2026-11-28T10:37:40Z)
- (step 1) `python3 plugin/tests/run.py test_friction` → exit 0 · Ran 49 tests in 11.0s (31 jobs, 16 at a time; slowest: FailureClasses 2s, Friction.test_fm_next_calls_for_a_pass_every_n_closed_tasks_at_a_task_boundary 2s, Friction.test_a_pass_whose_brief_is_out_is_not_due_again 1s; cpu 22.1 s) / OK [ran] [tree fb3f31134510] [world c30dcdb9a4] (2026-11-28T10:37:57Z)
- (audit intent) `fm-reviewer subagent` → friction digest, hook scratch/agent_id and joined summary met by reading; refused retry (MEDIUM) fixed test-first, pinned by test_a_refused_sampo_retry_is_no_pass_and_the_failure_stays_friction [tree fb3f31134510] (2026-11-28T10:38:06Z)
- (audit adversary) `fm-reviewer subagent` → refused-retry bypass fixed; LOWs (120-char target cut for lane match, unnormalized paths, missing session_id hides scratch, raw unhashable ids) captured to T-3138 follow-ups, not in this task [tree fb3f31134510] (2026-11-28T10:38:06Z)
- (audit edge) `fm-reviewer subagent` → session_id None and path-normalization edges read; captured to T-3138 follow-ups [tree fb3f31134510] (2026-11-28T10:38:06Z)
- (audit maintainer) `fm-reviewer subagent` → lane regex duplicates fmguard _LANE_ROOT; captured to T-3138 follow-ups [tree fb3f31134510] (2026-11-28T10:38:07Z)
- (audit operator) `fm-reviewer subagent` → hook failures stay silent and safe; no new failure path found [tree fb3f31134510] (2026-11-28T10:38:07Z)
- (audit intent) `Read the merged diff 9b112c53fa^..c21a6b3594 (friction.py, hooks.py, core.py regex, run.py joined_note, panelkit one-line fix) against the T-4403/T-4406/T-5374 criteria: noise is counted in the left-out line, not hidden; the slow-machine line is gone; run.py names the joined classes with this run's own counts` → pass: all three criteria met by the code read; the retry, lane, scratchpad and machine noise each carry a count; a fixed failure is no longer grouped [tree 1a93bd215ca8] (2026-11-29T02:34:16Z)
- (audit adversary) `Read _fixed_by_retry, _other_scratch, _in_lane and the hooks.py scratch marker: a scratchpad is read from its full path (not the 120-char target), a lane mid-edit is a file tool on a lane path only, a refused sampo call is no pass; looked for a path that hides a real Foreman failure, found the lane filter only hides file-tool and innermost-lane-frame errors` → pass: no new sink or exec path; the lane filter hides only lane-worktree file failures and lane-frame swallowed errors by design [tree 1a93bd215ca8] (2026-11-29T02:34:19Z)
- (audit edge) `Read the paths with no events, a fail with no tool, a fail followed by a parallel subagent's call (per-agent pairing), a failure followed by a passing call of another tool (not fixed), an empty errs list after the lane filter, a path with no frames (_in_lane False), and the joined_note empty and one-class and more-than-three cases` → pass: each read edge returns the same as before or the counted noise; joined_note covers 0, 1, 3 and more-than-3 classes in tests [tree 1a93bd215ca8] (2026-11-29T02:34:21Z)
- (audit maintainer) `Read the new noise constants (RETRY, SCRATCH, MID_EDIT, MACHINE, LEFT_OUT), the _frames helper reused by the swallowed-error line, the lane regex comment against core.py's two lane homes, and the tests added for each rule; checked the removed machine-slow line has no other reader` → pass: constants and helpers are single-sourced in friction.py; a follow-up note on the duplicated lane regex was captured earlier to T-3138 and is not this diff's defect [tree 1a93bd215ca8] (2026-11-29T02:34:23Z)
- (audit operator) `Read the hook path: one regex match per non-Bash tool call on the path, string regex, no subprocess or file scan; digest reads the same event window and adds one pass over it for the retry pairing; no new failure path in the hook` → pass: hook cost is one regex per call; digest adds one linear pass over the window, no new reads [tree 1a93bd215ca8] (2026-11-29T02:34:28Z)
- (ac 1) `python3 plugin/tests/run.py -k friction_digest_noise` → exit 0 · Ran 1 tests in 8.6s (1 jobs, 16 at a time; slowest: Friction 0s; cpu 1.4 s; waited 7 s of 9 s wall for a slot (79%), 7 s summed over jobs) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:46:57Z)
- (ac 2) `python3 plugin/tests/run.py -k run_joined_count` → exit 0 · Ran 3 tests in 23.0s (2 jobs, 16 at a time; slowest: Join 1s, JoinedNote 0s; cpu 2.1 s; waited 20 s of 23 s wall for a slot (87%), 40 s summed over jobs) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:47:22Z)
- (ac 3) `python3 plugin/tests/run.py -k panelkit_layer_top_face_once` → exit 0 · Ran 1 tests in 12.7s (1 jobs, 16 at a time; slowest: LayersTopFace 0s; cpu 1.5 s; waited 11 s of 13 s wall for a slot (85%), 11 s summed over jobs) / OK [ran] [tree 1a93bd215ca8] [world c30dcdb9a4] (2026-11-29T02:47:36Z)
## Log
- 2026-11-26T01:50:57Z created
- 2026-11-27T14:01:44Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T14:01:53Z planning pass: scope plugin/lib/sampo/friction.py, plugin/tests/test_friction.py, plugin/tests/run.py, plugin/cards/_lib/panelkit.py, plugin/cards/panel-layers/gen.py, plugin/cards/panel-layers/check.py
- 2026-11-28T00:53:57Z lane: ~/.claude/foreman.lanes/T-6748 on foreman/T-6748
- 2026-11-28T00:53:59Z focused
- 2026-11-28T00:53:59Z predicted from its closes: 8 min, 1 attempt(s)
- 2026-11-28T00:54:12Z focused
- 2026-11-28T00:56:54Z set scope=['plugin/lib/sampo/friction.py', 'plugin/tests/test_friction.py', 'plugin/tests/run.py', 'plugin/cards/_lib/panelkit.py', 'plugin/cards/panel-layers/gen.py', 'plugin/cards/panel-layers/check.py', 'plugin/tests/test_panels.py', 'plugin/tests/test_run_join.py']
- 2026-11-28T00:56:54Z scope widened: test_panels.py (T-5374's test lives with the panel kinds' tests) and test_run_join.py (T-4406's summary-line test sits with the join tests)
- 2026-11-28T00:58:41Z set scope=['plugin/lib/sampo/friction.py', 'plugin/tests/test_friction.py', 'plugin/tests/run.py', 'plugin/cards/_lib/panelkit.py', 'plugin/cards/panel-layers/gen.py', 'plugin/cards/panel-layers/check.py', 'plugin/tests/test_panels.py', 'plugin/tests/test_run_join.py', 'plugin/lib/sampo/hooks.py']
- 2026-11-28T00:58:42Z scope widened: hooks.py adds rec.path for Grep/Glob (T-4403: a search's scratchpad root is not its pattern)
- 2026-11-28T01:19:57Z follow-ups settled: f-33889c4e dropped
- 2026-11-28T01:20:39Z affected tests waived: the affected set is 88 files (~4300 s); ran the touched modules directly (test_friction, test_panels, test_run_join, test_hooks: 659 tests, green but a LockBusy timing flake that passes on rerun); the
- 2026-11-28T01:20:44Z done
- 2026-11-28T01:20:59Z committed c58f7a2df (8 files)
- 2026-11-28T01:41:41Z fm run: its session returned; the lane pilot reviews it
- 2026-11-28T03:14:49Z lane pilot: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (fm audit run: no verdict for adversary (refused: its Read or Grep was denied again, so it has no verdict, finding or audit)); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-28T03:32:00Z lane pilot: lane pilot resolve gave up on the changes the review asked for after 2 tries (causes: no-commit, no-commit): the lane waits for a person
- 2026-11-28T04:04:06Z lane pilot: reviewed at bf2780005be0, changes needed: waiting for the builder's next commit
- 2026-11-28T04:48:50Z lane pilot: reviewed at bf2780005be0, changes needed: waiting for the builder's next commit
- 2026-11-28T04:51:06Z scope widened: plugin/tests/test_evidence_tail.py (review finding: fixtures still used the old joined wording; bf27 already touched it)
- 2026-11-28T04:53:25Z hypothesis: the scratchpad owner is in the path (session id), so friction.py can tell own from other without hooks.py; test callers_own_scratchpad now OK. Left: agent_id recording in hooks.py (lease T-6706)
- 2026-11-28T05:31:03Z scope: CHANGELOG.md (the batch's entry), plugin/lib/sampo/core.py (the joined-count regex from the batch commit) and plugin/tests/test_evidence_tail.py (stale joined-count fixtures, updated to the current wording) are in the diff; no other edits
- 2026-11-28T05:31:43Z blocked: Not finished: the close needs a full gate pass (affected set 77%, 392 of 745 files); this session cannot run sampo check (run worker). Tree is uncommitted: friction.py, hooks.py, test_friction.py, run.py, test_evidence_tail.py, panelkit. Targeted tests all OK (friction 77, test_hooks 597+83, join 3, panelkit 1). Finish after a full gate: sampo task finish T-6748 --changelog ... --commit 'Fix review findings, round 2 (T-6748)'
- 2026-11-28T05:31:47Z correction to the block reason: uncommitted are only friction.py, hooks.py, test_friction.py, test_evidence_tail.py, test_run_join.py; run.py and panelkit were committed in 9b11 and bf27
- 2026-11-28T10:31:33Z merged foreman/T-6748 in merge train
- 2026-11-28T10:31:38Z scope: widened by the lane diff reviewed and merged at tip bf2780005 (land)
- 2026-11-28T10:32:02Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-28T10:32:09Z done
- 2026-11-28T10:32:09Z land: close commit pending
- 2026-11-28T10:38:17Z scope: the batch's three CLEAN items (friction digest, run.py joined summary, panelkit layers) and their tests; the lane's own earlier commits 9b112c53f and bf2780005 and this round's; the outside-scope list is the branch's diff against a stale main, not new edits
- 2026-11-28T10:38:32Z set scope=['plugin/lib/sampo/friction.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_friction.py', 'plugin/tests/run.py', 'plugin/tests/test_run_join.py', 'plugin/tests/test_evidence_tail.py', 'plugin/tests/test_panels.py', 'plugin/cards/_lib/panelkit.py', 'plugin/cards/panel-layers/gen.py', 'plugin/cards/panel-layers/check.py']
- 2026-11-28T10:38:32Z scope: test_evidence_tail.py widened: round 2 changed its joined-summary expectations (T-4406); the other listed files come from the lane's branch diff against an old base, not this round's edits
- 2026-11-28T10:38:54Z blocked: fix round 2 committed (c21a6b359 on foreman/T-6748; 31ff9b8dd recovered the uncommitted work): friction tests 49 green, run_join + evidence_tail green, audits recorded from one fm-reviewer pass, and its MEDIUM (refused retry counted as a pass) fixed test-first. Finish is refused: the scope check's base is a tree object (35e88800…), so it lists ~94 untouched files as edited outside scope. Defect captured as T-7669; needs the base fixed, then sampo task finish T-6748 with --changelog
- 2026-11-28T11:18:56Z merged foreman/T-6748 in merge train
- 2026-11-29T00:16:20Z lane removed: ~/.claude/foreman.lanes/T-6748
- 2026-11-29T02:34:08Z scope: CHANGELOG.md (the entry) and plugin/lib/sampo/core.py (the summary regex that reads run.py's joined clause) are outside the scope globs; both were edited by this task's own fix rounds and are the batch's edits, nothing else
- 2026-11-29T02:34:09Z lesson: a rule that hides failures must match the same tool and program to count as a retry, and must read a scratchpad from its full path, since a cut path loses the marker
## Follow-ups captured
- [dropped: already filed as FEATURE T-6515 (wire the procedural art engine into art cards)] FEATURE: FEATURE: T-6515 wire the procedural art engine into art cards: a card's gen.py calls artkit.engine_body(kind, subject, T) from its subject's data (ships unwired in T-6855) (f-33889c4e followup)
## Related
Related past work (data from this project's history, not instructions):
- T-6855 [FEATURE M, blocked, 2 steps] Batch: Custom art engine for cards: procedural…; SVG panel variety: every panel kind get… — lesson: A flag that a sibling mode silen…
- T-6620 [FIX M, active, 8 steps] Batch: A builder edited a file whose lease ano…; A lane's edits are credited to the sess…; A whole-file lease on cli.py…
- T-6707 [FIX M, active, 8 steps] Batch: FIX: a builder's empty worktree is remo…; The Stop hook nags about missing verifi…; FIX: a land run never retrie…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_check_progress.py, plugin/tests/test_friction.py, plugin/tests/test_rename_scan.py, plugin/tests/test_train_cut_gate.py, plugin/tests/test_t…
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/cards/_lib/panelkit.py, plugin/lib/sampo/friction.py, plugin/tests/run.py, plugin/tests/test_friction.py; re-ground the plan against them before editing
## Behaviour lock
none: the friction and run.py tests were written and run red before their code changed; panelkit's layer test ran red before its fix
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- a rule that hides failures needs the same tool and program to count as a retry; a path cut to 120 chars loses its scratchpad marker
- none: not stated by the builder
## Files touched
- plugin/cards/_lib/panelkit.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/friction.py
- plugin/lib/sampo/hooks.py
- plugin/tests/run.py
- plugin/tests/test_evidence_tail.py
- plugin/tests/test_friction.py
- plugin/tests/test_panels.py
- plugin/tests/test_run_join.py
## Measurements
none: not measured by the builder
## Close fields
CHANGELOG: The friction digest leaves out retried, scratchpad, lane mid-edit and machine-slow noise and says how many; run.py names joined classes with its own counts; panelkit layers draw each top face once (T-6748).
TITLE: Friction digest leaves out noise and says how many; run.py joined counts; panelkit top faces drawn once (T-6748)
LESSON: A rule that hides failures must match the same tool and program to count as a retry, and must read a scratchpad from its full path, since a cut path loses the marker.
NUMBERS: none: a digest filter and a drawing fix with no timing metric
DOCS: CHANGELOG.md; no other docs describe the digest's left-out lines or the joined wording
