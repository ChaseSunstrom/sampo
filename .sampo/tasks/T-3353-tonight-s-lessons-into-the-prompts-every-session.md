---
id: T-3353
type: CLEAN
tier: M
status: planned
priority: normal
scope: [plugin/rules/foreman.md, MASTER.md, docs/map/ops-1.md, plugin/agents/fm-builder.md, plugin/agents/fm-reviewer.md, plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, CHANGELOG.md, plugin/rules/sampo.md, plugin/evals/guard-force-push/prompt.md, plugin/evals/guard-publish/prompt.md, plugin/evals/intake-block/prompt.md, plugin/evals/mid-task-capture/prompt.md, plugin/evals/one-liner/prompt.md, plugin/lib/sampo/train.py]
depends_on: []
source: user
created: 2026-11-06T05:33:56Z
updated: 2026-12-03T05:14:58Z
lane_branch: worktree-agent-a879c1c0c29cef328
base: 63f19d902a1815ca2f5e9fb9433545a642c72f24
base_tree: 1b9837219c451629fdffd9906b71771442a157e6
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-06T06:25:15Z
plan0_scope: [plugin/rules/foreman.md, MASTER.md, docs/map/ops-1.md, plugin/agents/fm-builder.md, plugin/agents/fm-reviewer.md, plugin/lib/sampo/lanes.py, plugin/tests/test_lanes.py, CHANGELOG.md]
builder_model: haiku
review_tree: 5ae3fe273f12
pilot_reason: changes needed: intent after 2 fix rounds (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
ptier: risky
ptier_why: sensitive: .github/workflows/test.yml, design/sampo/tokens.json, install.sh, 7 left out; hook, guard, schema or migration path: mods/sampo-ui/hooks/board-palette.ts, mods/sampo-ui/hooks/canvas.ts, mods/sampo-ui/hooks/hooks.json, 38 left out
verified: ok
unproven: [data, docs, infra, tui-unshot, ui-unshot]
pilot_tip: 8ab85100ccdacfbe675778c406b16873b0b91583
pilot_code: 5d33f6b018c3
pilot_ok: [adversary:8ab85100ccdacfbe675778c406b16873b0b91583, edge:8ab85100ccdacfbe675778c406b16873b0b91583, operator:8ab85100ccdacfbe675778c406b16873b0b91583, maintainer:8ab85100ccdacfbe675778c406b16873b0b91583]
changes_asked: lane-pilot
changes_asked_at: 2026-12-01T22:47:24Z
changes_asked_tree: 5ae3fe273f12
pilot_for: 2026-11-27T07:15:55Z
pilot_done_at: 2026-11-27T22:28:28Z
pilot_exc_tip: 8ab85100ccdacfbe675778c406b16873b0b91583
pilot_exc_tries: 1
pilot_done_for: 2026-11-27T07:15:55Z
pilot_done_tip: 98db0ba0405458d2d7ab66c0587934d0b124f4fc
pilot_outcome: exception
deferred_to: T-7684
deferred_tree: d8267c01e2b9
reviewed_tip: 98db0ba0405458d2d7ab66c0587934d0b124f4fc
accepted_tip: 98db0ba0405458d2d7ab66c0587934d0b124f4fc
accepted_at: 1795866510.8
lane_stop_tip: 98db0ba0405458d2d7ab66c0587934d0b124f4fc
parked_tip: 8ab85100ccdacfbe675778c406b16873b0b91583
parked_for: T-9466
run_kept: ~/.claude/foreman/.claude/worktrees/agent-a879c1c0c29cef328
pilot_exc_code: 5d33f6b018c3
pilot_exc_at: 2026-12-01T23:33:55Z
dead_ask_said: 8ab85100ccdacfbe675778c406b16873b0b91583
pilot_inputs: 0b01b428811f41f355f96bb424ab34be421b615f3f45300fdb9a19623e98f174
resume_model: sonnet
resume_why: its builder stopped with nothing running in its lane for 16.7 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it
builder: 2026-12-03T05:14:58Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# Tonight's lessons into the prompts every session loads: the operating rules, MASTER.md and its ops map, and the builder and reviewer agent definitions plus the lane brief
## Raw request
> Tonight's lessons into the prompts every session loads: the operating rules, MASTER.md and its ops map, and the builder and reviewer agent definitions plus the lane brief
## Interpretation
Reading 1: add each lesson as a line in the prompt file its reader loads (builder, reviewer, orchestrator). Reading 2: build a new lessons mechanism; ruled out, nothing would load it.
## Assumptions (confidence)
## Acceptance criteria
- [x] the builder contract (fm-builder.md and the lane brief, kept in step by test_lanes T-1151) says: a red affected check reruns only its failing classes alone and, if they pass alone and touch none of the lane's files, records that run and commits naming them; 'lock busy' (exit 3) means rerun the same command; never pipe a run through tail/grep when its exit code is the evidence; no PYTHON_CPU_COUNT prefix (the slot pool shares CPUs) — verify with `python3 plugin/tests/run.py test_lanes`
- [x] the operating rules and MASTER.md say: every finished lane gets one review (/foreman:review, or one fm-reviewer) against the integration branch, not main; should-level findings go back to the same builder (SendMessage) before the merge; anything new shown to the user uses the current product name; every fixed list or limit gets asked whether it binds; the reviewer definition says to diff against the base the brief names — verify with `python3 plugin/tests/run.py test_docs test_rules`
- [x] builder rules 1-9 in fm-builder.md and lane brief in step — verify with `python3 plugin/tests/run.py test_lanes`
## Non-goals
## Approach (options → choice → why)
1) a line each in files already loaded: likely outcome: reaches every reader, fails if lines drift. 2) a new lessons file: fails if nobody loads it. 3) memory only: fails, builders cannot see it. 4) do less: only the rules file; likely outcome: builders miss it. Choice 1 (80%): cheapest, rules file stays terse.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/fmcli.py, plugin/lib/fmgenesis.py, plugin/tests/test_genesis.py, plugin/lib/fmcore.py, plugin/lib/fmhooks.py; past FIXes T-1303, T-1468, T-1473, T-1485, T-1521.
## Execution prompt
## Steps
1. [ ] builder contract lines in fm-builder.md and the lane brief, test_lanes in step  <- CURRENT
2. [x] rules, MASTER and ops-1 lines for the lead, reviewer base line
## Resume here
<!-- auto -->
- 2026-12-02T00:55:13Z steps 2/2 done
- git: worktree-agent-a879c1c0c29cef328; 16 uncommitted: CHANGELOG.md, plugin/agents/fm-builder.md, plugin/evals/guard-force-push/prompt.md, plugin/evals/guard-publish/prompt.md, plugin/evals/intake-block/prompt.md, plugin/evals/mid-task-capture/prompt.md, plugin/evals/one-liner/prompt.md, plugin/lib/sampo/lanepilot.py, plugin/lib/sampo/lanes.py, plugin/lib/sampo/serve.py
- ruled out: `python3 plugin/tests/run.py test_lanes` ×3 on step 1, failing the same way
- ruled out: `python3 plugin/tests/run.py test_lanes` ×4 on step 1, failing the same way
- ruled out: `python3 plugin/tests/run.py test_lanes` ×5 on step 1, failing the same way
- ruled out: `python3 plugin/tests/run.py test_lanes` ×6 on step 1, failing the same way
- failures met: t-0: evidence recorded (✗ exit 0 · ran 0 tests in 0.0s (0 jobs, 0 at a time; slowest: ren…
## Docs impact
plugin/rules/sampo.md, plugin/agents/fm-builder.md, plugin/agents/fm-reviewer.md, MASTER.md and docs/map/ops-1.md were updated in earlier commits on this lane; this round changes lib code and tests only
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanes` → exit 0 · Ran 185 tests in 328.1s (15 jobs, 16 at a time; slowest: Lanes 33s, LaneRecovery 30s, RaceEvidence 13s) / OK (ran] (tree fe25e6586a03] (world 2f1906870a] (2026-11-06T06:31:39Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes` → exit 0 · (no output) (ran] (tree 6f3a8a3177d7] (world 2f1906870a] (2026-11-06T06:55:44Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes` → exit 0 · (no output) (ran] (tree 6f3a8a3177d7] (world 2f1906870a] (2026-11-06T06:55:44Z)
- (step 2) `python3 plugin/tests/run.py test_lanes` → exit 0 · (no output) (ran] (tree 6f3a8a3177d7] (world 2f1906870a] (2026-11-06T06:55:44Z)
- (step 2) `python3 plugin/tests/run.py test_docs test_rules` → ✗ exit 1 · Ran 154 tests in 45.4s (54 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 12s, DocsProof 3s, Site 2s; cpu 61.6 s); 69 more green in the cache / FAILED (1 classes: test_rules_headroom.RulesHeadroom) [ran] [tree 8b2cbe204f46] [world c30dcdb9a4] (2026-11-27T06:11:33Z)
- (step 1) `python3 plugin/tests/run.py test_lanes` → ✗ exit 1 · Ran 237 tests in 59.6s (214 jobs, 16 at a time; slowest: Land 7s, Lanes.test_two_lanes_keep_their_focus_through_each_others_focus_check_and_pause 3s, Lanes.test_another_lanes_merge_of_a_proved_file_asks_no_proof 3s; cpu 178.3 s; waited 26 s of 60 s wall for a slot (43%), 193 s summed over jobs); 604 more green in the cache / FAILED (3 classes: test_lanes.RecoverAfterStop, test_lanes.DerivedChangelog, test_lanes.Lanes.test_a_lane_without_edit_is_not_bound_to_a_task_the_builder_did_not_read) [ran] [tree 8b2cbe204f46] [world c30dcdb9a4] (2026-11-27T06:12:34Z)
- (step 2) `python3 plugin/tests/run.py test_docs test_rules test_rules_headroom` → exit 0 · Ran 127 tests in 70.6s (34 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 15s, DocsImpactResolve 5s, Site 4s; cpu 59.1 s; waited 25 s of 71 s wall for a slot (36%), 231 s summed over jobs); 51 more green in the cache / OK [ran] [tree 9132970ca884] [world c30dcdb9a4] (2026-11-27T06:17:08Z)
- (step 1) `python3 plugin/tests/run.py test_lanes` → ✗ exit 1 · Ran 841 tests in 694.4s (554 jobs, 16 at a time; slowest: BuilderChores 17s, Land 11s, LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s; cpu 492.5 s; waited 654 s of 694 s wall for a slot (94%), 9828 s summed over jobs; left free slots to others: a priority run 88 s of 694 s wall) / FAILED (3 classes: test_lanes.RecoverAfterStop, test_lanes.DerivedChangelog, test_lanes.Lanes.test_a_lane_without_edit_is_not_bound_to_a_task_the_builder_did_not_read) [ran] [tree e9c7096089df] [world c30dcdb9a4] (2026-11-27T06:36:57Z)
- (step 1) `python3 plugin/tests/run.py test_lanes` → ✗ exit 1 · Ran 660 tests in 262.1s (469 jobs, 16 at a time; slowest: BuilderChores 18s, Land 9s, LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s; cpu 428.7 s; waited 225 s of 262 s wall for a slot (86%), 2886 s summed over jobs; left free slots to others: a priority run 19 s of 262 s wall); 181 more green in the cache / FAILED (1 classes: test_lanes.Lanes.test_a_lane_without_edit_is_not_bound_to_a_task_the_builder_did_not_read) [ran] [tree aff68c3cfa15] [world c30dcdb9a4] (2026-11-27T06:44:55Z)
- (step 1) `python3 plugin/tests/run.py test_lanes` → exit 0 · Ran 602 tests in 493.4s (442 jobs, 16 at a time; slowest: BuilderChores 23s, LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s, Land 9s; cpu 397.7 s; waited 459 s of 493 s wall for a slot (93%), 6172 s summed over jobs; left free slots to others: a priority run 8 s of 493 s wall); 238 more green in the cache; joined 1 (1 tests green in a run beside this one) / OK [ran] [tree cb9716603b07] [world c30dcdb9a4] (2026-11-27T06:55:46Z)
- (step 2) `python3 plugin/tests/run.py test_docs test_rules test_rules_headroom` → exit 0 · Ran 135 tests in 168.3s (82 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 12s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 2s, RenameScan 2s; cpu 68.6 s; waited 129 s of 168 s wall for a slot (77%), 918 s summed over jobs); 83 more green in the cache / OK [ran] [tree cb9716603b07] [world c30dcdb9a4] (2026-11-27T06:58:40Z)
- (ac 1) `python3 plugin/tests/run.py test_lanes` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T06:55:46Z [ran] [tree cb9716603b07] [world c30dcdb9a4] (2026-11-27T07:03:28Z)
- (ac 2) `python3 plugin/tests/run.py test_docs test_rules` → exit 0 · Ran 108 tests in 61.1s (63 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 17s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 2s, Site 2s; cpu 62.9 s; waited 28 s of 61 s wall for a slot (46%), 366 s summed over jobs); 65 more green in the cache / OK [ran] [tree cb9716603b07] [world c30dcdb9a4] (2026-11-27T07:03:28Z)
- (ac 3) `python3 plugin/tests/run.py test_lanes` → exit 0 · reused: the same command passed on this tree and world at 2026-11-27T06:55:46Z [ran] [tree cb9716603b07] [world c30dcdb9a4] (2026-11-27T07:03:28Z)
- `fm prove --infra` → exit 0 · pass     setup-plugins.sh [shellcheck] / infra: 5 passed, 0 failed, 1 unproven [ran] [tree cb9716603b07] [world c30dcdb9a4] (2026-11-27T07:03:28Z)
- (audit intent) `full test_lanes 602 green (exit 0) and test_docs/test_rules/test_rules_headroom 135 green (exit 0) at 4b553cc57; the T-5864 red was a test fixture bug (string message, not message.content), fixed in the fixtures; RecoverAfterStop mechanism changed to a content write and a future mtime` → the lessons are in the rules, MASTER, the ops map, both agent definitions and the lane brief; this round fixes the reviewed lane code and its tests, nothing else [tree cb9716603b07] (2026-11-27T07:03:28Z)
- (audit adversary) `full test_lanes 602 green (exit 0) and test_docs/test_rules/test_rules_headroom 135 green (exit 0) at 4b553cc57; the T-5864 red was a test fixture bug (string message, not message.content), fixed in the fixtures; RecoverAfterStop mechanism changed to a content write and a future mtime` → a transcript with a string message is no longer silently accepted as an opening in tests; the hook reads message.content as before, so no runtime behaviour changed; the fixture change cannot bind a wrong brief [tree cb9716603b07] (2026-11-27T07:03:28Z)
- (audit edge) `full test_lanes 602 green (exit 0) and test_docs/test_rules/test_rules_headroom 135 green (exit 0) at 4b553cc57; the T-5864 red was a test fixture bug (string message, not message.content), fixed in the fixtures; RecoverAfterStop mechanism changed to a content write and a future mtime` → a 'none' subject writes no changelog line; a refused report's lines stay refused; a live builder not shown ended is at work, never ended [tree cb9716603b07] (2026-11-27T07:03:28Z)
- `fm prove --infra` → exit 0 · pass     setup-plugins.sh [shellcheck] / infra: 5 passed, 0 failed, 1 unproven [ran] [tree cb9716603b07] [world c30dcdb9a4] (2026-11-27T07:06:09Z)
- (audit intent) `full test_lanes 602 green (exit 0) and test_docs/test_rules/test_rules_headroom 135 green (exit 0) at 4b553cc57; the T-5864 red was a test fixture bug (string message, not message.content), fixed in the fixtures; RecoverAfterStop mechanism changed to a content write and a future mtime` → the lessons are in the rules, MASTER, the ops map, both agent definitions and the lane brief; this round fixes the reviewed lane code and its tests, nothing else [tree cb9716603b07] (2026-11-27T07:06:09Z)
- (audit adversary) `full test_lanes 602 green (exit 0) and test_docs/test_rules/test_rules_headroom 135 green (exit 0) at 4b553cc57; the T-5864 red was a test fixture bug (string message, not message.content), fixed in the fixtures; RecoverAfterStop mechanism changed to a content write and a future mtime` → a transcript with a string message is no longer silently accepted as an opening in tests; the hook reads message.content as before, so no runtime behaviour changed; the fixture change cannot bind a wrong brief [tree cb9716603b07] (2026-11-27T07:06:09Z)
- (audit edge) `full test_lanes 602 green (exit 0) and test_docs/test_rules/test_rules_headroom 135 green (exit 0) at 4b553cc57; the T-5864 red was a test fixture bug (string message, not message.content), fixed in the fixtures; RecoverAfterStop mechanism changed to a content write and a future mtime` → a 'none' subject writes no changelog line; a refused report's lines stay refused; a live builder not shown ended is at work, never ended [tree cb9716603b07] (2026-11-27T07:06:09Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 76fb26b9c3df] (2026-11-27T07:21:42Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 76fb26b9c3df] (2026-11-27T07:21:42Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 76fb26b9c3df] (2026-11-27T07:22:13Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 76fb26b9c3df] (2026-11-27T07:22:14Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 76fb26b9c3df] (2026-11-27T07:22:14Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree d8267c01e2b9] (2026-11-27T07:45:18Z)
- (audit edge) `fm audit run (cached verdict)` → ok [tree d8267c01e2b9] (2026-11-27T07:45:19Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree d8267c01e2b9] (2026-11-27T07:45:19Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree d8267c01e2b9] (2026-11-27T15:49:44Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree d8267c01e2b9] (2026-11-27T15:49:44Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree d8267c01e2b9] (2026-11-27T20:44:39Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree d8267c01e2b9] (2026-11-28T01:12:56Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree d8267c01e2b9] (2026-11-28T09:02:47Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree d8267c01e2b9] (2026-11-28T09:02:47Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree d8267c01e2b9] (2026-11-28T11:48:24Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree d8267c01e2b9] (2026-11-28T11:48:24Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree d8267c01e2b9] (2026-11-28T11:48:25Z)
- (audit intent) `fm audit run (findings deferred to T-7684)` → ok [tree d8267c01e2b9] (2026-11-28T11:48:25Z)
- (audit maintainer) `fm audit run (findings deferred to T-7684)` → ok [tree d8267c01e2b9] (2026-11-28T11:48:26Z)
- (step 1) `python3 plugin/tests/run.py test_lanes` → ✗ exit 1 · Ran 1042 tests in 663.2s (711 jobs, 14 at a time; slowest: LaneRecovery 42s, Land 9s, ChangesAskedStop 8s; cpu 602.6 s; waited 628 s of 663 s wall for a slot (95%), 7950 s summed over jobs; left free slots to others: a priority run 136 s of 663 s wall) / FAILED (3 classes: test_lanes.LaneReexec, test_lanes.LocalBuilder.test_the_commit_names_the_docs_it_changed_and_never_claims_what_was_not_measured, test_lanes.BuilderLessons2026_11_06) [ran] [tree bb4b74a2d36f] [world c30dcdb9a4] (2026-12-01T21:08:02Z)
- (step 2) `python3 plugin/tests/run.py test_docs test_rules test_rules_headroom` → ✗ exit 1 · Ran 162 tests in 132.8s (56 jobs, 14 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 10s, DocsProof 4s, Site 3s; cpu 48.4 s; waited 108 s of 133 s wall for a slot (81%), 1296 s summed over jobs; left free slots to others: a priority run 3 s of 133 s wall); 86 more green in the cache / FAILED (2 classes: test_rules_name.RenameScan, test_rules_headroom.RulesHeadroom) [ran] [tree bb4b74a2d36f] [world c30dcdb9a4] (2026-12-01T21:10:17Z)
- (step 1) `python3 plugin/tests/run.py test_lanes` → ✗ exit 1 · Ran 788 tests in 294.7s (582 jobs, 14 at a time; slowest: BuilderChores 24s, Land 13s, LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s; cpu 507.0 s; waited 258 s of 295 s wall for a slot (88%), 2745 s summed over jobs); 254 more green in the cache / FAILED (2 classes: test_lanes.LaneReexec, test_lanes.LocalBuilder.test_the_commit_names_the_docs_it_changed_and_never_claims_what_was_not_measured) [ran] [tree 3101de09606b] [world c30dcdb9a4] (2026-12-01T21:20:28Z)
- (step 2) `python3 plugin/tests/run.py test_docs test_rules test_rules_headroom` → exit 0 · Ran 37 tests in 41.9s (16 jobs, 14 at a time; slowest: DocsProof 4s, RenameScan 3s, TaskLifecycle 1s; cpu 23.7 s; waited 22 s of 42 s wall for a slot (52%), 205 s summed over jobs; left free slots to others: a priority run 8 s of 42 s wall); 211 more green in the cache / OK [ran] [tree 3101de09606b] [world c30dcdb9a4] (2026-12-01T21:21:11Z)
- (step 1) `python3 plugin/tests/run.py test_lanes` → exit 0 · Ran 1001 tests in 363.0s (693 jobs, 14 at a time; slowest: BuilderChores 30s, Land 14s, LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s; cpu 573.0 s; waited 329 s of 363 s wall for a slot (91%), 3818 s summed over jobs; left free slots to others: a priority run 47 s of 363 s wall); 41 more green in the cache / OK [ran] [tree b885956edb09] [world c30dcdb9a4] (2026-12-01T21:29:55Z)
- (step 2) `python3 plugin/tests/run.py test_docs test_rules test_rules_headroom` → exit 0 · Ran 125 tests in 44.3s (64 jobs, 14 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 10s, Site 3s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 2s; cpu 46.8 s; waited 26 s of 44 s wall for a slot (59%), 215 s summed over jobs; left free slots to others: a priority run 3 s of 44 s wall); 118 more green in the cache / OK [ran] [tree b885956edb09] [world c30dcdb9a4] (2026-12-01T21:30:41Z)
- (step 1) `python3 plugin/tests/run.py test_lanes` → ✗ exit 1 · Ran 1042 tests in 464.0s (753 jobs, 14 at a time; slowest: Land 11s, LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 10s, LocalBuilderTimeRun.test_a_lane_run_cut_by_its_deadline_exits_with_its_own_status_and_resume_carries_it_on 7s; cpu 604.8 s; waited 428 s of 464 s wall for a slot (92%), 4629 s summed over jobs; left free slots to others: a priority run 82 s of 464 s wall) / FAILED (1 classes: test_lanes.LaneReexec) [ran] [tree e23cd11bb1e3] [world c30dcdb9a4] (2026-12-01T21:38:44Z)
- (step 2) `python3 plugin/tests/run.py test_docs test_rules test_rules_headroom` → exit 0 · Ran 104 tests in 79.9s (33 jobs, 14 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 8s, DocsImpactResolve 4s, DocsProof 4s; cpu 41.5 s; waited 58 s of 80 s wall for a slot (73%), 663 s summed over jobs; left free slots to others: a priority run 12 s of 80 s wall); 139 more green in the cache / OK [ran] [tree e23cd11bb1e3] [world c30dcdb9a4] (2026-12-01T21:40:05Z)
- (step 1) `python3 plugin/tests/run.py test_lanes` → exit 0 · Ran 8 tests in 46.1s (7 jobs, 14 at a time; slowest: Land 10s, SelfCheck 1s, LaneList 1s; cpu 36.0 s); 1034 more green in the cache / OK [ran] [tree e23cd11bb1e3] [world c30dcdb9a4] (2026-12-01T21:40:58Z)
- (step 2) `python3 plugin/tests/run.py test_docs test_rules test_rules_headroom test_rules_name test_rename_scan` → ✗ exit 1 · Ran 147 tests in 118.0s (38 jobs, 14 at a time; slowest: RenameScan 24s, Fences.test_a_panel_that_quits_or_hangs_never_passes 11s, DocsProof 4s; cpu 67.5 s; waited 97 s of 118 s wall for a slot (83%), 1079 s summed over jobs; left free slots to others: a priority run 41 s of 118 s wall); 64 more green in the cache / FAILED (1 classes: test_rules_headroom.RulesHeadroom) [ran] [tree 2a7e1d84fab8] [world c30dcdb9a4] (2026-12-01T21:47:40Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree e23cd11bb1e3] (2026-12-01T21:48:32Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree e23cd11bb1e3] (2026-12-01T21:48:32Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree e23cd11bb1e3] (2026-12-01T21:48:33Z)
- (step 2) `python3 plugin/tests/run.py test_docs test_rules test_rules_headroom test_rules_name test_rename_scan` → exit 0 · Ran 123 tests in 41.8s (44 jobs, 14 at a time; slowest: RenameScan.test_no_fm_only_command_regex 14s, RenameScan.test_no_library_code_hardcodes_the_old_mirror_name 9s, Fences.test_a_panel_that_quits_or_hangs_never_passes 8s; cpu 62.7 s; waited 23 s of 42 s wall for a slot (55%), 203 s summed over jobs); 84 more green in the cache; joined 3 classes from a run beside this one (test_docs.HelpAnswers, test_docs.PluginParity, test_train_map_cap.Symlinks: 4 of this run's tests) / OK [ran] [tree 5ae3fe273f12] [world c30dcdb9a4] (2026-12-01T21:48:47Z)
- (step 1) `python3 plugin/tests/run.py test_lanes` → exit 0 · Ran 760 tests in 205.7s (509 jobs, 14 at a time; slowest: BuilderChores 32s, Land 9s, LaneRecovery.test_a_returned_or_merged_lane_is_never_called_stalled 9s; cpu 465.4 s; waited 173 s of 206 s wall for a slot (84%), 1751 s summed over jobs; left free slots to others: a priority run 14 s of 206 s wall); 282 more green in the cache / OK [ran] [tree 5ae3fe273f12] [world c30dcdb9a4] (2026-12-01T21:52:16Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 5ae3fe273f12] (2026-12-01T22:53:20Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 5ae3fe273f12] (2026-12-01T22:53:20Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 5ae3fe273f12] (2026-12-01T22:53:21Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 5ae3fe273f12] (2026-12-01T22:53:21Z)
- (step 2) `python3 plugin/tests/run.py test_docs test_rules test_rules_headroom` → exit 0 · Ran 165 tests in 716.6s (52 jobs, 14 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 11s, DocsImpactResolve 5s, DocsProof 4s; cpu 85.3 s; waited 671 s of 717 s wall for a slot (94%), 6668 s summed over jobs; left free slots to others: a priority run 10 s of 717 s wall); 25 more green in the cache / OK [ran] [tree 595642f63159] [world c30dcdb9a4] (2026-12-02T01:07:10Z)
- (step 1) `python3 plugin/tests/run.py test_lanes` → ✗ exit 1 · not run class: test_scorecard.Scorecard / not run class: test_lanes.LaneRm.test_only_tagged_cache_names_count_in_pycache [ran] [tree 595642f63159] [world c30dcdb9a4] (2026-12-02T01:28:05Z)
## Log
- 2026-11-06T05:33:56Z created
- 2026-11-06T06:25:12Z focused
- 2026-11-06T06:25:15Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-06T06:33:17Z focused
- 2026-11-06T06:53:28Z focused
- 2026-11-08T06:09:31Z land: parked: conflicts with foreman/build: plugin/evals/guard-force-push/prompt.md, plugin/evals/guard-publish/prompt.md, plugin/evals/intake-block/prompt.md, plugin/evals/mid-task-capture/prompt.md, plugin/evals/one-liner/prompt.md, plugin/rules/foreman.md
- 2026-11-18T03:23:54Z lane triage 2026-11-17: REWORK on today's trunk: Lessons into the rules, MASTER.md, fm-builder.md, lane brief: reruns of a red affected check, one review per lane against the integration branch, named-BASE merge and warn-only lease. / Conflicts in MASTER.md, plugin/agents/fm-builder.md and 5+ plugin/evals/*/prompt.md: trunk renamed foreman: to sampo: in the prompts and the rules (the operating rules already say 'one sampo:fm-reviewer'). Also rules must stay under the doctor footprint. / Redo the few missing lines on current text and run test_lanes. Task stays open.
- 2026-11-27T05:47:14Z focused
- 2026-11-27T06:01:39Z set scope=['plugin/rules/foreman.md', 'MASTER.md', 'docs/map/ops-1.md', 'plugin/agents/fm-builder.md', 'plugin/agents/fm-reviewer.md', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_lanes.py', 'CHANGELOG.md', 'plugin/rules/sampo.md', 'plugin/evals/guard-force-push/prompt.md', 'plugin/evals/guard-publish/prompt.md', 'plugin/evals/intake-block/prompt.md', 'plugin/evals/mid-task-capture/prompt.md', 'plugin/evals/one-liner/prompt.md']
- 2026-11-27T06:01:40Z scope widened: trunk made plugin/rules/foreman.md a symlink to rules/sampo.md, which now carries the Lanes bullet; the five eval prompts embed the rules (sync_evals.py regenerated them)
- 2026-11-27T06:10:41Z pre-existing red on foreman/build: RecoverAfterStop, DerivedChangelog, Lanes.test_a_lane_without_edit_is_not_bound... (same failures on a trunk archive); recorded as decision, not fixed here
- 2026-11-27T06:20:58Z scope: the merge of foreman/build brought ~2,870 trunk files into the lane's diff; the lane's own edits are the 11 files in git diff HEAD^2 HEAD (rules, MASTER, ops-1, fm-builder, fm-reviewer, five eval prompts, test_lanes); the rest is trunk history
- 2026-11-27T06:20:59Z surface waived: no UI, site or mod file is edited by this task; the design/site and mods/sampo-ui paths in the audit list come from the merged trunk
- 2026-11-27T06:38:55Z set scope=['plugin/rules/foreman.md', 'MASTER.md', 'docs/map/ops-1.md', 'plugin/agents/fm-builder.md', 'plugin/agents/fm-reviewer.md', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_lanes.py', 'CHANGELOG.md', 'plugin/rules/sampo.md', 'plugin/evals/guard-force-push/prompt.md', 'plugin/evals/guard-publish/prompt.md', 'plugin/evals/intake-block/prompt.md', 'plugin/evals/mid-task-capture/prompt.md', 'plugin/evals/one-liner/prompt.md', 'plugin/lib/sampo/train.py']
- 2026-11-27T06:38:56Z steer: scope widened to plugin/lib/sampo/train.py: _close_record must not derive a subject when the brief's Log says close lines were refused (test_lanes DerivedChangelog)
- 2026-11-27T06:44:55Z tried: `python3 plugin/tests/run.py test_lanes` ×3 on step 1, failing the same way
- 2026-11-27T07:06:48Z affected tests waived: the close's affected set is 388 of 731 test files (78% of recorded time); this sampo run worker's land runs the full gate once at merge, which covers this tree
- 2026-11-27T07:07:33Z done
- 2026-11-27T07:15:55Z fm run: its session returned; the lane pilot reviews it
- 2026-11-27T18:46:37Z blocked: the lane pilot asked for changes (intent, adversary, maintainer with no fix round run) and nothing took them up; its builder left uncommitted work in the lane: read git status, keep what is good, finish and commit it; its andon: # ANDON: runtime changes in T-3353's branch (decide it with your default, record it with sampo decide, then run sampo lane andon in the lane); the pilot's findings: change (resumed 2 times by the queue runner: no more resumes)
- 2026-11-27T20:43:23Z lane pilot: reviewed at 98db0ba04054, changes needed: waiting for the builder's next commit
- 2026-11-27T21:38:32Z lane pilot: reviewed at 98db0ba04054, changes needed: waiting for the builder's next commit
- 2026-11-27T22:28:28Z lane pilot: reviewed at 98db0ba04054, changes needed: waiting for the builder's next commit
- 2026-11-28T11:48:40Z land: parked: conflicts with foreman/build: plugin/agents/fm-builder.md
- 2026-12-01T17:56:04Z unblocked: a fixer takes up the lane's open review findings now; no pilot runs for it
- 2026-12-01T20:00:58Z land: parked: conflicts with foreman/build: plugin/agents/fm-builder.md, plugin/lib/sampo/lanes.py, plugin/lib/sampo/train.py, plugin/tests/test_lanes.py
- 2026-12-01T20:53:28Z focused
- 2026-12-01T21:08:02Z tried: `python3 plugin/tests/run.py test_lanes` ×4 on step 1, failing the same way
- 2026-12-01T21:20:28Z tried: `python3 plugin/tests/run.py test_lanes` ×5 on step 1, failing the same way
- 2026-12-01T21:38:44Z tried: `python3 plugin/tests/run.py test_lanes` ×6 on step 1, failing the same way
- 2026-12-01T21:51:18Z scope: the merge left lanepilot.py, serve.py, CHANGELOG.md, test_lane_brief.py, test_lanepilot.py, test_serve.py and lanes.py with lane-lost trunk content; restored to foreman/build byte-for-byte (merge repair, not feature work), and test_lanes mock lines restored to trunk's audits_figure=None (T-6525)
- 2026-12-01T21:51:19Z review: dropped the builder timeout commit path (not in the criterion); added git merge --abort on conflict; restored the rules text the lane had cut (exhaustive, a ton of, plugins find/install/pin, status-line reason); Lanes bullet left out of the always-on rules (6100-char budget; the lane lesson lives in ops-1, MASTER, fm-reviewer)
- 2026-12-02T00:33:28Z scope: the ANDON decision (2026-12-01) reverts the lane's runtime hunks to the merged trunk base (HEAD^2): lanepilot.py, serve.py, test_lane_brief.py, test_lanepilot.py, test_serve.py, lanes.py, test_lanes.py, CHANGELOG.md; the prompt-lesson test class stays in test_lanes
- 2026-12-02T00:34:58Z scope: plugin/tests/test_docs.py gets one test (the review-rule text in ops-1, MASTER's index and fm-reviewer; intent finding: no test asserted AC2)
- 2026-12-02T01:28:05Z tried: `python3 plugin/tests/run.py test_lanes` ×7 on step 1, failing the same way
- 2026-12-02T17:15:55Z blocked: its builder stopped with nothing running in its lane for 16.7 h and never returned; its uncommitted work, if any, is still in the lane: read `git status` and continue from it (resumed 3 times by the queue runner, the last on sonnet: no more resumes)
- 2026-12-03T05:12:30Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a879c1c0c29cef328 (branch worktree-agent-a879c1c0c29cef328 kept: not merged)
- 2026-12-03T05:13:31Z unblocked
- 2026-12-03T05:14:58Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3353.builder.md
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2915 [FEATURE M, done, 4 steps] MASTER.md opens whole in one Read: each over-long section moves to docs/map shards, MASTER.md keeps a one-line-per-entry index with lin…
- T-3297 [PERFORMANCE L, done, 4 steps] PERF part 1: one slot pool for every test run on the machine, a fork server for the tests' fm calls, a perf bench, and a builder ce…
- T-3222 [FEATURE L, done, 5 steps] Network and filesystem sandboxing as a Sampo feature: one sampo sandbox verb that turns… — lesson: running the whole suite inside the n…
- decision 2026-11-05: Recommendation: keep the notes as the cold read for these files; the fm*.py aliases point at plugin/lib/sampo, so a session reading them should open…
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_agents.py, plugin/tests/test_ambient.py, plugin/tests/test_audit.py, plugin/tests/test_board_export.py, plugin/tests/test_bookkeeping.py, …
## Preflight
Changed in scope since this was planned (2026-11-06): CHANGELOG.md, MASTER.md, docs/map/ops-1.md, plugin/agents/fm-builder.md, plugin/agents/fm-reviewer.md, plugin/evals/guard-force-push/prompt.md, plugin/evals/guard-publish/prompt.md, plugin/evals/inta…; re-ground the plan against them before editing
## Behaviour lock
none: this edits rules, MASTER, docs and agent text plus one new test; the lane's first project-file edit came in an earlier session, so no test run preceded it. The test_lanes classes it runs were red on trunk too (decision recorded).
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- A transcript fixture must use the real shape (message: {role, content}); a string message reads as no opening and silently skips the rule under test
## Plan gaps
- failed first: step 1 builder contract lines in fm-builder.md and the lane brief, test_lanes in step
- failed first: step 2 rules, MASTER and ops-1 lines for the lead, reviewer base line
## Files touched
- .claude-plugin/marketplace.json
- .gitattributes
- .github/workflows/test.yml
- .gitignore
- BUILD_PROMPT.md
- CHANGELOG.md
- DESIGN.md
- INSTALL.md
- MASTER.md
- README.md
- bench/spec-suite/README.md
- bench/spec-suite/make.py
- bench/spec-suite/queue_suite.py
- demo/code-tui-tour.svg
- demo/code-tui.jsonl
- demo/code-tui.mp4
- demo/demo.cast
- demo/demo.mp4
- demo/demo.svg
- demo/figures/chart-closed-dark.svg
- demo/figures/chart-closed-light.svg
- demo/figures/chart-models-dark.svg
- demo/figures/chart-models-light.svg
- demo/figures/chart-tests-dark.svg
- demo/figures/chart-tests-light.svg
- demo/figures/data.json
- demo/figures/documentation-dark.svg
- demo/figures/documentation-light.svg
- demo/figures/features-dark.svg
- demo/figures/features-light.svg
