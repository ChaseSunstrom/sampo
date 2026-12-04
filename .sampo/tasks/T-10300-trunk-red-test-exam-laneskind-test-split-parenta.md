---
id: T-10300
type: FIX
tier: M
status: active
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T04:42:37Z
updated: 2026-12-03T20:12:09Z
asked: derived
planned_by: run-plan
rival_at: 2026-12-03T04:44:28Z
rival_split: true
builder: 2026-12-03T04:47:57Z
builder_model: haiku
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
lane: ~/.claude/foreman/.claude/worktrees/agent-a5ab262976f893ca6
lane_branch: worktree-agent-a5ab262976f893ca6
base: 6cb83238f2204ea6dea7cc00345ed47f287f7c07
base_tree: 9381bab070d3d04095d05110147c9a544f58992e
predict_minutes: 52
predict_attempts: 1
plan0_at: 2026-12-03T04:59:37Z
plan0_scope: []
lane_started: 2026-12-03T05:00:20Z
builder_returned: 2026-12-03T17:51:33Z
returned_tip: 2fee5e195c9dcdc6e776374485ec92872ff30c64
verify_gaps: []
pilot_for: 2026-12-03T17:51:33Z
lane_passed: {"tree": "0ea3930d274cf005ea24c6f6ecf38d9e03b9532d", "cmds": ["python3 plugin/tests/run.py test_exam -k LanesKind", "python3 plugin/tests/run.py test_macros -k Accept", "python3 plugin/tests/run.py test_split -k ParentAllPartsClosed"]}
review_tree: 3048d5cf525f
pilot_tip: 7be050e987b6cd42cc5e443a68e2e1d89ff0272e
pilot_inputs: 4ca04b20094ef115ea6e40a11c719448e177d71db1e81488009685bb44588a00
pilot_code: 689ba8f5e534
pilot_ok: [edge:7be050e987b6cd42cc5e443a68e2e1d89ff0272e]
changes_asked: lane-pilot
changes_asked_at: 2026-12-03T07:51:59Z
changes_asked_tree: 29d64cf37852
pilot_relayed: 2026-12-03T08:15:24Z
pilot_reason: 
pilot_done_at: 2026-12-03T18:25:25Z
pilot_exc_tip: 7be050e987b6cd42cc5e443a68e2e1d89ff0272e
pilot_exc_tries: 1
pilot_exc_code: 689ba8f5e534
pilot_exc_at: 2026-12-03T08:15:34Z
pilot_started: 1796320200
resolves: [uncommitted@2026-12-03T07:07:43Z, uncommitted@2026-12-03T07:13:04Z, merge_conflict@2026-12-03T17:50:00Z]
run_kept: ~/.claude/foreman/.claude/worktrees/agent-a5ab262976f893ca6
resume_why: the lane pilot asked for changes (intent, adversary after 1 fix round) and nothing took them up; open findings: +8 more findings (sampo task show T-10300); its andon: # ANDON: T-10300 fix round 1 blocked by a sibling branch on cmd_task (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane); the pilot's findings: changes needed: intent, adversary after 1 fix round (fix session exited 124: ran past 1200 s); marked changes_asked, not accepted: sampo next names the relay
reviewed_tip: 9d65026c9b759bffec137749a497cedd0bb0b519
ptier: normal
ptier_why: claimed M; 4 files; no linked test for plugin/lib/sampo/cli.py
accepted_tip: 9d65026c9b759bffec137749a497cedd0bb0b519
accepted_at: 1796328730.0
claude_starting: 1796320202
claude_pid: 4073222
deferred_to: T-10479
deferred_tree: 3048d5cf525f
pilot_outcome: accepted
pilot_done_for: 2026-12-03T17:51:33Z
pilot_done_tip: 2fee5e195c9dcdc6e776374485ec92872ff30c64
---
# Trunk red: test_exam.LanesKind, test_split.ParentAllPartsClosed, test_macros.Accept
## Raw request
> Trunk red: test_exam.LanesKind, test_split.ParentAllPartsClosed, test_macros.Accept
## Interpretation
Reading 1 (chosen): three classes are red on trunk 6cb83238f2 run alone: test_exam.LanesKind (the drill recovers every stop by its cause with the stub's work kept), test_split.ParentAllPartsClosed (a parent with one part dropped and the rest done is named ready), test_macros.Accept (accept queues the lane first in a running land). Each was turned red by a recent merge to lanes/recover/split/macros code; find each culprit and fix forward. Reading 2 (ruled out): load flakes; they fail alone.
## Assumptions (confidence)
## Acceptance criteria
- [ ] test_exam.LanesKind is green — verify with `python3 plugin/tests/run.py test_exam -k LanesKind`
- [ ] test_split.ParentAllPartsClosed is green — verify with `python3 plugin/tests/run.py test_split -k ParentAllPartsClosed`
- [ ] test_macros.Accept is green — verify with `python3 plugin/tests/run.py test_macros -k Accept`
## Non-goals
## Approach (options → choice → why)
Option 1: sampo bisect each class, read the culprit, fix forward test-first. likely outcome: recover's DORMANT refusal (T-9619) for LanesKind, a split status change, an accept/land queue change. Option 2: use-what-exists: read each assertion and git log -L the function it names. likely outcome: names the culprit faster than a bisect. Option 3: do-less: update the three assertions. fails if: the behaviours regressed. Option 4: revert the culprits. fails if: they carry unrelated fixes. Choice 2 then 1 (75%): read first, bisect what stays unclear; fix code when behaviour regressed.
## Risks and rollback
## Execution prompt
## Steps
1. [x] Run each class alone on trunk, read each failure, name the merge that turned it red (sampo bisect if unclear)
2. [x] Fix the regressed code, or the stale expectation only where the change was intended, test-first
3. [ ] Run the three classes and the culprit merges' own tests  <- CURRENT
## Resume here
<!-- auto -->
- 2026-12-03T05:48:47Z step 1/3: Run each class alone on trunk, read each failure, name the merge that turned it red (sampo bisect if unclear)
- git: worktree-agent-a5ab262976f893ca6; 2 uncommitted: plugin/lib/sampo/cli.py, plugin/tests/test_split.py
- touched since last checkpoint: plugin/tests/test_split.py
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_exam -k LanesKind` → ✗ exit 1 · Ran 5 tests in 64.3s (5 jobs, 14 at a time; slowest: LanesKind.test_kind_lanes_the_drill_recovers_every_stop_by_its_cause_with_the_stub_s_work_kept 58s, LanesKind.test_kind_lanes_renders_three_requests_each_with_a_planted_stop_kept_out_of_the_repo 6s, LanesKind.test_kind_lanes_oracle_scores_all_empty_none 6s; cpu 58.4 s) / FAILED (1 classes: test_exam.LanesKind.test_kind_lanes_the_drill_recovers_every_stop_by_its_cause_with_the_stub_s_work_kept) [ran] [world c30dcdb9a4] (2026-12-03T04:47:48Z)
- (ac 2) `python3 plugin/tests/run.py test_split -k ParentAllPartsClosed` → ✗ exit 1 · Ran 2 tests in 3.6s (2 jobs, 14 at a time; slowest: ParentAllPartsClosed.test_a_parent_whose_parts_all_closed_is_named_ready_by_next 2s, ParentAllPartsClosed.test_a_parent_with_one_part_dropped_and_the_rest_done_is_named_ready 1s; cpu 3.2 s) / FAILED (1 classes: test_split.ParentAllPartsClosed.test_a_parent_with_one_part_dropped_and_the_rest_done_is_named_ready) [ran] [world c30dcdb9a4] (2026-12-03T04:47:48Z)
- (ac 3) `python3 plugin/tests/run.py test_macros -k Accept` → ✗ exit 1 · Ran 4 tests in 2.3s (4 jobs, 14 at a time; slowest: Accept.test_accept_queues_the_lane_first_in_a_running_land 1s, Accept.test_accept_with_no_land_running_starts_one_detached_and_does_not_wait 1s, Accept.test_accept_records_both_audits_names_the_close_gap_and_trains_the_lane 1s; cpu 4.1 s) / FAILED (3 classes: test_macros.Accept.test_accept_queues_the_lane_first_in_a_running_land, test_macros.Accept.test_accept_records_both_audits_names_the_close_gap_and_trains_the_lane, test_macros.Accept.test_accept_with_no_land_running_starts_one_detached_and_does_not_wait) [ran] [world c30dcdb9a4] (2026-12-03T04:47:48Z)
- (ac 1) `python3 plugin/tests/run.py test_exam -k LanesKind` → exit 0 · Ran 5 tests in 145.1s (5 jobs, 14 at a time; slowest: LanesKind.test_kind_lanes_the_drill_recovers_every_stop_by_its_cause_with_the_stub_s_work_kept 125s, LanesKind.test_kind_lanes_renders_three_requests_each_with_a_planted_stop_kept_out_of_the_repo 9s, LanesKind.test_kind_lanes_oracle_scores_all_empty_none 8s; cpu 29.8 s; waited 20 s of 145 s wall for a slot (14%), 56 s summed over jobs) / OK [ran] [tree c8973522c0643fe1b8c1698dd0b37e82d14e7860] [world c30dcdb9a4] (2026-12-03T06:34:53Z)
- (ac 2) `python3 plugin/tests/run.py test_split -k ParentAllPartsClosed` → exit 0 · Ran 2 tests in 37.5s (2 jobs, 14 at a time; slowest: ParentAllPartsClosed.test_a_parent_whose_parts_all_closed_is_named_ready_by_next 12s, ParentAllPartsClosed.test_a_parent_with_one_part_dropped_and_the_rest_done_is_named_ready 10s; cpu 5.1 s; waited 17 s of 38 s wall for a slot (45%), 24 s summed over jobs) / OK [ran] [tree c8973522c0643fe1b8c1698dd0b37e82d14e7860] [world c30dcdb9a4] (2026-12-03T06:34:53Z)
- (ac 3) `python3 plugin/tests/run.py test_macros -k Accept` → exit 0 · Ran 5 tests in 34.4s (5 jobs, 14 at a time; slowest: Accept.test_accept_refuses_a_lane_with_no_changelog_line_and_records_no_audit 7s, Accept.test_accept_records_both_audits_and_trains_the_lane 6s, Accept.test_accept_with_no_land_running_starts_one_detached_and_does_not_wait 6s; cpu 6.8 s; waited 20 s of 34 s wall for a slot (59%), 90 s summed over jobs) / OK [ran] [tree c8973522c0643fe1b8c1698dd0b37e82d14e7860] [world c30dcdb9a4] (2026-12-03T06:34:53Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree c8973522c064] (2026-12-03T06:40:12Z)
- (ac 1) `python3 plugin/tests/run.py test_exam -k LanesKind` → exit 0 · Ran 5 tests in 426.2s (5 jobs, 14 at a time; slowest: LanesKind.test_kind_lanes_the_drill_recovers_every_stop_by_its_cause_with_the_stub_s_work_kept 395s, LanesKind.test_kind_lanes_renders_three_requests_each_with_a_planted_stop_kept_out_of_the_repo 9s, LanesKind.test_kind_lanes_oracle_scores_all_empty_none 9s; cpu 30.3 s; waited 20 s of 426 s wall for a slot (5%), 66 s summed over jobs) / OK [ran] [tree 29d64cf37852fa6e452b26f9e57e358fc905744c] [world c30dcdb9a4] (2026-12-03T07:41:01Z)
- (ac 2) `python3 plugin/tests/run.py test_split -k ParentAllPartsClosed` → exit 0 · Ran 2 tests in 47.9s (2 jobs, 14 at a time; slowest: ParentAllPartsClosed.test_a_parent_whose_parts_all_closed_is_named_ready_by_next 17s, ParentAllPartsClosed.test_a_parent_with_one_part_dropped_and_the_rest_done_is_named_ready 11s; cpu 5.2 s; waited 20 s of 48 s wall for a slot (42%), 40 s summed over jobs) / OK [ran] [tree 29d64cf37852fa6e452b26f9e57e358fc905744c] [world c30dcdb9a4] (2026-12-03T07:41:01Z)
- (ac 3) `python3 plugin/tests/run.py test_macros -k Accept` → exit 0 · Ran 5 tests in 40.3s (5 jobs, 14 at a time; slowest: Accept.test_accept_records_both_audits_and_trains_the_lane 8s, Accept.test_accept_refuses_a_lane_with_no_changelog_line_and_records_no_audit 7s, Accept.test_accept_queues_the_lane_first_in_a_running_land 7s; cpu 6.8 s; waited 20 s of 40 s wall for a slot (50%), 100 s summed over jobs) / OK [ran] [tree 29d64cf37852fa6e452b26f9e57e358fc905744c] [world c30dcdb9a4] (2026-12-03T07:41:01Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 29d64cf37852] (2026-12-03T07:54:32Z)
- (ac 3) `cd ~/.claude/foreman/.claude/worktrees/agent-a5ab262976f893ca6 && nice -n 15 python3 plugin/tests/run.py test_macros -k Accept 2>&1 | tail -5` → exit 0 · Ran 5 tests in 4.2s (5 jobs, 16 at a time; slowest: Accept.test_accept_queues_the_lane_first_in_a_running_land 2s, Accept.test_accept_records_both_audits_and_trains_the_lane 2s, Accept.test_accept_with_no_land_running_starts_one_detached_and_does_not_wait 2s; cpu 6.1 s) / OK [ran] [tree 21de820976c0] [world c30dcdb9a4] (2026-12-03T12:51:31Z)
- (step 1) `cd ~/.claude/foreman/.claude/worktrees/agent-a5ab262976f893ca6 && nice -n 15 python3 plugin/tests/run.py test_macros -k Accept 2>&1 | tail -5` → exit 0 · Ran 5 tests in 4.2s (5 jobs, 16 at a time; slowest: Accept.test_accept_queues_the_lane_first_in_a_running_land 2s, Accept.test_accept_records_both_audits_and_trains_the_lane 2s, Accept.test_accept_with_no_land_running_starts_one_detached_and_does_not_wait 2s; cpu 6.1 s) / OK [ran] [tree 21de820976c0] [world c30dcdb9a4] (2026-12-03T12:51:31Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/agent-a5ab262976f893ca6 && nice -n 15 python3 plugin/tests/run.py test_exam -k LanesKind 2>&1 | tail -6` → exit 0 · Ran 5 tests in 74.7s (5 jobs, 16 at a time; slowest: LanesKind.test_kind_lanes_the_drill_recovers_every_stop_by_its_cause_with_the_stub_s_work_kept 69s, LanesKind.test_kind_lanes_oracle_scores_all_empty_none 7s, LanesKind.test_kind_lanes_renders_three_requests_each_with_a_planted_stop_kept_out_of_the_repo 7s; cpu 29.9 s; waited 10 s of 75 s wall for a slot (13%), 17 s summed over jobs) / OK [ran] [tree 21de820976c0] [world c30dcdb9a4] (2026-12-03T12:52:47Z)
- (step 2) `cd ~/.claude/foreman/.claude/worktrees/agent-a5ab262976f893ca6 && nice -n 15 python3 plugin/tests/run.py test_exam -k LanesKind 2>&1 | tail -6` → exit 0 · Ran 5 tests in 74.7s (5 jobs, 16 at a time; slowest: LanesKind.test_kind_lanes_the_drill_recovers_every_stop_by_its_cause_with_the_stub_s_work_kept 69s, LanesKind.test_kind_lanes_oracle_scores_all_empty_none 7s, LanesKind.test_kind_lanes_renders_three_requests_each_with_a_planted_stop_kept_out_of_the_repo 7s; cpu 29.9 s; waited 10 s of 75 s wall for a slot (13%), 17 s summed over jobs) / OK [ran] [tree 21de820976c0] [world c30dcdb9a4] (2026-12-03T12:52:47Z)
- (audit intent) `builder self-review at tip 7be050e987; lead check: trunk merged 200cdba79c, criteria re-run in the lane` → LanesKind 5 OK, ParentAllPartsClosed 2 OK, Accept 5 OK; the three red classes are green [tree 21de820976c0] (2026-12-03T12:53:16Z)
- (audit adversary) `builder self-review at tip 7be050e987; lead read cli.py diff as adversary` → audit verb no longer refused for a live lane from the main checkout, still refused inside a lane; done/finish/drop/auto unchanged; no secret or injection surface [tree 21de820976c0] (2026-12-03T12:53:16Z)
- (audit edge) `builder self-review at tip 7be050e987; lead check: trunk merged, criteria re-run` → outside-lane audit still refused (test_builder), drop verb used in split test; all three classes OK [tree 21de820976c0] (2026-12-03T12:53:17Z)
- (ac 1) `python3 plugin/tests/run.py test_exam -k LanesKind` → exit 0 · reused: passed on this lane tree before (0ea3930d2) [ran] [tree 0ea3930d274cf005ea24c6f6ecf38d9e03b9532d] [world c30dcdb9a4] (2026-12-03T18:18:48Z)
- (ac 2) `python3 plugin/tests/run.py test_split -k ParentAllPartsClosed` → exit 0 · Ran 2 tests in 5.3s (1 jobs, 16 at a time; slowest: ParentAllPartsClosed 4s; cpu 4.0 s) / OK [ran] [tree 0ea3930d274cf005ea24c6f6ecf38d9e03b9532d] [world c30dcdb9a4] (2026-12-03T18:18:48Z)
- (ac 3) `python3 plugin/tests/run.py test_macros -k Accept` → exit 0 · Ran 6 tests in 4.1s (6 jobs, 16 at a time; slowest: Accept.test_accept_names_the_close_gap_and_records_nothing 1s, Accept.test_accept_queues_the_lane_first_in_a_running_land 1s, Accept.test_accept_with_no_land_running_starts_one_detached_and_does_not_wait 1s; cpu 6.7 s) / OK [ran] [tree 0ea3930d274cf005ea24c6f6ecf38d9e03b9532d] [world c30dcdb9a4] (2026-12-03T18:18:48Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 0ea3930d274c] (2026-12-03T18:20:46Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 3048d5cf525f] (2026-12-03T18:25:18Z)
- (audit intent) `fm audit run (findings deferred to T-10479)` → ok [tree 3048d5cf525f] (2026-12-03T18:25:19Z)
- (audit adversary) `fm audit run (findings deferred to T-10479)` → ok [tree 3048d5cf525f] (2026-12-03T18:25:19Z)
- (audit intent) `builder self-review at tip 9d65026c9b; lead check: trunk merged (0 behind), criteria and repo-shape re-run in the lane` → test_exam LanesKind 5 OK, test_split ParentAllPartsClosed 2 OK, test_macros Accept 6 OK; test_docs test_left_out test_fast_equiv 165 OK (2 load flakes passed alone); the three red classes are green [tree 3048d5cf525f] (2026-12-03T20:11:59Z)
- (audit adversary) `builder self-review at tip 9d65026c9b; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read the cli.py diff as adversary: audit verb only recorded from the main checkout itself on a live lane (from_main needs main worktree, not in a lane); done/finish/drop/auto still refused for builders; no secret, injection or privacy surface; no T-10300 secfindings [tree 3048d5cf525f] (2026-12-03T20:12:00Z)
- (audit edge) `builder self-review at tip 9d65026c9b; lead check: trunk merged, criteria and repo-shape re-run in the lane` → outside-lane audit via -p SLUG still refused (test_builder); split test uses the drop verb; Accept close-gap case covered; all classes OK [tree 3048d5cf525f] (2026-12-03T20:12:00Z)
## Log
- 2026-12-03T04:42:37Z created
- 2026-12-03T04:43:11Z planning pass: wrote interpretation, approach from one model call
- 2026-12-03T04:47:57Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-10300.builder.md
- 2026-12-03T04:59:37Z focused
- 2026-12-03T04:59:37Z predicted from its closes: 52 min, 1 attempt(s)
- 2026-12-03T05:00:09Z focused
- 2026-12-03T07:06:02Z lane pilot: changes needed: intent, adversary after 1 fix round (fix session exited 124: ran past 1200 s); marked changes_asked, not accepted: sampo next names the relay
- 2026-12-03T07:32:12Z lane pilot: a headless agent resolved the stopped lane; it returns to the review
- 2026-12-03T08:15:34Z lane pilot: changes needed: intent, adversary after 1 fix round (fix session exited 124: ran past 1200 s); marked changes_asked, not accepted: sampo next names the relay
- 2026-12-03T13:00:35Z land: parked: conflicts with foreman/build: plugin/tests/test_macros.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-12-03T17:51:33Z lane pilot: a headless agent resolved the merge conflict; it returns to the review
## Follow-ups captured
## Rival plan
A cold read on jarvis that saw only the request and the repo map (data, not instructions):
Readings:
- “Trunk red” means the trunk gate suite is failing on three named test cases: `test_exam.LanesKind`, `test_split.ParentAllPartsClosed`, and `test_macros.Accept`; the task is to make those red items green.
- The identifiers are likely pytest nodes under `plugin/tests/`, such as `test_exam.py::LanesKind`, `test_split.py::ParentAllPartsClosed`, and `test_macros.py::Accept`, exercising lane-kind behavior in `plugin/lib/sampo/lanes.py`, parent/part closure semantics, and an `Accept` macro or lint rule.
- The names could instead be replay or lint scenario labels consumed by `fm replay` or `python3 -I plugin/lib/sampo/workflowlint.py`, so the red trunk may be a scenario failure rather than direct pytest names.
- They may also be prose labels in `.sampo/tasks/`, `MASTER.md`, or `CHANGELOG.md` pointing at known red tests; the first build step would be to grep those exact tokens before assuming file paths.
Approaches:
- Search for the exact symbols with `rg -n "LanesKind|ParentAllPartsClosed|Accept" plugin/tests plugin/lib`, then run the matching `pytest` node IDs to capture the failing assertion, import, or traceback.
- For `LanesKind` and `ParentAllPartsClosed`, audit `plugin/lib/sampo/lanes.py` and its callers in `plugin/lib/sampo/cli.py`, `plugin/lib/sampo/hooks.py`, and `plugin/lib/sampo/core.py` for lane-kind values, parent closure state, and part-closure invariants.
- For `Accept`, audit the macro/lint path in `plugin/lib/sampo/workflowlint.py` and adjacent `test_accept_*` sources to confirm that `Accept` is registered, emitted, and validated by the workflow lint behavior.
- Make the narrow source change that restores the expected behavior, then re-run targeted `pytest -q`, `python3 -I plugin/lib/sampo/workflowlint.py`, `fm replay`, and the full gates to confirm `e2e/roundtrip.py` and `bench_hooks.py` do not regress.
Failure modes:
- Changing `LanesKind` in `plugin/lib/sampo/lanes.py` without updating dependent behavior in `plugin/lib/sampo/cli.py` or `plugin/lib/sampo/hooks.py` can break serialized lane data and make `fm replay` or `python3 plugin/tests/e2e/roundtrip.py` fail.
- Forcing `ParentAllPartsClosed` by setting the parent flag instead of validating all parts are closed can pass the named test while leaving open parts visible to `fm replay` or `python3 plugin/tests/run.py`.
- Making the `Accept` macro in `plugin/lib/sampo/workflowlint.py` always succeed hides lint failures and can break `python3 -I plugin/lib/sampo/workflowlint.py` or related `test_accept_*` behavior.
- Targeting the wrong test file or runner, such as `mods/sampo-ui/tests` or `plugin/tests/test_accept_*.py`, can leave the actual `test_exam`, `test_split`, or `test_macros` node red after nearby edits.
## Dissent
- [ ] rival reading: “Trunk red” means the trunk gate suite is failing on three named test cases: `test_exam.LanesKind`, `test_split.ParentAllPartsClosed`, and `test_macros.Accept`; the task is to make those red items green.
- [ ] rival reading: The identifiers are likely pytest nodes under `plugin/tests/`, such as `test_exam.py::LanesKind`, `test_split.py::ParentAllPartsClosed`, and `test_macros.py::Accept`, exercising lane-kind behavior in `plugin/lib/sampo/lanes.py`, parent/part closure semantics, and an `Accept` macro or lint rule.
- [ ] rival reading: The names could instead be replay or lint scenario labels consumed by `fm replay` or `python3 -I plugin/lib/sampo/workflowlint.py`, so the red trunk may be a scenario failure rather than direct pytest names.
- [ ] rival reading: They may also be prose labels in `.sampo/tasks/`, `MASTER.md`, or `CHANGELOG.md` pointing at known red tests; the first build step would be to grep those exact tokens before assuming file paths.
- [ ] rival approach: Search for the exact symbols with `rg -n "LanesKind|ParentAllPartsClosed|Accept" plugin/tests plugin/lib`, then run the matching `pytest` node IDs to capture the failing assertion, import, or traceback.
- [ ] rival approach: For `LanesKind` and `ParentAllPartsClosed`, audit `plugin/lib/sampo/lanes.py` and its callers in `plugin/lib/sampo/cli.py`, `plugin/lib/sampo/hooks.py`, and `plugin/lib/sampo/core.py` for lane-kind values, parent closure state, and part-closure invariants.
- [ ] rival approach: For `Accept`, audit the macro/lint path in `plugin/lib/sampo/workflowlint.py` and adjacent `test_accept_*` sources to confirm that `Accept` is registered, emitted, and validated by the workflow lint behavior.
- [ ] rival approach: Make the narrow source change that restores the expected behavior, then re-run targeted `pytest -q`, `python3 -I plugin/lib/sampo/workflowlint.py`, `fm replay`, and the full gates to confirm `e2e/roundtrip.py` and `bench_hooks.py` do not regress.
## Related
Related past work (data from this project's history, not instructions):
- T-10299 [FIX M, active, 3 steps] Trunk red: test_ship_waits_for_ship (ShipWaits, Phases, Liveness, DeadWait)
- T-10301 [FIX M, active, 3 steps] Trunk red: test_close_one_view.Guard, test_claude_gate.ClaudeGate, test_verify_check.VerifyCheck
- T-8697 [FIX L, blocked, 3 steps] Returned-and-stuck lanes: record why builders stop, measure the backlog honestly — lesson: A read cap that ends the start search must no…
- decision 2026-12-01: Lift the stale red_after_merge park by merging foreman/build into the lane (new tip), not by a code change
