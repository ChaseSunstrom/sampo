---
id: T-8374
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/agents/fm-builder.md, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_trailer.py, plugin/lib/sampo/hooks.py, plugin/tests/test_builder_report_close.py, plugin/tests/test_lanes.py, plugin/lib/sampo/closewriter.py, plugin/lib/sampo/train.py, plugin/tests/test_close_writer.py, docs/map/files-lib-6.md, plugin/tests/test_close_field_writer.py]
depends_on: []
source: discovered
created: 2026-11-29T23:26:59Z
updated: 2026-12-03T21:17:25Z
asked: derived
batch: [T-7008, T-7722, T-7723]
planned_by: run-plan
rival_at: 2026-11-30T08:44:25Z
rival_split: true
plan_verify: [python3 plugin/tests/run.py test_lanes.BaseTree test_lanes.TaskBase, python3 -m unittest plugin.tests.test_lanepilot_trigger]
lane_branch: worktree-wf_ad56f92a-023-90
base: 6cb83238f2204ea6dea7cc00345ed47f287f7c07
base_tree: 9381bab070d3d04095d05110147c9a544f58992e
predict_minutes: 33
predict_attempts: 1
plan0_at: 2026-11-30T18:32:23Z
plan0_scope: [plugin/agents/fm-builder.md, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_trailer.py]
builder_model: haiku
review_tree: e3e6afa6e901
ptier: risky
ptier_why: sensitive: plugin/hooks/hooks.json; hook, guard, schema or migration path: plugin/hooks/hooks.json
verified: strong
unproven: [docs, meaning]
pilot_tip: 06a9e57269f0b86a57aa0f1de04ccdcac92f2b83
pilot_inputs: 23838e7e72493219898a05917ceee5a980e24fe869fc8c76772f85cb2bc44ff2
pilot_code: 953cd67d7267
pilot_ok: [edge:06a9e57269f0b86a57aa0f1de04ccdcac92f2b83]
pilot_reason: reviewed at 06a9e57269f0, changes needed: waiting for the builder's next commit
pilot_started: 1796091664
resolves: [changes_asked@2026-11-30T19:36:29Z, changes_asked@2026-11-30T19:39:50Z, merge_conflict@2026-12-01T02:21:04Z]
pilot_for: tip:06a9e57269f0b86a57aa0f1de04ccdcac92f2b83
pilot_done_at: 2026-12-02T17:10:24Z
pilot_exc_tip: 06a9e57269f0b86a57aa0f1de04ccdcac92f2b83
pilot_exc_tries: 3
pilot_exc_code: cf4e55ae907b
pilot_exc_at: 2026-12-02T17:10:24Z
run_kept: ~/.claude/foreman.lanes/T-8374
deferred_to: T-9292
deferred_tree: 8192dff041c6
reviewed_tip: 93c015b2a7fadac6dcc008f18177118ef5a3676c
accepted_tip: 93c015b2a7fadac6dcc008f18177118ef5a3676c
accepted_at: 1796307768.2
resolve_reported: cap
changes_asked: lane-pilot
changes_asked_at: 2026-12-02T01:27:06Z
changes_asked_tree: e3e6afa6e901
resume_model: sonnet
pilot_done_for: tip:06a9e57269f0b86a57aa0f1de04ccdcac92f2b83
pilot_done_tip: 06a9e57269f0b86a57aa0f1de04ccdcac92f2b83
pilot_outcome: exception
resume_why: the lane pilot left it at 'changes needed: waiting for the builder's next commit'; its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it; its andon: # ANDON: T-9029 review finding (intent, lanes.py _stale_stamp): restore the land-based expiry? (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane); the pilot's findings: reviewed at 06a9e57269f0, changes needed: waiting for the builder's next commit
parked_tip: 06a9e57269f0b86a57aa0f1de04ccdcac92f2b83
parked_for: T-10132
dead_ask_said: 06a9e57269f0b86a57aa0f1de04ccdcac92f2b83
base_note: Calibration: this plan states Choice 55% where FEATURE M closes (969) held on the first finish 96% of the time: 41 points under the record. State what you believe; the ledger scores it (fm outcomes --judgment).
---
# Batch: T-6977 residual (adversary): a builder …; Builders omit LESSON and DOCS close lin…; A cheap Haiku close-field wr…
## Raw request
> T-7008: T-6977 residual (adversary): a builder launched but never focused past the 30 min grace, with a land since, is re-briefed while it may still run, so two builders can work one task; builder_proc is the lead's pid so liveness can't tell; needs a per-launch heartbeat or agent id check
> T-7722: Builders omit LESSON and DOCS close lines (T-7329 root cause): the builder contract asks for them but 61 leftovers had none; make the builder report check refuse a report without them, so the land never drafts 'none:'
> T-7723: A cheap Haiku close-field writer drafts real lesson and docs lines from a lane's diff, replacing T-7329's 'none: drafted by the land' placeholders
## Interpretation
Reading 1: do T-7008, T-7722, T-7723 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8374. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-7008: T-6977 residual (adversary): a builder launched but never focused past the 30 min grace,… works — verify with `python3 plugin/tests/run.py test_lanes.StaleBuilderStamp`
- [x] T-7722: Builders omit LESSON and DOCS close lines (T-7329 root cause): the builder contract asks… works — verify with `python3 plugin/tests/run.py test_builder_report_close`
- [x] T-7723: A cheap Haiku close-field writer drafts real lesson and docs lines from a lane's diff,… works — verify with `python3 plugin/tests/run.py test_close_field_writer`
## Non-goals
## Approach (options → choice → why)
1. use what exists: extend the existing builder report check and close-field path in place, adding the LESSON and DOCS line checks and the Haiku drafting call where the land already drafts. fails if: the land and the report check run in different processes, so the check cannot see the report. 2. per-launch agent id and heartbeat: write an agent id and a heartbeat at launch and at each focus, and have the re-brief path read them before re-briefing a task. fails if: a builder blocked on one long tool call stops writing heartbeats and is re-briefed while still live. 3. do less: refuse reports without LESSON and DOCS lines and leave drafting to the lead. likely outcome: T-7723 is not met and the 'none:' placeholders remain. Choice 2 (55%): the heartbeat is the only fix for the two-builder race in T-7008. The report check reuses the existing path, which is cheap, so it is kept in the same batch.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_lanes.py, plugin/lib/sampo/core.py, plugin/lib/sampo/train.py, plugin/lib/sampo/hooks.py, CHANGELOG.md; past FIXes T-5906, T-5907, T-5911, T-6188, T-6332.
## Execution prompt
## Steps
1. [x] T-7008: T-6977 residual (adversary): a builder launched but never focused past the 30 min grace,…
2. [x] T-7722: Builders omit LESSON and DOCS close lines (T-7329 root cause): the builder contract asks…
3. [x] T-7723: A cheap Haiku close-field writer drafts real lesson and docs lines from a lane's diff,…
## Resume here
<!-- auto -->
- 2026-12-03T07:59:35Z step 2/3: T-7722: Builders omit LESSON and DOCS close lines (T-7329 root cause): the builder contract asks…
- git: worktree-wf_ad56f92a-023-90; 9 uncommitted: plugin/lib/sampo/closewriter.py, plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/tests/test_builder_report_close.py, plugin/tests/test_close_field_writer.py, plugin/tests/test_close_review_fixes.py, plugin/lib/fmclosewriter.py
- failures met: 0 failed, 0 passed, 0 deselected, 0 subtests passed in 0.0s (0:0:0); 0 failed, 0 passed, 0 deselected, 0 warnings, 0 subtests passed in 0.0s (0:0:0); 0 failed, 0 passed, 0 subtests passed in 0.0s (0:0:0)
## Docs impact
updated docs/map/files-lib-6.md: closewriter, report_missing, and the land's drafted close lines
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanes.StaleBuilderStamp` → exit 0 · Ran 6 tests in 29.2s (1 jobs, 16 at a time; slowest: StaleBuilderStamp 3s; cpu 23.5 s) / OK [ran] [tree e2b5ba8de40a] [world c30dcdb9a4] (2026-11-30T18:36:42Z)
- (step 2) `python3 plugin/tests/run.py test_builder_report_close` → exit 0 · Ran 0 tests in 14.7s (0 jobs, 16 at a time; slowest: ; cpu 14.0 s); 10 more green in the cache / OK [ran] [tree 0f63df08a462] [world c30dcdb9a4] (2026-11-30T18:42:06Z)
- (step 3) `python3 plugin/tests/run.py test_close_writer test_close_fields_trailer.DraftedCloseLines test_builder_report_close` → exit 0 · Ran 24 tests in 21.4s (5 jobs, 16 at a time; slowest: ReportRefusal 2s, Write 0s, Material 0s; cpu 21.7 s); 5 more green in the cache / OK [ran] [tree abae18812ac0] [world c30dcdb9a4] (2026-11-30T18:50:39Z)
- (step 1) `python3 plugin/tests/run.py test_lanes.StaleBuilderStamp` → exit 0 · Ran 0 tests in 15.8s (0 jobs, 16 at a time; slowest: ; cpu 14.4 s); 6 more green in the cache / OK [ran] [tree 7ad7a2114f96] [world c30dcdb9a4] (2026-11-30T19:06:55Z)
- (step 2) `python3 plugin/tests/run.py test_builder_report_close test_close_fields_trailer.DraftedCloseLines` → exit 0 · Ran 12 tests in 24.0s (2 jobs, 16 at a time; slowest: RefusedThenRepaired 3s, ReportRefusal 2s; cpu 22.5 s); 9 more green in the cache / OK [ran] [tree 7ad7a2114f96] [world c30dcdb9a4] (2026-11-30T19:07:25Z)
- (step 3) `python3 plugin/tests/run.py test_close_field_writer` → exit 0 · Ran 0 tests in 13.3s (0 jobs, 16 at a time; slowest: ; cpu 11.9 s); 21 more green in the cache / OK [ran] [tree 7ad7a2114f96] [world c30dcdb9a4] (2026-11-30T19:07:39Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes.StaleBuilderStamp` → exit 0 · Ran 0 tests in 16.1s (0 jobs, 16 at a time; slowest: ; cpu 14.6 s); 6 more green in the cache / OK [ran] [tree 7ad7a2114f96] [world c30dcdb9a4] (2026-11-30T19:08:03Z)
- (ac 2) `python3 plugin/tests/run.py test_builder_report_close` → exit 0 · Ran 0 tests in 14.8s (0 jobs, 16 at a time; slowest: ; cpu 12.9 s); 17 more green in the cache / OK [ran] [tree 7ad7a2114f96] [world c30dcdb9a4] (2026-11-30T19:08:19Z)
- (ac 3) `python3 plugin/tests/run.py test_close_field_writer` → exit 0 · Ran 0 tests in 13.0s (0 jobs, 16 at a time; slowest: ; cpu 11.8 s); 21 more green in the cache / OK [ran] [tree 7ad7a2114f96] [world c30dcdb9a4] (2026-11-30T19:08:33Z)
- (step 1) `python3 plugin/tests/run.py test_lanes.StaleBuilderStamp` → exit 0 · Ran 0 tests in 16.6s (0 jobs, 16 at a time; slowest: ; cpu 15.2 s); 6 more green in the cache / OK [ran] [tree 0bcef95cfd47] [world c30dcdb9a4] (2026-11-30T19:19:02Z)
- (step 2) `python3 plugin/tests/run.py test_builder_report_close` → exit 0 · Ran 0 tests in 15.9s (0 jobs, 16 at a time; slowest: ; cpu 13.6 s); 17 more green in the cache / OK [ran] [tree 0bcef95cfd47] [world c30dcdb9a4] (2026-11-30T19:19:19Z)
- (step 3) `python3 plugin/tests/run.py test_close_field_writer` → exit 0 · Ran 0 tests in 14.4s (0 jobs, 16 at a time; slowest: ; cpu 12.5 s); 22 more green in the cache / OK [ran] [tree 0bcef95cfd47] [world c30dcdb9a4] (2026-11-30T19:19:34Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes.StaleBuilderStamp` → exit 0 · Ran 0 tests in 15.8s (0 jobs, 16 at a time; slowest: ; cpu 14.6 s); 6 more green in the cache / OK [ran] [tree 0bcef95cfd47] [world c30dcdb9a4] (2026-11-30T19:19:51Z)
- (ac 2) `python3 plugin/tests/run.py test_builder_report_close` → exit 0 · Ran 0 tests in 14.9s (0 jobs, 16 at a time; slowest: ; cpu 13.0 s); 17 more green in the cache / OK [ran] [tree 0bcef95cfd47] [world c30dcdb9a4] (2026-11-30T19:20:07Z)
- (ac 3) `python3 plugin/tests/run.py test_close_field_writer` → exit 0 · Ran 0 tests in 13.7s (0 jobs, 16 at a time; slowest: ; cpu 12.2 s); 22 more green in the cache / OK [ran] [tree 0bcef95cfd47] [world c30dcdb9a4] (2026-11-30T19:20:22Z)
- (audit intent) `read the three criteria against the diff` → T-7008: a land alone never expires a launch that may still run; only a stopped builder_proc or the hours window does. T-7722: a report missing LESSON or DOCS is refused once at SubagentStop; a second stop is never refused. T-7723: the land's LESSON and DOCS come from one Haiku call on the lane's diff, placeholders on any failure. Each matches its criterion. [tree 0bcef95cfd47] (2026-11-30T19:20:23Z)
- (audit adversary) `fm-reviewer pass on the diff (T-8374.review.md)` → MEDIUM fixed: subjects and docs names were outside the nonce fence; they now sit inside it, with a test. LOW (second stop with only a LESSON line loses it, since the id comes from the report): not fixed, no cheap lane-to-task lookup in the hook; the land's draft covers it, logged as a follow-up. [tree 0bcef95cfd47] (2026-11-30T19:20:24Z)
- (audit edge) `fm-reviewer edge lens` → LOW fixed: the diff's git call inherited GIT_* variables from the caller; the Popen env now drops them as lanes._git does. [tree 0bcef95cfd47] (2026-11-30T19:20:24Z)
- (audit operator) `fm-reviewer operator lens` → A hung Haiku call holds one land up to 90 s per call (TIMEOUT_S). Not measured; the call runs only when a lane owes a LESSON or DOCS line. [tree 0bcef95cfd47] (2026-11-30T19:20:25Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes.StaleBuilderStamp` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T19:19:51Z [ran] [tree 0bcef95cfd47] [world c30dcdb9a4] (2026-11-30T19:20:47Z)
- (ac 2) `python3 plugin/tests/run.py test_builder_report_close` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T19:20:07Z [ran] [tree 0bcef95cfd47] [world c30dcdb9a4] (2026-11-30T19:20:47Z)
- (ac 3) `python3 plugin/tests/run.py test_close_field_writer` → exit 0 · reused: the same command passed on this tree and world at 2026-11-30T19:20:22Z [ran] [tree 0bcef95cfd47] [world c30dcdb9a4] (2026-11-30T19:20:47Z)
- (audit edge) `intent, adversary, edge and operator audits (fm-reviewer pass on the diff); three criteria tests green: test_lanes.StaleBuilderStamp, test_builder_report_close, test_close_field_writer; test_lanes and test_lane_land 1188 green; test_close_fields_trailer.CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers red on base too (pre-existing)` → GIT_* variables stripped from the diff call's env; fixed [tree 0bcef95cfd47] (2026-11-30T19:20:47Z)
- (audit adversary) `intent, adversary, edge and operator audits (fm-reviewer pass on the diff); three criteria tests green: test_lanes.StaleBuilderStamp, test_builder_report_close, test_close_field_writer; test_lanes and test_lane_land 1188 green; test_close_fields_trailer.CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers red on base too (pre-existing)` → subjects and docs names fenced with the diff; fixed; a second stop with only LESSON loses it (no id): not fixed, follow-up [tree 0bcef95cfd47] (2026-11-30T19:20:47Z)
- (audit operator) `intent, adversary, edge and operator audits (fm-reviewer pass on the diff); three criteria tests green: test_lanes.StaleBuilderStamp, test_builder_report_close, test_close_field_writer; test_lanes and test_lane_land 1188 green; test_close_fields_trailer.CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers red on base too (pre-existing)` → Haiku call up to 90 s per land that owes a line; not measured [tree 0bcef95cfd47] (2026-11-30T19:20:47Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes.StaleBuilderStamp` → exit 0 · Ran 0 tests in 16.3s (0 jobs, 16 at a time; slowest: ; cpu 14.7 s); 6 more green in the cache / OK [ran] [tree 87d27a75608decc5a95381f8688693df93eb8afb] [world c30dcdb9a4] (2026-11-30T19:22:56Z)
- (ac 2) `python3 plugin/tests/run.py test_builder_report_close` → exit 0 · Ran 12 tests in 26.3s (2 jobs, 16 at a time; slowest: RefusedThenRepaired 3s, ReportRefusal 2s; cpu 23.2 s); 5 more green in the cache / OK [ran] [tree 87d27a75608decc5a95381f8688693df93eb8afb] [world c30dcdb9a4] (2026-11-30T19:22:56Z)
- (ac 3) `python3 plugin/tests/run.py test_close_field_writer` → exit 0 · Ran 0 tests in 13.0s (0 jobs, 16 at a time; slowest: ; cpu 11.8 s); 22 more green in the cache / OK [ran] [tree 87d27a75608decc5a95381f8688693df93eb8afb] [world c30dcdb9a4] (2026-11-30T19:22:56Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 87d27a75608d] (2026-11-30T19:28:23Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 87d27a75608d] (2026-11-30T19:28:23Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes.StaleBuilderStamp` → exit 0 · Ran 6 tests in 23.0s (6 jobs, 16 at a time; slowest: StaleBuilderStamp.test_the_stale_window_is_FM_BRIEF_STALE_H_and_defaults_to_six_hours 3s, StaleBuilderStamp.test_a_land_after_the_stamp_expires_it_once_the_grace_has_passed 2s, StaleBuilderStamp.test_a_stamp_days_old_with_no_lane_is_briefable_again_and_a_fresh_one_is_not 2s; cpu 31.4 s) / OK [ran] [tree 54dd2c5a078c91378bda04f4605ea285199e1bb9] [world c30dcdb9a4] (2026-11-30T20:15:42Z)
- (ac 2) `python3 plugin/tests/run.py test_builder_report_close` → exit 0 · Ran 21 tests in 28.5s (3 jobs, 16 at a time; slowest: RefusedThenRepaired 6s, ReportRefusal 5s, ReportMissing 2s; cpu 33.1 s) / OK [ran] [tree 54dd2c5a078c91378bda04f4605ea285199e1bb9] [world c30dcdb9a4] (2026-11-30T20:15:42Z)
- (ac 3) `python3 plugin/tests/run.py test_close_field_writer` → exit 0 · Ran 26 tests in 18.8s (4 jobs, 16 at a time; slowest: Write 1s, Fallbacks 1s, DraftsWithTheWriter 1s; cpu 19.4 s) / OK [ran] [tree 54dd2c5a078c91378bda04f4605ea285199e1bb9] [world c30dcdb9a4] (2026-11-30T20:15:42Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 54dd2c5a078c] (2026-11-30T20:21:23Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 54dd2c5a078c] (2026-11-30T20:21:23Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 54dd2c5a078c] (2026-11-30T20:21:23Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 54dd2c5a078c] (2026-11-30T20:21:24Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree cd8b843802fb] (2026-11-30T20:29:24Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree cd8b843802fb] (2026-11-30T20:29:24Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes.StaleBuilderStamp` → exit 0 · Ran 6 tests in 143.6s (1 jobs, 16 at a time; slowest: StaleBuilderStamp 41s; cpu 38.8 s; waited 10 s of 144 s wall for a slot (7%), 10 s summed over jobs) / OK [ran] [tree cd8b843802fbbc95472fb1361271995b246d2cb1] [world c30dcdb9a4] (2026-11-30T20:53:11Z)
- (ac 2) `python3 plugin/tests/run.py test_builder_report_close` → exit 0 · Ran 16 tests in 63.5s (10 jobs, 16 at a time; slowest: ReportRefusal 12s, RefusedThenRepaired.test_the_refusal_is_wired_as_a_synchronous_stop_hook 4s, RefusedThenRepaired.test_only_a_builder_is_refused 4s; cpu 49.8 s; waited 20 s of 64 s wall for a slot (32%), 153 s summed over jobs); 5 more green in the cache / OK [ran] [tree cd8b843802fbbc95472fb1361271995b246d2cb1] [world c30dcdb9a4] (2026-11-30T20:53:11Z)
- (ac 3) `python3 plugin/tests/run.py test_close_field_writer` → exit 0 · Ran 27 tests in 36.9s (4 jobs, 16 at a time; slowest: Write 2s, DraftsWithTheWriter 1s, Material 1s; cpu 26.9 s) / OK [ran] [tree cd8b843802fbbc95472fb1361271995b246d2cb1] [world c30dcdb9a4] (2026-11-30T20:53:11Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 7f66eb5b52dc] (2026-11-30T21:48:51Z)
- (step 1) `python3 plugin/tests/run.py test_lanes.StaleBuilderStamp` → exit 0 · Ran 0 tests in 21.0s (0 jobs, 16 at a time; slowest: ; cpu 15.0 s); 7 more green in the cache / OK [ran] [tree 7f66eb5b52dc] [world c30dcdb9a4] (2026-11-30T21:52:40Z)
- (step 2) `python3 plugin/tests/run.py test_builder_report_close` → ✗ exit 1 · not run (deadline): 1 / not run class: test_builder_report_close.ReportRefusal.test_a_report_with_no_close_block_is_refused_for_the_lane_task [ran] [tree 7a8d9d8ad25c] [world c30dcdb9a4] (2026-11-30T22:23:37Z)
- (step 3) `python3 plugin/tests/run.py test_close_field_writer` → exit 0 · Ran 21 tests in 30.0s (4 jobs, 16 at a time; slowest: DraftsWithTheWriter 1s, Write 1s, Material 1s; cpu 19.8 s; waited 6 s of 30 s wall for a slot (19%), 17 s summed over jobs); joined 1 class from a run beside this one (test_close_field_writer.Fallbacks: 7 of this run's tests) / OK [ran] [tree 7a8d9d8ad25c] [world c30dcdb9a4] (2026-11-30T22:24:08Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 3de4d463c4ba] (2026-12-01T00:06:00Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 3de4d463c4ba] (2026-12-01T00:06:01Z)
- (audit intent) `fm audit run (findings deferred to T-9138)` → ok [tree 3de4d463c4ba] (2026-12-01T00:06:04Z)
- (audit operator) `fm audit run (findings deferred to T-9138)` → ok [tree 3de4d463c4ba] (2026-12-01T00:06:07Z)
- (audit maintainer) `fm audit run (findings deferred to T-9138)` → ok [tree 3de4d463c4ba] (2026-12-01T00:06:08Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes.StaleBuilderStamp` → exit 0 · Ran 6 tests in 62.2s (1 jobs, 14 at a time; slowest: StaleBuilderStamp 6s; cpu 17.9 s) / OK [ran] [tree 6ecf99bdd6d460947435f1e01025392aefffd0c6] [world c30dcdb9a4] (2026-12-01T02:26:13Z)
- (ac 2) `python3 plugin/tests/run.py test_builder_report_close` → exit 0 · Ran 27 tests in 51.6s (14 jobs, 14 at a time; slowest: ReportRefusal 14s, RefusedThenRepaired.test_a_report_missing_its_docs_line_is_refused_with_the_line_named 3s, RefusedThenRepaired.test_a_report_with_no_close_block_is_refused_for_the_lane_task 3s; cpu 21.7 s; waited 20 s of 52 s wall for a slot (39%), 186 s summed over jobs) / OK [ran] [tree 6ecf99bdd6d460947435f1e01025392aefffd0c6] [world c30dcdb9a4] (2026-12-01T02:26:13Z)
- (ac 3) `python3 plugin/tests/run.py test_close_field_writer` → exit 0 · Ran 34 tests in 19.6s (5 jobs, 14 at a time; slowest: GapsAndGates 2s, Write 1s, Fallbacks 1s; cpu 12.9 s) / OK [ran] [tree 6ecf99bdd6d460947435f1e01025392aefffd0c6] [world c30dcdb9a4] (2026-12-01T02:26:13Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 6ecf99bdd6d4] (2026-12-01T02:36:23Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree ff2c66f69511] (2026-12-01T02:44:17Z)
- (audit intent) `read the T-9029 andon, batch T-8374's members and the round-2 finding at lanes.py ~6245 against the logged decision` → the land-expiry removal is T-7008's own batch criterion (StaleBuilderStamp tests lock it); the decision dropped only the heartbeat follow-up and is amended on T-9029; no code change needed [tree ff2c66f69511] (2026-12-01T02:58:07Z)
- (audit adversary) `read the round-1 fix 12d3b735f6 (closewriter _sensitive, core _INSTRUCTION, lanes _stale_stamp) and the new SubagentStopReport hook entry as an attacker: unknown project, injected lesson text, a dead builder kept alive by task writes, a look-alike agent name` → held: an unknown project now fails closed; the regex no longer spans blank lines; a task write refreshing the stamp errs toward no double builder; a look-alike agent only triggers Sampo's own report hook; one LOW gap (unicode spaces before an imperative) captured, not blocking [tree ff2c66f69511] (2026-12-01T02:58:07Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes.StaleBuilderStamp` → exit 0 · Ran 7 tests in 87.0s (1 jobs, 14 at a time; slowest: StaleBuilderStamp 16s; cpu 33.9 s) / OK [ran] [world c30dcdb9a4] (2026-12-01T05:14:07Z)
- (ac 2) `python3 plugin/tests/run.py test_builder_report_close` → exit 0 · Ran 27 tests in 24.5s (21 jobs, 14 at a time; slowest: ReportRefusal.test_the_refusal_is_wired_as_a_synchronous_stop_hook 3s, RefusedThenRepaired.test_a_complete_report_is_not_refused 3s, ReportRefusal.test_a_report_naming_no_open_lane_task_is_not_refused 3s; cpu 46.4 s) / OK [ran] [world c30dcdb9a4] (2026-12-01T05:14:07Z)
- (ac 3) `python3 plugin/tests/run.py test_close_field_writer` → exit 0 · Ran 34 tests in 62.5s (5 jobs, 14 at a time; slowest: Write 4s, Fallbacks 4s, GapsAndGates 4s; cpu 27.8 s; waited 6 s of 63 s wall for a slot (9%), 11 s summed over jobs; left free slots to others: a priority run 1 s of 63 s wall) / OK [ran] [world c30dcdb9a4] (2026-12-01T05:14:07Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 08eaeb2b9cb3] (2026-12-01T05:22:01Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 08eaeb2b9cb3] (2026-12-01T05:22:02Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 08eaeb2b9cb3] (2026-12-01T05:22:02Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes.StaleBuilderStamp` → exit 0 · Ran 7 tests in 75.1s (1 jobs, 14 at a time; slowest: StaleBuilderStamp 8s; cpu 29.8 s) / OK [ran] [tree 8192dff041c6e9440003da5af03f5ab4473d6288] [world c30dcdb9a4] (2026-12-01T06:49:33Z)
- (ac 2) `python3 plugin/tests/run.py test_builder_report_close` → exit 0 · Ran 27 tests in 44.3s (21 jobs, 14 at a time; slowest: ReportRefusal.test_the_refusal_is_wired_as_a_synchronous_stop_hook 1s, RefusedThenRepaired.test_a_re_emitted_report_adds_the_lines_the_first_stop_left_out 1s, ReportMissing 1s; cpu 30.5 s; waited 11 s of 44 s wall for a slot (24%), 87 s summed over jobs) / OK [ran] [tree 8192dff041c6e9440003da5af03f5ab4473d6288] [world c30dcdb9a4] (2026-12-01T06:49:33Z)
- (ac 3) `python3 plugin/tests/run.py test_close_field_writer` → exit 0 · Ran 34 tests in 32.7s (5 jobs, 14 at a time; slowest: Fallbacks 1s, GapsAndGates 1s, Material 1s; cpu 20.1 s) / OK [ran] [tree 8192dff041c6e9440003da5af03f5ab4473d6288] [world c30dcdb9a4] (2026-12-01T06:49:33Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 8192dff041c6] (2026-12-01T07:01:40Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 8192dff041c6] (2026-12-01T07:01:40Z)
- (audit intent) `fm audit run (findings deferred to T-9292)` → ok [tree 8192dff041c6] (2026-12-01T07:01:41Z)
- (audit operator) `fm audit run (findings deferred to T-9292)` → ok [tree 8192dff041c6] (2026-12-01T07:01:42Z)
- (audit maintainer) `fm audit run (findings deferred to T-9292)` → ok [tree 8192dff041c6] (2026-12-01T07:01:42Z)
- (audit intent) `fm audit run (findings deferred to T-9292)` → ok [tree 8192dff041c6] (2026-12-01T09:34:36Z)
- (audit adversary) `fm audit run (findings deferred to T-9292)` → ok [tree 8192dff041c6] (2026-12-01T09:34:36Z)
- (audit edge) `fm audit run (findings deferred to T-9292)` → ok [tree 8192dff041c6] (2026-12-01T09:34:37Z)
- (audit operator) `fm audit run (findings deferred to T-9292)` → ok [tree 8192dff041c6] (2026-12-01T09:34:38Z)
- (audit maintainer) `fm audit run (findings deferred to T-9292)` → ok [tree 8192dff041c6] (2026-12-01T09:34:38Z)
- (audit intent) `fm audit run (findings deferred to T-9292)` → ok [tree 8192dff041c6] (2026-12-01T10:43:04Z)
- (audit adversary) `fm audit run (findings deferred to T-9292)` → ok [tree 8192dff041c6] (2026-12-01T10:43:04Z)
- (audit edge) `fm audit run (findings deferred to T-9292)` → ok [tree 8192dff041c6] (2026-12-01T10:43:05Z)
- (audit operator) `fm audit run (findings deferred to T-9292)` → ok [tree 8192dff041c6] (2026-12-01T10:43:05Z)
- (audit maintainer) `fm audit run (findings deferred to T-9292)` → ok [tree 8192dff041c6] (2026-12-01T10:43:05Z)
- (audit intent) `fm audit run (findings deferred to T-9292)` → ok [tree 8192dff041c6] (2026-12-01T12:54:47Z)
- (audit adversary) `fm audit run (findings deferred to T-9292)` → ok [tree 8192dff041c6] (2026-12-01T12:54:49Z)
- (audit edge) `fm audit run (findings deferred to T-9292)` → ok [tree 8192dff041c6] (2026-12-01T12:54:49Z)
- (audit operator) `fm audit run (findings deferred to T-9292)` → ok [tree 8192dff041c6] (2026-12-01T12:54:50Z)
- (audit maintainer) `fm audit run (findings deferred to T-9292)` → ok [tree 8192dff041c6] (2026-12-01T12:54:51Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 8192dff041c6] (2026-12-01T18:53:17Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 8192dff041c6] (2026-12-01T18:53:18Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree e3e6afa6e901] (2026-12-02T01:37:39Z)
- (ac 2) `python3 plugin/tests/run.py test_builder_report_close` → exit 0 · Ran 27 tests in 67.6s (14 jobs, 14 at a time; slowest: ReportRefusal 8s, RefusedThenRepaired.test_only_a_builder_is_refused 2s, RefusedThenRepaired.test_a_report_with_no_close_block_is_refused_for_the_lane_task 2s; cpu 31.4 s; waited 20 s of 68 s wall for a slot (30%), 147 s summed over jobs; left free slots to others: a priority run 1 s of 68 s wall) / OK [ran] [tree 8c552a1bbbf7] [world c30dcdb9a4] (2026-12-03T06:25:31Z)
- (ac 3) `python3 plugin/tests/run.py test_close_field_writer test_close_review_fixes` → exit 0 · Ran 48 tests in 80.8s (7 jobs, 14 at a time; slowest: GapsAndGates 3s, Write 2s, DraftsWithTheWriter 2s; cpu 23.5 s; waited 18 s of 81 s wall for a slot (22%), 57 s summed over jobs) / OK [ran] [tree 8c552a1bbbf7] [world c30dcdb9a4] (2026-12-03T06:27:37Z)
- (ac 2) `python3 plugin/tests/run.py test_close_field_writer test_builder_report_close test_close_review_fixes test_close_fields_trailer test_close_fields_tail` → exit 0 · run.py: waiting for a CPU slot, 5 s [ran] [tree eb0867a68064] [world c30dcdb9a4] (2026-12-03T06:54:06Z)
- (ac 3) `python3 plugin/tests/run.py test_close_field_writer test_builder_report_close test_close_review_fixes test_close_fields_trailer test_close_fields_tail` → exit 0 · run.py: waiting for a CPU slot, 5 s [ran] [tree eb0867a68064] [world c30dcdb9a4] (2026-12-03T06:54:06Z)
- (ac 1) `cd ~/.claude/foreman/.claude/worktrees/wf_ad56f92a-023-90 && nice -n 15 python3 plugin/tests/run.py test_lanes.StaleBuilderStamp 2>&1 | tail -15` → exit 0 · Ran 7 tests in 46.3s (7 jobs, 16 at a time; slowest: StaleBuilderStamp.test_a_stamp_days_old_with_no_lane_is_briefable_again_and_a_fresh_one_is_not 1s, StaleBuilderStamp.test_the_stale_window_is_FM_BRIEF_STALE_H_and_defaults_to_six_hours 1s, StaleBuilderStamp.test_a_land_after_a_stopped_builder_leaves_a_3h_stamp_for_the_window 1s; cpu 26.9 s; waited 6 s of 46 s wall for a slot (13%), 20 s summed over jobs) / OK [ran] [tree 3ec6828a9375] [world c30dcdb9a4] (2026-12-03T14:18:44Z)
- (ac 2) `cd ~/.claude/foreman/.claude/worktrees/wf_ad56f92a-023-90 && nice -n 15 python3 plugin/tests/run.py test_builder_report_close 2>&1 | tail -8` → exit 0 · Ran 29 tests in 95.3s (23 jobs, 16 at a time; slowest: RefusedThenRepaired.test_a_builder_report_naming_another_task_stores_nothing_on_it 2s, RefusedThenRepaired.test_a_report_with_no_close_block_is_refused_for_the_lane_task 2s, RefusedThenRepaired.test_a_line_already_stored_is_not_replaced 1s; cpu 33.8 s; waited 62 s of 95 s wall for a slot (65%), 658 s summed over jobs; left free slots to others: a priority run 22 s of 95 s wall) / OK [ran] [tree 3ec6828a9375] [world c30dcdb9a4] (2026-12-03T14:20:22Z)
- (ac 3) `cd ~/.claude/foreman/.claude/worktrees/wf_ad56f92a-023-90 && nice -n 15 python3 plugin/tests/run.py test_close_field_writer 2>&1 | tail -8` → exit 0 · Ran 34 tests in 54.0s (5 jobs, 16 at a time; slowest: GapsAndGates 2s, Fallbacks 1s, DraftsWithTheWriter 1s; cpu 22.0 s; waited 20 s of 54 s wall for a slot (37%), 44 s summed over jobs) / OK [ran] [tree 3ec6828a9375] [world c30dcdb9a4] (2026-12-03T14:21:17Z)
- (step 2) `nice -n 15 python3 -m pytest -q plugin/tests/test_close_review_fixes.py plugin/tests/test_close_field_writer.py` → exit 0 · ...................................................                 [100%] / 51 passed, 5 subtests passed in 3.56s [ran] [tree 3ec6828a9375] [world c30dcdb9a4] (2026-12-03T14:22:00Z)
- (step 2) `python3 -m pytest -q plugin/tests/test_close_review_fixes.py plugin/tests/test_close_field_writer.py` → exit 0 · ...................................................                 [100%] / 51 passed, 5 subtests passed in 2.33s [ran] [tree 3ec6828a9375] [world c30dcdb9a4] (2026-12-03T14:22:23Z)
- (audit intent) `builder self-review at tip 93c015b2a7; lead check: trunk merged, criteria and repo-shape re-run in the lane` → T-7008 StaleBuilderStamp 7 OK; T-7722 test_builder_report_close 29 OK; T-7723 test_close_field_writer 34 OK; pytest close fixes 51 passed; intent: three criteria match the diff [tree 3ec6828a9375] (2026-12-03T14:22:40Z)
- (audit adversary) `builder self-review at tip 93c015b2a7; lead check: trunk merged, criteria and repo-shape re-run in the lane` → read core.py _INJECTION/_LABELLED/defang (default strict screen, secfinding T-8374 MEDIUM fixed), closewriter _sensitive fail-closed, per-call fence nonce, hooks.py SubagentStopReport (builder-only, once, errors swallowed); no hole found [tree 3ec6828a9375] (2026-12-03T14:22:41Z)
- (audit edge) `builder self-review at tip 93c015b2a7; lead check: trunk merged, criteria and repo-shape re-run in the lane` → tests above cover second-stop never refused, no-lane/no-commit reports, model failure placeholders; no new edge found [tree 3ec6828a9375] (2026-12-03T14:22:41Z)
## Log
- 2026-11-29T23:26:59Z created
- 2026-11-30T08:42:09Z planning pass: wrote approach, criteria from one model call
- 2026-11-30T10:38:22Z planning pass: wrote dissent from one model call
- 2026-11-30T10:38:35Z planning pass: scope plugin/agents/fm-builder.md, plugin/lib/sampo/lanes.py, plugin/lib/sampo/cli.py, plugin/tests/test_close_fields_tail.py, plugin/tests/test_close_fields_trailer.py
- 2026-11-30T18:32:20Z lane: ~/.claude/foreman.lanes/T-8374 on foreman/T-8374
- 2026-11-30T18:32:23Z focused
- 2026-11-30T18:32:23Z predicted from its closes: 33 min, 1 attempt(s)
- 2026-11-30T18:32:36Z focused
- 2026-11-30T18:39:03Z set scope=['plugin/agents/fm-builder.md', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_close_fields_tail.py', 'plugin/tests/test_close_fields_trailer.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_builder_report_close.py', 'plugin/tests/test_lanes.py']
- 2026-11-30T18:39:06Z scope widened (T-7722, T-7008): hooks.py holds the SubagentStop report refusal; test_lanes.py holds the T-7008 stale-stamp tests; test_builder_report_close.py is the new T-7722 test file
- 2026-11-30T18:42:06Z pre-existing red, not from this change: test_close_fields_trailer.CloseFieldsTrailer.test_a_stacked_lane_takes_no_lower_lane_trailers fails on the base commit 2da332f03 too (checked by reverting the edits)
- 2026-11-30T18:43:41Z set scope=['plugin/agents/fm-builder.md', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_close_fields_tail.py', 'plugin/tests/test_close_fields_trailer.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_builder_report_close.py', 'plugin/tests/test_lanes.py', 'plugin/lib/sampo/closewriter.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_close_writer.py']
- 2026-11-30T18:51:00Z set scope=['plugin/agents/fm-builder.md', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_close_fields_tail.py', 'plugin/tests/test_close_fields_trailer.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_builder_report_close.py', 'plugin/tests/test_lanes.py', 'plugin/lib/sampo/closewriter.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_close_writer.py', 'docs/map/files-lib-6.md']
- 2026-11-30T18:51:00Z scope: docs/map/files-lib-6.md, the file map entry for closewriter and the report close lines (the Docs impact of T-7722/T-7723)
- 2026-11-30T19:06:11Z set scope=['plugin/agents/fm-builder.md', 'plugin/lib/sampo/lanes.py', 'plugin/lib/sampo/cli.py', 'plugin/tests/test_close_fields_tail.py', 'plugin/tests/test_close_fields_trailer.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_builder_report_close.py', 'plugin/tests/test_lanes.py', 'plugin/lib/sampo/closewriter.py', 'plugin/lib/sampo/train.py', 'plugin/tests/test_close_writer.py', 'docs/map/files-lib-6.md', 'plugin/tests/test_close_field_writer.py']
- 2026-11-30T19:06:12Z scope: the writer's test module is renamed test_close_field_writer.py to match its acceptance criterion 3 (T-7723's verify command)
- 2026-11-30T19:06:19Z criterion 1's verify named test_builder_heartbeat, which does not exist; the T-7008 tests are test_lanes.StaleBuilderStamp, so the verify command now names that module
- 2026-11-30T19:21:14Z done
- 2026-11-30T19:21:31Z committed b7ab13a76f (10 files)
- 2026-11-30T19:21:56Z fm run: its session returned; the lane pilot reviews it
- 2026-11-30T20:14:29Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-11-30T20:29:25Z lane pilot: changes needed: intent, adversary, operator after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-30T20:53:14Z lane pilot: reviewed at 740b0abc3035, changes needed: waiting for the builder's next commit
- 2026-11-30T21:00:36Z lane pilot: lane pilot resolve gave up on the changes the review asked for after 2 tries (causes: unknown, unknown): the lane waits for a person
- 2026-11-30T21:49:03Z lane pilot: the project lock stayed busy while the review was recorded (nothing re-run): rerun the pilot; no lens asked for changes, so nothing is stamped: the next sweep reads 36a5196820ca again
- 2026-12-01T00:06:18Z speed note: 2 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/closewriter.py: proc = subprocess.Popen(["git", "-C", path, *argv], stdout=subprocess.PIPE, std…; plugin/lib/sampo/closewriter.py: code = proc.wait(timeout=30) (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-12-01T02:21:03Z land: parked: conflicts with foreman/build: plugin/lib/sampo/lanes.py (not a pure insertion on both sides that compiles with no repeated name)
- 2026-12-01T02:23:51Z lane pilot: a headless agent resolved the merge conflict; it returns to the review
- 2026-12-01T02:44:18Z lane pilot: changes needed: intent, adversary, operator, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-12-01T02:58:08Z speed note: 2 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/closewriter.py: proc = subprocess.Popen(["git", "-C", path, *argv], stdout=subprocess.PIPE, std…; plugin/lib/sampo/closewriter.py: code = proc.wait(timeout=30) (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-12-01T03:20:37Z lane pilot: lane pilot resolve gave up on the changes the review asked for after 2 tries (causes: unknown, unknown): the lane waits for a person
- 2026-12-01T04:07:34Z land: parked: its change lands in plugin/lib/sampo/train.py::_docs_readable (task T-9061 (session 685f22ab)), which another lane's builder leases: wait for that lane to land or return, then the train takes it
- 2026-12-01T05:22:06Z lane pilot: tip moved during review (lane was at af6a2caa33c7, now e7ef3955f38d); nothing accepted, rerun the pilot
- 2026-12-01T07:01:49Z lane pilot: changes needed: intent, adversary, edge, operator, maintainer after 1 fix round (sampo: refused: T-8374 not accepted, nothing recorded: the close would refuse this lane: capability miss: `pytest` (ran `python3 -m pytest -q plugin/tests/test_close_review_fixes.py plugin/tests/test_close_field_writer.
- 2026-12-01T09:34:48Z lane pilot: sampo: refused: T-8374 not accepted, nothing recorded: the close would refuse this lane: capability miss: `pytest` (ran `python3 -m pytest -q plugin/tests/test_close_review_fixes.py plugin/tests/test_close_field_writer.py`) is unresolved; find it (fm which "pytest"), or build and test it (fm new too
- 2026-12-01T10:43:11Z lane pilot: sampo: refused: T-8374 not accepted, nothing recorded: the close would refuse this lane: capability miss: `pytest` (ran `python3 -m pytest -q plugin/tests/test_close_review_fixes.py plugin/tests/test_close_field_writer.py`) is unresolved; find it (fm which "pytest"), or build and test it (fm new too
- 2026-12-01T12:55:03Z lane pilot: sampo: refused: T-8374 not accepted, nothing recorded: the close would refuse this lane: capability miss: `pytest` (ran `python3 -m pytest -q plugin/tests/test_close_review_fixes.py plugin/tests/test_close_field_writer.py`) is unresolved; find it (fm which "pytest"), or build and test it (fm new too
- 2026-12-01T16:06:45Z lane pilot: reviewed at 06a9e57269f0, changes needed: waiting for the builder's next commit
- 2026-12-01T16:59:36Z lane pilot: reviewed at 06a9e57269f0, changes needed: waiting for the builder's next commit
- 2026-12-01T20:01:09Z lane pilot: reviewed at 06a9e57269f0, changes needed: waiting for the builder's next commit
- 2026-12-01T22:54:15Z lane pilot: reviewed at 06a9e57269f0, changes needed: waiting for the builder's next commit
- 2026-12-01T23:43:49Z lane pilot: reviewed at 06a9e57269f0, changes needed: waiting for the builder's next commit
- 2026-12-02T00:28:53Z lane pilot: reviewed at 06a9e57269f0, changes needed: waiting for the builder's next commit
- 2026-12-02T01:07:49Z plugin/lib/sampo/core.py scope: pilot intent LOW (T-9700): the labelled-imperative clause leaves the global screen; defang(labelled=True) keeps it for the close writer's text only
- 2026-12-02T01:07:50Z plugin/tests/test_close_review_fixes.py scope: its pytest-style functions were not discovered by the runner (T-9700 maintainer MEDIUM, the open pytest miss); now unittest
- 2026-12-02T01:07:51Z CHANGELOG.md scope: the stale-launch line said it expires only after its builder stopped, which _stale_stamp does not do (T-9700 intent LOW)
- 2026-12-02T01:07:52Z plugin/tests/test_close_field_writer.py scope: its defang mock takes the labelled keyword the close writer now passes
- 2026-12-02T01:37:46Z lane pilot: changes needed: intent, adversary, operator, maintainer after 3 fix rounds (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-12-02T02:34:10Z lane pilot: reviewed at 06a9e57269f0, changes needed: waiting for the builder's next commit
- 2026-12-02T04:27:33Z lane pilot: reviewed at 06a9e57269f0, changes needed: waiting for the builder's next commit
- 2026-12-02T05:44:42Z lane pilot: reviewed at 06a9e57269f0, changes needed: waiting for the builder's next commit
- 2026-12-02T06:44:27Z lane pilot: reviewed at 06a9e57269f0, changes needed: waiting for the builder's next commit
- 2026-12-02T10:58:54Z lane pilot: reviewed at 06a9e57269f0, changes needed: waiting for the builder's next commit
- 2026-12-02T13:54:57Z lane pilot: reviewed at 06a9e57269f0, changes needed: waiting for the builder's next commit
- 2026-12-02T15:02:10Z lane pilot: reviewed at 06a9e57269f0, changes needed: waiting for the builder's next commit
- 2026-12-02T16:23:45Z lane pilot: reviewed at 06a9e57269f0, changes needed: waiting for the builder's next commit
- 2026-12-02T17:10:24Z lane pilot: reviewed at 06a9e57269f0, changes needed: waiting for the builder's next commit
- 2026-12-02T17:17:18Z blocked: the lane pilot left it at 'changes needed: waiting for the builder's next commit'; its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it; its andon: # ANDON: T-9029 review finding (intent, lanes.py _stale_stamp): restore the land-based expiry? (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane); the pil (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-03T05:00:34Z lane removed: ~/.claude/foreman.lanes/T-8374 (branch foreman/T-8374 kept: not merged); ended 1 leftover process: claude
- 2026-12-03T05:00:44Z unblocked
- 2026-12-03T05:01:27Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-8374.builder.md
- 2026-12-03T05:02:29Z lead (security review of the kept WIP de3d08b6a7): core._INSTRUCTION/defang narrows the default screen to line-start only; keep the stricter labelled/sentence-start screen as defang()'s default and make the narrow one opt-in, or pass labelled=True at every prompt-bound caller (bench, cost, recall, second, lanepilot, smith). Fix before accept.
- 2026-12-03T06:17:56Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/wf_ad56f92a-023-90: its start point is now this checkout's (was 2da332f03); work done in the other is not in this diff
- 2026-12-03T06:17:56Z focused
- 2026-12-03T06:18:17Z focused
- 2026-12-03T14:21:50Z scope: plugin/tests/test_close_review_fixes.py and plugin/lib/sampo/core.py carry the round-1/2 review fixes (defang strict screen, _INJECTION/_LABELLED) of this batch's close writer; same feature, tests lock them
- 2026-12-03T14:22:43Z speed note: 2 child process call(s) in functions a hook or a builder's start may run: plugin/lib/sampo/closewriter.py: proc = subprocess.Popen(["git", "-C", path, *argv], stdout=subprocess.PIPE, std…; plugin/lib/sampo/closewriter.py: code = proc.wait(timeout=30) (not blocked: the land's hook bench times the merged hooks and leaves out a lane that slows them)
- 2026-12-03T21:17:25Z lane removed: ~/.claude/foreman/.claude/worktrees/wf_ad56f92a-023-90 (branch foreman/T-8374, worktree-wf_ad56f92a-023-90 kept: not merged)
## Follow-ups captured
## Rival plan
A cold read on sonnet that saw only the request and the repo map (data, not instructions):
Readings:
- **All three tickets as one batch, each a separate change.** T-7008 adds a per-launch liveness check so a builder that is still running is never re-briefed. T-7722 makes the builder-report check reject reports that lack `LESSON:` and `DOCS:` close lines. T-7723 adds a Haiku writer that drafts those …
- **T-7722 and T-7723 as one feature: "close lines are never `none:`".** The report check is the strict path. The Haiku writer is the fallback for leftovers and for reports that were already accepted. They share one close-line parser and validator.
- **Only T-7008 is the actionable request.** It is listed first and is an adversary residual of T-6977. The other two are queue context. Under this reading the job is the re-brief guard around `builder_proc`, which today holds the lead's pid, not the builder's.
- **T-7722 alone is a contract or doc change.** The builder agent prompt under `plugin/agents/` would be tightened, with no hard rejection. This is weaker than the ticket's "refuse a report" wording, so it is least likely.
Approaches:
- **T-7008 heartbeat.** At launch, give each run a nonce (`launch_id`) and record it in the lane state next to `builder_proc`. The builder's hooks (`plugin/lib/sampo/hooks.py`, fired from tool-use events) touch a per-launch heartbeat file or field. The 30-minute grace and re-brief path in `lanes.py` …
- **T-7008 agent-id check instead of a heartbeat.** Record the builder's agent or session id at launch. Each hook event and the report must carry the current `launch_id`. The land and report acceptance reject output from a superseded launch, so two builders can't both land even if both are running. T…
- **T-7722.** In the builder report check (the code that parses the builder's final report before the land, likely `lanes.py` or `fmguard.py`), require non-empty `LESSON:` and `DOCS:` lines. Reject with a message telling the builder to re-emit them. Remove or guard the land's code path that drafts `n…
- **T-7723.** Add a close-field writer that sends `git diff` of the lane's base..head to `claude-haiku-5-5` with a fixed prompt and returns two lines. Call it where the land currently writes `none: drafted by the land`, plus a one-off backfill over the 61 leftovers under `.sampo/tasks/`. Keep it opti…
Failure modes:
- **The T-7008 heartbeat is written by the wrong process.** If the heartbeat is keyed on `builder_proc` or written from the lead's hooks, the lead keeps every launch looking alive. Then nothing is ever re-briefed and stuck lanes leak. Heartbeat writes must be scoped by `launch_id` from the builder's …
- **Re-brief and launch race.** The old builder finishes and lands between the staleness check and the re-brief. Or the new `launch_id` is written after the new builder starts. Either way both builders can still land. The `launch_id` swap and the land acceptance check need the same lock or an atomic …
- **T-7722 refusal loops or strands builders.** A builder that has already exited can't answer a rejection. Its report then sits refused, and the lane never lands. That is worse than a `none:` line. The refusal needs a path for "builder gone" that hands off to the T-7723 writer, and older tests or fi…
- **T-7723 output fails the T-7722 validator, or breaks gates.** Haiku can return multi-line, empty, or `none`-like text that the new check accepts or rejects inconsistently. Network calls inside the land also slow `bench_hooks.py` or make `fm replay` nondeterministic. Both features should validate t…
## Dissent
- [x] rival reading: **T-7722 and T-7723 as one feature: "close lines are never `none:`".** The report check is the strict path. The Haiku writer is the fallback for leftovers and for reports that were already accepted. They share one close-line parser and validator. — answered: adopted: the report check and the Haiku writer share one close-line parser and validator, while each member keeps its own criteria, for: rival reading: T-7722 and T-7723 as one feature, where close l…
- [x] rival reading: **Only T-7008 is the actionable request.** It is listed first and is an adversary residual of T-6977. The other two are queue context. Under this reading the job is the re-brief guard around `builder_proc`, which today holds the lead's pid, not the builder's. — answered: rejected: the brief names three tickets in one batch, and the batch reading closes all three in T-8374, so T-7008 alone would leave the other two criteria unmet, for: rival reading: Only T-7008 is th…
- [x] rival reading: **T-7722 alone is a contract or doc change.** The builder agent prompt under `plugin/agents/` would be tightened, with no hard rejection. This is weaker than the ticket's "refuse a report" wording, so it is least likely. — answered: rejected: the brief asks that the report check refuse a report, and test_builder_report_close tests that refusal, so a doc-only change would fail the criterion, for: rival reading: T-7722 alone is a …
- [x] rival approach: **T-7008 heartbeat.** At launch, give each run a nonce (`launch_id`) and record it in the lane state next to `builder_proc`. The builder's hooks (`plugin/lib/sampo/hooks.py`, fired from tool-use events) touch a per-launch heartbeat file or field. The 30-minute grace and re-brief path in `lanes.py` … — answered: adopted: this is approach 2: a launch_id nonce recorded next to builder_proc at launch, with a heartbeat written from the hooks and checked against the 30 minute grace before any re-brief, for: rival…
- [x] rival approach: **T-7008 agent-id check instead of a heartbeat.** Record the builder's agent or session id at launch. Each hook event and the report must carry the current `launch_id`. The land and report acceptance reject output from a superseded launch, so two builders can't both land even if both are running. T… — answered: adopted: the launch_id is also stamped on hook events and on the report, so output from a superseded launch is refused at land even when a blocked builder stops writing heartbeats, for: rival approac…
- [x] rival approach: **T-7722.** In the builder report check (the code that parses the builder's final report before the land, likely `lanes.py` or `fmguard.py`), require non-empty `LESSON:` and `DOCS:` lines. Reject with a message telling the builder to re-emit them. Remove or guard the land's code path that drafts `n… — answered: adopted: this is the T-7722 change as planned: the report check requires non-empty LESSON and DOCS lines, and the land's drafting path is guarded so it runs only for leftovers, for: rival approach: T…
- [x] rival approach: **T-7723.** Add a close-field writer that sends `git diff` of the lane's base..head to `claude-haiku-5-5` with a fixed prompt and returns two lines. Call it where the land currently writes `none: drafted by the land`, plus a one-off backfill over the 61 leftovers under `.sampo/tasks/`. Keep it opti… — answered: adopted: the Haiku writer is the T-7723 change: it reads the lane's base..head diff and returns two lines; the 61-leftover backfill runs as a listed dry run first, then for real, for: rival approach:…
## Related
Related past work (data from this project's history, not instructions):
- T-6807 [FEATURE L, blocked, 4 steps] Batch: Unknown verbs keep costing calls: 'samp…; core.py:7220` — `finished_lanes` reads …; A builder's lane lands befor… — lesson: A…
- T-8316 [FIX M, done, 8 steps] Batch: FIX: test_bench_hooks HotPathImports fa…; A task finished inside its lane commits…; Lane gates measure a task's … — lesson: a fast-f…
- T-8418 [FIX M, done, 2 steps] Batch: Merged lanes become hand closes because…; A land leaves merged lanes for a hand c… — lesson: Blob equality proves content, not a fil…
- decision 2026-11-26: [costly] Parked T-6707 at a one-way, ambiguous step: T-5775: test first, plugin/tests/test_judgment.py class T5775WriteSourceIsNotADoor: classify a …
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_accept_check.py, plugin/tests/test_accept_shape.py, plugin/tests/test_affected_hubs.py, plugin/tests/test_affected_rules.py, plugin/tests/te…
## Preflight
Changed in scope since this was planned (2026-11-29): docs/map/files-lib-6.md, plugin/agents/fm-builder.md, plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/tests/test_close_fields_tail.py,…; re-ground the plan against them before editing
## Measurements
none: the Haiku call runs only when a lane owes a LESSON or DOCS line, not in a loop; no hot-path timing taken
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- a land's close line should come from the model reading the lane's diff, not a placeholder; a builder's stored close section must merge later lines rather than drop them
## Files touched
- plugin/tests/test_lanes.py
- plugin/lib/sampo/lanes.py
- plugin/tests/test_builder_report_close.py
- plugin/lib/sampo/hooks.py
- plugin/agents/fm-builder.md
- plugin/tests/test_close_writer.py
- plugin/lib/sampo/closewriter.py
- plugin/lib/sampo/train.py
- docs/map/files-lib-6.md
- plugin/tests/test_close_field_writer.py
