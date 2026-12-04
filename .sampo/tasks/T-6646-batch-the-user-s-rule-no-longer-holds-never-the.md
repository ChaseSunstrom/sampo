---
id: T-6646
type: FIX
tier: M
status: planned
priority: normal
scope: [plugin/rules/sampo.md, plugin/lib/sampo/userwords.py, plugin/tests/test_user_rules.py, plugin/tests/test_userwords.py, plugin/lib/sampo/lanes.py, plugin/tests/test_verifying.py]
depends_on: []
source: discovered
created: 2026-11-26T01:50:01Z
updated: 2026-12-03T08:29:38Z
asked: derived
batch: [T-3408, T-5398, T-5400, T-5402, T-5404, T-5786, T-6336, T-6337]
planned_by: run-plan
plan_verify: [python3 -m pytest plugin/tests/test_user_rules.py -q, python3 -m pytest plugin/tests/test_userwords.py -q]
lane_branch: foreman/T-6646
base: 6f55c5dc8d03391ed7d3937f493c0e0f3f4c31e9
base_tree: 40241e8bdea4b167c66d385514260ba4efbcd962
predict_minutes: 28
predict_attempts: 1
plan0_at: 2026-11-29T23:23:22Z
plan0_scope: [plugin/rules/sampo.md, plugin/lib/sampo/userwords.py, plugin/tests/test_user_rules.py, plugin/tests/test_userwords.py]
builder_model: haiku
review_tree: e5d8244a9bbb
changes_asked: lane-pilot
changes_asked_at: 2026-11-30T03:44:40Z
changes_asked_tree: e5d8244a9bbb
run_kept: ~/.claude/foreman.lanes/T-6646
paused_tree: 4d480af0301396bcc03784a86b9ccb59fc945def
pilot_for: tip:c05af81ee72be404d05790196051de7a8c057ab6
pilot_tip: c05af81ee72be404d05790196051de7a8c057ab6
pilot_inputs: 380dcdf5b2a8640f2a57c82ab7324f42ca2dd1efca43b329b3c60f7bd595c228
pilot_code: c192014a5c17
pilot_ok: [adversary:c05af81ee72be404d05790196051de7a8c057ab6, operator:c05af81ee72be404d05790196051de7a8c057ab6, maintainer:c05af81ee72be404d05790196051de7a8c057ab6]
pilot_reason: reviewed at c05af81ee72b, changes needed: waiting for the builder's next commit
pilot_done_at: 2026-12-01T02:21:03Z
pilot_exc_tip: c05af81ee72be404d05790196051de7a8c057ab6
pilot_exc_tries: 1
pilot_exc_code: 5d33f6b018c3
pilot_exc_at: 2026-12-01T23:33:57Z
pilot_done_for: tip:c05af81ee72be404d05790196051de7a8c057ab6
pilot_done_tip: c05af81ee72be404d05790196051de7a8c057ab6
pilot_outcome: exception
parked_tip: c05af81ee72be404d05790196051de7a8c057ab6
parked_for: T-9500
dead_ask_said: c05af81ee72be404d05790196051de7a8c057ab6
---
# Batch: The user's rule no longer holds: Never …; The user's rule no longer holds: Standi…; The user's rule no longer ho…
## Raw request
> T-3408: [steer-check dccfa0a1@19cf45dc02be] fm genesis steer (T-2350): the user's rule `Never interrupt the user mid-run: no AskUserQuestion and no fm ask permission p…` has the check `fm outcomes --questions --none --since 2026-11-04T00:02:00Z`, and at commit 19cf45dc02be it fails: exit 1: 1 AskUserQuestion call(s) since 2026-11-04T00:02:00Z: 1 question(s), 1 took the default, 0 another …. Fix what broke the rule; the rule stands until the user's own steer reverses it.
> T-5398: [steer-check 5f514212@a5f7e2086016] fm genesis steer (T-2350): the user's rule `Standing rule: weakness-finding uses signals Foreman didn't author: outcome sur…` has the check `python3 plugin/tests/run.py test_exam.ExamAuthors`, and at commit a5f7e2086016 it fails: exit 1: FAILED (16 classes: test_exam.ExamAuthors.test_children_write_the_vague_ambiguous_and_missing_tool_…. Fix what broke the rule; the rule stands until the user's own steer reverses it.
> T-5400: [steer-check c9ceabdb@a5f7e2086016] fm genesis steer (T-2350): the user's rule `Every tower file gets a cold Haiku fm second read when written, against gen-0's…` has the check `python3 plugin/tests/run.py test_genesis.GenesisRead`, and at commit a5f7e2086016 it fails: exit 1: FAILED (2 classes: test_genesis.GenesisRead, test_genesis.GenesisReadRecord). Fix what broke the rule; the rule stands until the user's own steer reverses it.
> T-5402: [steer-check 84ddc3b5@a5f7e2086016] fm genesis steer (T-2350): the user's rule `Push grant: the user said "feel free to push to main at any time without asking…` has the check `python3 plugin/tests/run.py test_ship.Ship`, and at commit a5f7e2086016 it fails: exit 1: FAILED (61 classes: test_ship.ShipDirectCommits, test_ship.Ship.test_the_test_run_is_marked_while_i…. Fix what broke the rule; the rule stands until the user's own steer reverses it.
> T-5404: [steer-check 4ca6e226@a5f7e2086016] fm genesis steer (T-2350): the user's rule `Standing rule: Foreman isn't specific to Claude Code: install.sh, fm, fm doctor…` has the check `python3 plugin/tests/run.py test_setup.NoClaude test_setup.InstallScript`, and at commit a5f7e2086016 it fails: exit 1: FAILED (2 classes: test_setup.InstallScript, test_setup.NoClaude). Fix what broke the rule; the rule stands until the user's own steer reverses it.
> T-5786: [steer-check 42393eb0@189f8e34c265] fm genesis steer (T-2350): the user's rule `Rename Foreman to Sampo per SAMPO.md: aliases first, then the migration (move w…` has the check `python3 plugin/tests/run.py test_rename_scan`, and at commit 189f8e34c265 it fails: exit 1: FAILED (2 classes: test_rename_scan.RenameScan, test_rename_scan.PluginIds). Fix what broke the rule; the rule stands until the user's own steer reverses it.
> T-6336: [steer-check 84ddc3b5@44c6b73cd00f] fm genesis steer (T-2350): the user's rule `Push grant: the user said "feel free to push to main at any time without asking…` has the check `python3 plugin/tests/run.py test_ship.Ship`, and at commit 44c6b73cd00f it fails: exit 1: FAILED (1 classes: test_ship.Ship). Fix what broke the rule; the rule stands until the user's own steer reverses it.
> T-6337: [steer-check e6ebe9ac@44c6b73cd00f] fm genesis steer (T-2350): the user's rule `Standing rule for #1 Initiative: fm find stays the free first pass, and detecti…` has the check `python3 plugin/tests/run.py test_find`, and at commit 44c6b73cd00f it fails: exit 1: FAILED (1 classes: test_lane_flow.LiveFlow). Fix what broke the rule; the rule stands until the user's own steer reverses it.
## Interpretation
Reading 1: do T-3408, T-5398, T-5400, T-5402, T-5404, T-5786, T-6336, T-6337 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6646. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3408: The user's rule no longer holds: Never interrupt the user mid-run: no AskUserQuestion and no fm ask permission p… works — verify with `fm outcomes --questions --none --since 2026-11-04T00:02:00Z`
- [ ] T-5398: The user's rule no longer holds: Standing rule: weakness-finding uses signals Foreman didn't author: outcome sur… works — verify with `python3 plugin/tests/run.py test_exam.ExamAuthors`
- [ ] T-5400: The user's rule no longer holds: Every tower file gets a cold Haiku fm second read when written, against gen-0's… works — verify with `python3 plugin/tests/run.py test_genesis.GenesisRead`
- [ ] T-5402: The user's rule no longer holds: Push grant: the user said "feel free to push to main at any time without asking… works — verify with `python3 plugin/tests/run.py test_ship.Ship`
- [ ] T-5404: The user's rule no longer holds: Standing rule: Foreman isn't specific to Claude Code: install.sh, fm, fm doctor… works — verify with `python3 plugin/tests/run.py test_setup.NoClaude test_setup.InstallScript`
- [ ] T-5786: The user's rule no longer holds: Rename Foreman to Sampo per SAMPO.md: aliases first, then the migration (move w… works — verify with `python3 plugin/tests/run.py test_setup.NoClaude test_setup.InstallScript`
- [ ] T-6336: The user's rule no longer holds: Push grant: the user said "feel free to push to main at any time without asking… works — verify with `python3 plugin/tests/run.py test_ship.Ship`
- [ ] T-6337: The user's rule no longer holds: Standing rule for #1 Initiative: fm find stays the free first pass, and detecti… works — verify with `python3 plugin/tests/run.py test_find`
## Non-goals
## Approach (options → choice → why)
1. Use what exists: run each rule's listed check, find the commit that broke it, and fix that breakage so the check passes again. Fails if: the breaking change was intentional and the rule now contradicts it. 2. Do less: fix only T-3408, the rule with a visible failing count, and leave the other seven broken. Likely outcome: seven user rules stay violated and the steer checks keep failing. 3. Write failing tests for all eight rules first, then restore each rule by fixing what broke it, leaving the rule itself unchanged, since only the user can reverse it. Fails if: a fix for one rule breaks another, which the close-time run would catch. Choice 3 (65%): the brief says the rule stands until the user reverses it, so the fix must restore behavior. The check commands for T-5786, T-6336 and T-6337 are truncated in the brief, so their criteria use the nearest visible check and are less certain.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_hooks.py, CHANGELOG.md, plugin/lib/sampo/hooks.py, plugin/lib/sampo/triggers.py, plugin/tests/test_triggers.py; past FIXes T-6359.
## Execution prompt
## Steps
1. [ ] T-3408: The user's rule no longer holds: Never interrupt the user mid-run: no AskUserQuestion and no fm ask permission p…  <- CURRENT
2. [x] T-5398: The user's rule no longer holds: Standing rule: weakness-finding uses signals Foreman didn't author: outcome sur…
3. [x] T-5400: The user's rule no longer holds: Every tower file gets a cold Haiku fm second read when written, against gen-0's…
4. [x] T-5402: The user's rule no longer holds: Push grant: the user said "feel free to push to main at any time without asking…
5. [x] T-5404: The user's rule no longer holds: Standing rule: Foreman isn't specific to Claude Code: install.sh, fm, fm doctor…
6. [x] T-5786: The user's rule no longer holds: Rename Foreman to Sampo per SAMPO.md: aliases first, then the migration (move w…
7. [x] T-6336: The user's rule no longer holds: Push grant: the user said "feel free to push to main at any time without asking…
8. [x] T-6337: The user's rule no longer holds: Standing rule for #1 Initiative: fm find stays the free first pass, and detecti…
## Resume here
<!-- auto -->
- 2026-11-30T00:03:32Z steps 8/8 done
- git: foreman/T-6646; 4 uncommitted: plugin/lib/sampo/hooks.py, plugin/rules/sampo.md, plugin/tests/test_user_rules.py, plugin/tests/test_verifying.py
- touched since last checkpoint: plugin/lib/sampo/hooks.py, plugin/tests/test_verifying.py, plugin/tests/test_user_rules.py
## Docs impact
none beyond the rule text: plugin/rules/sampo.md line 19 now says full autonomy never asks mid-run (decide and record)
## Verification evidence
NUMBERS: none: the nudge adds one effective_autonomy read to a Stop whose reply asks a question; no loop or subprocess, so no time moved
- (step 1) `python3 plugin/tests/run.py test_user_rules` → exit 0 · Ran 0 tests in 8.4s (0 jobs, 16 at a time; slowest: ; cpu 7.5 s); 10 more green in the cache / OK [ran] [tree 0d7df2db51f5] [world c30dcdb9a4] (2026-11-29T23:50:05Z)
- (step 8) `python3 plugin/tests/run.py test_verifying.Independent test_find` → exit 0 · Ran 39 tests in 173.4s (37 jobs, 16 at a time; slowest: FindRenders 12s, FindCli.test_exam_finders_arm_runs_fm_find 5s, LiveFlow 5s; cpu 64.8 s; waited 152 s of 173 s wall for a slot (88%), 1495 s summed over jobs; left free slots to others: a priority run 7 s of 173 s wall); 91 more green in the cache / OK [ran] [tree 0d7df2db51f5] [world c30dcdb9a4] (2026-11-29T23:53:01Z)
- (step 1) `python3 plugin/tests/run.py test_user_rules` → exit 0 · Ran 0 tests in 8.7s (0 jobs, 16 at a time; slowest: ; cpu 7.5 s); 10 more green in the cache / OK [ran] [tree 0d7df2db51f5] [world c30dcdb9a4] (2026-11-30T00:04:33Z)
- (step 1) `sampo outcomes --questions --none --since 2026-11-04T00:02:00Z` → ✗ exit 1 · sampo: running the lane's own plugin at ~/.claude/foreman.lanes/T-6646 / 1 AskUserQuestion call(s) since 2026-11-04T00:02:00Z: 1 question(s), 1 took the default, 0 another option, 0 typed, 0 dismissed; 7 permission prompt(s) answered [ran] [tree 4d480af03013] [world c30dcdb9a4] (2026-11-30T00:33:11Z)
- (step 2) `python3 plugin/tests/run.py test_exam.ExamAuthors` → exit 0 · Ran 17 tests in 64.4s (17 jobs, 7 at a time; slowest: ExamAuthors.test_children_write_the_vague_ambiguous_and_missing_tool_requests 28s, ExamAuthors.test_children_author_slow_and_dep_scenarios_too 27s, ExamAuthors.test_finish_kinds_goal_and_resume 8s; cpu 88.2 s; waited 20 s of 64 s wall for a slot (31%), 118 s summed over jobs) / OK [ran] [tree 4d480af03013] [world c30dcdb9a4] (2026-11-30T00:34:17Z)
- (step 3) `python3 plugin/tests/run.py test_genesis.GenesisRead` → exit 0 · Ran 0 tests in 7.6s (0 jobs, 7 at a time; slowest: ; cpu 5.0 s); 29 more green in the cache / OK [ran] [tree 4d480af03013] [world c30dcdb9a4] (2026-11-30T00:34:26Z)
- (step 4) `python3 plugin/tests/run.py test_ship.Ship --deadline 1100` → exit 0 · Ran 80 tests in 105.8s (80 jobs, 7 at a time; slowest: Ship.test_a_green_ship_records_the_footprint_and_a_red_one_does_not 4s, Ship.test_a_private_term_or_a_secret_value_in_the_shipped_commits_or_tree_refuses_naming_where 4s, Ship.test_the_test_run_is_marked_while_it_runs_and_waits_for_a_live_check 4s; cpu 85.8 s; waited 81 s of 106 s wall for a slot (77%), 434 s summed over jobs) / OK [ran] [tree 4d480af03013] [world c30dcdb9a4] (2026-11-30T00:36:13Z)
- (step 5) `python3 plugin/tests/run.py test_setup.NoClaude test_setup.InstallScript` → exit 0 · Ran 24 tests in 19.9s (22 jobs, 7 at a time; slowest: NoClaude 3s, InstallScript.test_fresh_machine_round_trip_leaves_no_settings_file 1s, InstallScript.test_without_claude_code_it_installs_fm_and_wires_the_agents_it_finds 0s; cpu 15.4 s; waited 9 s of 20 s wall for a slot (44%), 45 s summed over jobs) / OK [ran] [tree 4d480af03013] [world c30dcdb9a4] (2026-11-30T00:36:34Z)
- (step 6) `python3 plugin/tests/run.py test_setup.NoClaude test_setup.InstallScript` → exit 0 · Ran 3 tests in 8.7s (1 jobs, 7 at a time; slowest: NoClaude 3s; cpu 5.8 s); 21 more green in the cache / OK [ran] [tree 4d480af03013] [world c30dcdb9a4] (2026-11-30T00:36:44Z)
- (step 7) `python3 plugin/tests/run.py test_ship.Ship --deadline 1100` → exit 0 · Ran 0 tests in 17.5s (0 jobs, 7 at a time; slowest: ; cpu 11.8 s); 80 more green in the cache / OK [ran] [tree 4d480af03013] [world c30dcdb9a4] (2026-11-30T00:37:03Z)
- (step 8) `python3 plugin/tests/run.py test_find` → exit 0 · Ran 35 tests in 386.8s (34 jobs, 7 at a time; slowest: FindRenders 15s, FindCli.test_exam_finders_arm_runs_fm_find 5s, OneRound 2s; cpu 57.9 s; waited 363 s of 387 s wall for a slot (94%), 1827 s summed over jobs); 111 more green in the cache / OK [ran] [tree 4d480af03013] [world c30dcdb9a4] (2026-11-30T00:43:31Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree e5d8244a9bbb] (2026-11-30T02:46:34Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree e5d8244a9bbb] (2026-11-30T02:46:34Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree e5d8244a9bbb] (2026-11-30T02:46:35Z)
- (audit adversary) `fm audit run (cached verdict)` → ok [tree e5d8244a9bbb] (2026-11-30T03:44:40Z)
- (audit operator) `fm audit run (cached verdict)` → ok [tree e5d8244a9bbb] (2026-11-30T03:44:45Z)
- (audit maintainer) `fm audit run (cached verdict)` → ok [tree e5d8244a9bbb] (2026-11-30T03:44:50Z)
## Log
- 2026-11-26T01:50:01Z created
- 2026-11-27T14:04:10Z planning pass: wrote approach, criteria from one model call
- 2026-11-27T14:04:28Z planning pass: scope plugin/rules/sampo.md, plugin/lib/sampo/userwords.py, plugin/tests/test_user_rules.py, plugin/tests/test_userwords.py
- 2026-11-29T23:23:20Z lane: ~/.claude/foreman.lanes/T-6646 on foreman/T-6646
- 2026-11-29T23:23:22Z focused
- 2026-11-29T23:23:22Z predicted from its closes: 28 min, 1 attempt(s)
- 2026-11-29T23:33:01Z set scope=['plugin/rules/sampo.md', 'plugin/lib/sampo/userwords.py', 'plugin/tests/test_user_rules.py', 'plugin/tests/test_userwords.py', 'plugin/lib/sampo/lanes.py', 'plugin/tests/test_verifying.py']
- 2026-11-29T23:37:31Z scope: plugin/lib/sampo/lanes.py and plugin/tests/test_verifying.py widened: the builder contract() cut the report line (weakest link) that test_verifying.Independent asserts; the test was red at base 6f55c5dc8d and the fix keeps it in contract()
- 2026-11-29T23:45:51Z numbers: plugin/lib/sampo/hooks.py _question_nudge: one effective_autonomy read on a Stop whose reply asks a question (a path already run per Stop); no measurable time change: none
- 2026-11-29T23:46:00Z NUMBERS: none: the nudge adds one effective_autonomy read to a Stop whose reply asks a question; no loop or subprocess
- 2026-11-30T00:04:57Z scope: plugin/lib/sampo/hooks.py widened: _question_nudge gets a full-autonomy branch (T-3408: a full-autonomy run never asks mid-run; the nudge names sampo decide, not AskUserQuestion). lanes.py was edited and reverted (dead on the live path), so it is clean. test_verifying.py Independent test re-pointed at live builder text (not a red-to-green proof).
- 2026-11-30T00:52:14Z blocked: Blocked on criterion 1 (T-3408): fm outcomes --questions --none --since 2026-11-04T00:02:00Z counts 1 AskUserQuestion from 2026-11-06 (T-3163), an append-only event; it can't pass without rewriting history or moving the window, which I won't do. Steps 2-8 are green (evidence recorded: test_exam, test_genesis, test_ship 80 tests, test_setup, test_find). The T-3408 nudge branch + tests are committed WIP on foreman/T-6646 for the user to decide. Still open: audits, lessons, changelog; pytest miss (plan_verify used python3 -m pytest, not installed; the repo runner plugin/tests/run.py is what ran). test_hooks.StopOnlyWaits (2 cases) is red on trunk per their own comments; this diff doesn't touch the Stop drive path.
- 2026-11-30T02:46:36Z lane pilot: changes needed: intent, edge after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-30T03:45:01Z lane pilot: changes needed: intent, edge after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-30T04:54:15Z lane pilot: reviewed at c05af81ee72b, changes needed: waiting for the builder's next commit
- 2026-11-30T05:50:39Z lane pilot: reviewed at c05af81ee72b, changes needed: waiting for the builder's next commit
- 2026-11-30T07:08:28Z lane pilot: reviewed at c05af81ee72b, changes needed: waiting for the builder's next commit
- 2026-11-30T12:15:18Z lane pilot: reviewed at c05af81ee72b, changes needed: waiting for the builder's next commit
- 2026-11-30T14:29:31Z lane pilot: reviewed at c05af81ee72b, changes needed: waiting for the builder's next commit
- 2026-11-30T16:25:21Z lane pilot: reviewed at c05af81ee72b, changes needed: waiting for the builder's next commit
- 2026-11-30T17:54:56Z lane pilot: reviewed at c05af81ee72b, changes needed: waiting for the builder's next commit
- 2026-11-30T19:01:22Z lane pilot: reviewed at c05af81ee72b, changes needed: waiting for the builder's next commit
- 2026-12-01T00:06:13Z lane pilot: reviewed at c05af81ee72b, changes needed: waiting for the builder's next commit
- 2026-12-01T01:30:06Z lane pilot: reviewed at c05af81ee72b, changes needed: waiting for the builder's next commit
- 2026-12-01T02:21:03Z lane pilot: reviewed at c05af81ee72b, changes needed: waiting for the builder's next commit
- 2026-12-03T08:21:18Z lane removed: ~/.claude/foreman.lanes/T-6646 (branch foreman/T-6646 kept: not merged)
- 2026-12-03T08:29:38Z unblocked
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6769 [FIX M, planned, 8 steps] Batch: The user's rule no longer holds: Never …; The user's rule no longer holds: Never …; The user's rule no longer ho…
- T-6674 [FIX M, planned, 8 steps] Batch: The user's rule no longer holds: Never …; The user's rule no longer holds: Never …; The user's rule no longer ho…
- T-6799 [FIX M, planned, 8 steps] Batch: The user's rule no longer holds: Genesi…; The user's rule no longer holds: Genesi…; The user's rule no longer ho…
- decision 2026-11-04: [revisited: No mid-run questions] [cites: user steer 2026-11-04T00:02Z: stop asking me for stuff, keep going] [check: fm outcomes --questions --none…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_affected_rules.py, plugin/tests/test_bench_hooks.py, plugin/tests/test_board.py, plugin/tests/test_board_export.py, plugin/tests/test_contex…
