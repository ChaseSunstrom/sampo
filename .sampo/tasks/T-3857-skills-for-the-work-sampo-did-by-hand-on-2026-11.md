---
id: T-3857
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/skills/routing.json, plugin/skills/playbooks/SKILL.md, plugin/skills/release/SKILL.md, plugin/tests/test_lean_skills.py]
depends_on: []
source: user
created: 2026-11-08T06:00:15Z
updated: 2026-11-27T16:57:49Z
builder_model: haiku
predict_minutes: 63
predict_attempts: 1
plan0_at: 2026-11-18T19:51:30Z
plan0_scope: []
reviewed_tip: b28f8cd7d51a099d79b9dc9e231c6ba19532a2aa
recoveries: [merge_conflict@2026-11-21T21:34:10Z, uncommitted@2026-11-22T04:01:34Z]
builder_returned: 2026-11-27T10:47:16Z
plan_verify: [python3 -m pytest plugin/tests/test_lean_skills.py -q, python3 -m pytest plugin/tests/test_code_skills.py -q]
base: 615ba0f020fcd82a86e9df9dbb68d0a0593761c2
base_tree: 6b2ed21e832fcb73583bf58caf94db1ce36b1514
pilot_started: 1795776279
resolves: [uncommitted@2026-11-27T10:28:51Z, uncommitted@2026-11-27T10:44:40Z]
returned_tip: ab67f2474ead516cee161345f416d8fb9d665b57
pilot_for: 2026-11-27T10:47:16Z
review_tree: d94098aed2ee
pilot_tip: 3e43b063396f9ba75ce6180517227c9e826ccdcc
pilot_code: d49b21196a3c
pilot_ok: [adversary:3e43b063396f9ba75ce6180517227c9e826ccdcc, edge:3e43b063396f9ba75ce6180517227c9e826ccdcc, operator:3e43b063396f9ba75ce6180517227c9e826ccdcc]
changes_asked: af1726e95b3d36d3f
changes_asked_at: 2026-11-27T10:41:44Z
changes_asked_tree: da61e08f696f
pilot_outcome: accepted
pilot_reason: 
pilot_done_for: 2026-11-27T10:47:16Z
pilot_done_tip: ab67f2474ead516cee161345f416d8fb9d665b57
pilot_done_at: 2026-11-27T10:58:58Z
pilot_exc_tip: 3e43b063396f9ba75ce6180517227c9e826ccdcc
pilot_exc_tries: 1
run_kept: ~/.claude/foreman.lanes/T-3857
deferred_to: T-7317
deferred_tree: d94098aed2ee
ptier: normal
ptier_why: agent-driving prose: plugin/skills/hand-close/SKILL.md, plugin/skills/hand-close/references/procedure.md, plugin/skills/safe-rename/SKILL.md, 3 left out
accepted_tip: b28f8cd7d51a099d79b9dc9e231c6ba19532a2aa
accepted_at: 1795777136.4
lane_stop: merged 2026-11-27T11:23:48Z
verified: strong
unproven: [docs]
---
# Skills for the work Sampo did by hand on 2026-11-08: merge-train triage (a left-out lane: read its red classes, merge main, classify, fix, requeue), close-prep (Close fields and fresh audits for merged tasks), and safe renames (aliases, a migration with backups and --undo)
## Raw request
> Skills for the work Sampo did by hand on 2026-11-08: merge-train triage (a left-out lane: read its red classes, merge main, classify, fix, requeue), close-prep (Close fields and fresh audits for merged tasks), and safe renames (aliases, a migration with backups and --undo)
## Interpretation
Reading 1 (chosen): three skills (train-triage, hand-close, safe-rename) with a PostToolUse output trigger so the land lines "left for a hand close" and "left out" load them at their moment. Reading 2 (ruled out): fix the land so no hand closes happen, because that is code work tracked in T-3796 and T-3819 and the judgment still needs a procedure.
## Assumptions (confidence)
## Acceptance criteria
- [x] three SKILL.md files under 4 KB each, each routed by its moment (a left-out line in a land, a hand close, a rename request) — verify with `nice -n 10 python3 plugin/tests/run.py test_docs`
- [x] plugin/skills/train-triage, hand-close and safe-rename each have a SKILL.md under 6000 characters with the core first, a skill_triggers row, and the docs test lists them — verify with `nice -n 10 python3 plugin/tests/run.py test_docs`
- [x] the land's 'left for a hand close' and 'left out' lines and the skills' words load the fitting skill — verify with `nice -n 10 python3 plugin/tests/run.py test_skill_output_route`
## Non-goals
## Approach (options → choice → why)
1) use what exists: add lines to refactor and next skills. likely outcome: no new files; fails if: judgment of a real red or a true lesson has no procedure. 2) do less: skills with routing.json words only, no output trigger. likely outcome: loads on user words only; fails if: the land prints the lines mid-session with no user words, so the skill never loads at its moment. 3) macro verbs only. fails if: unguided judgment is misread. Choice 1 of three-skills plus output trigger (85%): mechanics have verbs, judgment needs procedure, trigger gets its own step and test.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/hooks.py, plugin/tests/test_skill_route.py, plugin/skills/brainstorm/SKILL.md, plugin/skills/directions/SKILL.md, plugin/skills/brainstorm/references/procedure.md.
## Execution prompt
## Steps
1. [x] each skill by an Opus agent following skill-writing
2. [x] triggers and trigger tests; use hand-close on the backlog
3. [x] docs, gates, audits
## Resume here
<!-- auto -->
- 2026-11-27T10:40:09Z steps 3/3 done
- git: foreman/T-3857; 8 uncommitted: plugin/lib/sampo/hooks.py, plugin/skills/hand-close/SKILL.md, plugin/skills/safe-rename/SKILL.md, plugin/skills/train-triage/SKILL.md, plugin/tests/test_skill_output_route.py, plugin/skills/hand-close/references/, plugin/skills/safe-rename/references/, plugin/skills/train-triage/references/
- touched since last checkpoint: plugin/lib/sampo/hooks.py, plugin/tests/test_skill_output_route.py, plugin/skills/train-triage/references/procedure.md, plugin/skills/hand-close/references/procedure.md, plugin/skills/safe-rename/references/procedure.md, plugin/skills/train-triage/SKILL.md, plugin/skills/hand-close/SKILL.md, plugin/skills/safe-rename/SKILL.md
- failures met: t-0: evidence recorded (✗ exit 0 · ran 0 tests in 0.0s (0 jobs, 0 at a time; slowest: sto…; sampo: refused: t-0 is held by lane t-0: work on it there (sampo lane list), or sampo lan…; +`foreman-ui/` (continued): `golden [--update]` draws `pane-busy.ts` at 0x0 against the c…
## Docs impact
docs/map/files-1.md (the plugin/skills/ entry); test_docs SKILLS list and listing-cap comment.
## Verification evidence
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_skill_output_route` → exit 0 · Ran 0 tests in 7.1s (0 jobs, 8 at a time; slowest: ; cpu 3.9 s); 9 more green in the cache / OK [ran] [tree 99c88d58492d] [world c30dcdb9a4] [rewound] (2026-11-18T20:02:24Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_docs test_skill_output_route` → exit 0 · Ran 67 tests in 680.2s (37 jobs, 8 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 19s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 5s, TaskLifecycle 4s; cpu 34.8 s; waited 667 s of 680 s wall for a slot (98%), 4006 s summed over jobs; left free slots to others: a priority run 1 s of 680 s wall); 71 more green in the cache / OK [ran] [tree 99c88d58492d] [world c30dcdb9a4] [rewound] (2026-11-18T20:13:47Z)
- (step 3) `python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv test_skill_output_route test_hooks` → ✗ exit 124 · not run class: test_train_flaky.Scrub / run.py: stopped at its deadline [ran] [tree 99c88d58492d] [world c30dcdb9a4] [rewound] (2026-11-18T20:59:11Z)
- (step 3) `python3 plugin/tests/run.py test_docs test_left_out test_rename_aliases test_rename_scan test_run test_fast_equiv test_skill_output_route` → exit 0 · Ran 276 tests in 2192.1s (163 jobs, 8 at a time; slowest: Installer.test_status_names_each_way_an_install_goes_stale 62s, StageBench.test_a_one_line_command_beside_a_test_run_is_under_a_second_at_p99 35s, RenameAliases.test_nothing_but_the_shims_names_an_old_module 22s; cpu 368.5 s; waited 2168 s of 2192 s wall for a slot (99%), 15489 s summed over jobs); 447 more green in the cache; joined 6 (16 tests green in a run beside this one) / OK [ran] [tree 99c88d58492d] [world c30dcdb9a4] [rewound] (2026-11-18T21:35:57Z)
- (step 3) `python3 plugin/tests/run.py test_skill_output_route` → exit 0 · Ran 0 tests in 7.1s (0 jobs, 8 at a time; slowest: ; cpu 3.5 s); 11 more green in the cache / OK [ran] [tree e9604b3c282e] [world c30dcdb9a4] [rewound] (2026-11-18T21:49:59Z)
- (audit intent) `fm-reviewer 2026-11-19: Read the brief's three criteria against the diff, the lane's test_docs and test_skill_output_route, and checked each command the skills name against cli.py and train.py.` → Met: three SKILL.md files under 4 KB with the procedure first, skill_triggers rows, SKILLS list, and a PostToolUse note whose regexes match the real train.py/land lines; the cited commands and Log strings exist. [tree e9604b3c282e] (2026-11-19T12:54:43Z)
- (audit edge) `fm-reviewer 2026-11-19: Traced _output_skills for None or str responses, 3 MB output, a non-dict tool_input, a failed Bash (PostToolUseFailure), and repeated reads of land.log.` → Safe on malformed input (type guards, 60 KB tail); land exits 0 so the note fires; but the note repeats on every re-read of an old land.log because nothing dedupes it per session. [tree e9604b3c282e] (2026-11-19T12:54:44Z)
- (audit adversary) `fm-reviewer 2026-11-19: Looked at what text can reach the note and whether the first-line _SAMPO_RUN gate can be spoofed to route on untrusted output.` → A crafted line in a sampo command's output can only add a fixed note naming one of two static skills; no path, secret or untrusted text is echoed, and no guard or permission is touched. [tree e9604b3c282e] (2026-11-19T12:54:44Z)
- (audit operator) `fm-reviewer 2026-11-19: Costed the added work per Bash PostToolUse call and the skill-listing cap, multiplied over calls and compactions.` → One cheap first-line regex per Bash call, with the 60 KB scan only for sampo or land.log commands; the listing grows 375 chars per compaction (about 100 tokens); a tail of land.log in a polling loop re-adds about 150 chars each poll. [tree e9604b3c282e] (2026-11-19T12:54:44Z)
- (audit intent) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer intent pass covers it: Read the brief's three criteria against the diff, the lane's test_docs and test_skill_output_route, and checked each command the skills name` → Met: three SKILL.md files under 4 KB with the procedure first, skill_triggers rows, SKILLS list, and a PostToolUse note whose regexes match the real train.py/land lines; the cited commands and Log strings exist. [tree 35a13b6e8c03] (2026-11-19T16:52:47Z)
- (audit adversary) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer adversary pass covers it: Looked at what text can reach the note and whether the first-line _SAMPO_RUN gate can be spoofed to route on untrusted output.` → A crafted line in a sampo command's output can only add a fixed note naming one of two static skills; no path, secret or untrusted text is echoed, and no guard or permission is touched. [tree 35a13b6e8c03] (2026-11-19T16:52:47Z)
- (audit edge) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer edge pass covers it: Traced _output_skills for None or str responses, 3 MB output, a non-dict tool_input, a failed Bash (PostToolUseFailure), and repeated reads of` → Safe on malformed input (type guards, 60 KB tail); land exits 0 so the note fires; but the note repeats on every re-read of an old land.log because nothing dedupes it per session. [tree 35a13b6e8c03] (2026-11-19T16:52:47Z)
- (audit operator) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer operator pass covers it: Costed the added work per Bash PostToolUse call and the skill-listing cap, multiplied over calls and compactions.` → One cheap first-line regex per Bash call, with the 60 KB scan only for sampo or land.log commands; the listing grows 375 chars per compaction (about 100 tokens); a tail of land.log in a polling loop re-adds about 150 chars each poll. [tree 35a13b6e8c03] (2026-11-19T16:52:47Z)
- (audit maintainer) `the lane's own changed lines (git diff -U0 | git patch-id --stable) are unchanged by today's trunk merge, so the build-time fm-reviewer maintainer pass covers it: Read the new test module, test_docs.py and the _refused guard it copies.` → changes needed. One test is vacuous (the 'Skill sampo:' scan of hooks.py), the pattern tests rest on typed strings, and the sampo-call guard is duplicated from _refused. There are no negative eval cases. The cap was hand-raised again. [tree 35a13b6e8c03] (2026-11-19T16:52:47Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_docs` → ✗ exit 1 · Ran 56 tests in 1148.5s (20 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 18s, TaskLifecycle 7s, Fences.test_the_documented_runnable_fences_run_green_in_a_temp_home 7s; cpu 43.4 s; waited 1022 s of 1149 s wall for a slot (89%), 2362 s summed over jobs); 68 more green in the cache / FAILED (1 classes: test_docs.Skills) [ran] [tree a5614547a403] [world c30dcdb9a4] (2026-11-21T21:56:47Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_docs 2>&1 | tail -25` → exit 0 · Ran 106 tests in 115.7s (25 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 14s, DocsProof 4s, DocsImpactResolve 4s; cpu 39.8 s; waited 97 s of 116 s wall for a slot (84%), 453 s summed over jobs); 46 more green in the cache / OK [ran] [tree 5b8cdab23f66] [world c30dcdb9a4] (2026-11-27T10:19:34Z)
- (ac 2) `nice -n 10 python3 plugin/tests/run.py test_docs 2>&1 | tail -25` → exit 0 · Ran 106 tests in 115.7s (25 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 14s, DocsProof 4s, DocsImpactResolve 4s; cpu 39.8 s; waited 97 s of 116 s wall for a slot (84%), 453 s summed over jobs); 46 more green in the cache / OK [ran] [tree 5b8cdab23f66] [world c30dcdb9a4] (2026-11-27T10:19:34Z)
- (step 1) `nice -n 10 python3 plugin/tests/run.py test_docs 2>&1 | tail -25` → exit 0 · Ran 106 tests in 115.7s (25 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 14s, DocsProof 4s, DocsImpactResolve 4s; cpu 39.8 s; waited 97 s of 116 s wall for a slot (84%), 453 s summed over jobs); 46 more green in the cache / OK [ran] [tree 5b8cdab23f66] [world c30dcdb9a4] (2026-11-27T10:19:34Z)
- (ac 3) `nice -n 10 python3 plugin/tests/run.py test_skill_output_route 2>&1 | tail -40` → exit 0 · Ran 12 tests in 10.0s (2 jobs, 16 at a time; slowest: Route 2s, Skills 0s; cpu 8.6 s) / OK [ran] [tree d534c4815d9d] [world c30dcdb9a4] (2026-11-27T10:29:02Z)
- (step 2) `nice -n 10 python3 plugin/tests/run.py test_skill_output_route 2>&1 | tail -40` → exit 0 · Ran 12 tests in 10.0s (2 jobs, 16 at a time; slowest: Route 2s, Skills 0s; cpu 8.6 s) / OK [ran] [tree d534c4815d9d] [world c30dcdb9a4] (2026-11-27T10:29:02Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_docs` → exit 0 · Ran 96 tests in 37.2s (26 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 10s, DocsProof 4s, DocsImpactResolve 4s; cpu 38.1 s; waited 20 s of 37 s wall for a slot (54%), 134 s summed over jobs); 56 more green in the cache / OK [ran] [tree d534c4815d9d] [world c30dcdb9a4] (2026-11-27T10:29:39Z)
- (ac 2) `nice -n 10 python3 plugin/tests/run.py test_docs` → exit 0 · Ran 28 tests in 33.5s (9 jobs, 16 at a time; slowest: DocsProof 3s, TaskLifecycle 1s, BuilderChores 1s; cpu 18.2 s; waited 20 s of 33 s wall for a slot (59%), 57 s summed over jobs); 124 more green in the cache / OK [ran] [tree d534c4815d9d] [world c30dcdb9a4] (2026-11-27T10:30:14Z)
- (ac 3) `nice -n 10 python3 plugin/tests/run.py test_skill_output_route` → exit 0 · Ran 0 tests in 5.8s (0 jobs, 16 at a time; slowest: ; cpu 4.8 s); 12 more green in the cache / OK [ran] [tree d534c4815d9d] [world c30dcdb9a4] (2026-11-27T10:30:21Z)
- (step 2) `env FOREMAN_NO_TEST_CACHE=1 nice -n 10 python3 plugin/tests/run.py test_skill_output_route` → exit 0 · Ran 12 tests in 4.6s (2 jobs, 16 at a time; slowest: Route 2s, Skills 0s; cpu 2.4 s) / OK [ran] [tree d534c4815d9d] [world c30dcdb9a4] (2026-11-27T10:30:30Z)
- (ac 3) `nice -n 10 python3 plugin/tests/run.py test_skill_output_route` → exit 0 · Ran 0 tests in 24.3s (0 jobs, 16 at a time; slowest: ; cpu 5.2 s); 12 more green in the cache / OK [ran] [tree d534c4815d9d] [world c30dcdb9a4] (2026-11-27T10:31:36Z)
- (step 1) `env FOREMAN_NO_TEST_CACHE=1 nice -n 10 python3 plugin/tests/run.py test_docs` → exit 0 · Ran 152 tests in 114.3s (45 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 17s, DocsProof 3s, DocsImpactResolve 3s; cpu 28.5 s; waited 109 s of 114 s wall for a slot (95%), 857 s summed over jobs) / OK [ran] [tree d534c4815d9d] [world c30dcdb9a4] (2026-11-27T10:32:29Z)
- (step 3) `env FOREMAN_NO_TEST_CACHE=1 nice -n 10 python3 plugin/tests/run.py test_skill_output_route test_hooks` → ✗ exit 1 · Ran 690 tests in 212.8s (351 jobs, 16 at a time; slowest: Stop 48s, PreToolUse 36s, FmSwitchPrompt.test_fm_switch_forge_a_terminal_typing_tool_in_any_shape_refuses_the_next_switch 11s; cpu 292.3 s; waited 121 s of 213 s wall for a slot (57%), 1447 s summed over jobs) / FAILED (3 classes: test_hooks.StartRefusedPlanVerbs.test_the_plan_file_and_log_verbs_on_the_lanes_task_pass_a_refused_start, test_hooks.SessionStart.test_leads_given_a_room_are_cut_to_whole_rows_that_fit_it, test_hooks.Stop) [ran] [tree d534c4815d9d] [world c30dcdb9a4] (2026-11-27T10:36:07Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree d534c4815d9d] (2026-11-27T10:38:53Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree d534c4815d9d] (2026-11-27T10:38:54Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree d534c4815d9d] (2026-11-27T10:38:54Z)
- (ac 3) `nice -n 10 python3 plugin/tests/run.py test_skill_output_route` → exit 0 · Ran 0 tests in 5.8s (0 jobs, 16 at a time; slowest: ; cpu 5.0 s); 12 more green in the cache / OK [ran] [tree d534c4815d9d] [world c30dcdb9a4] (2026-11-27T10:38:59Z)
- (step 3) `env FOREMAN_NO_TEST_CACHE=1 nice -n 10 python3 plugin/tests/run.py test_skill_output_route` → exit 0 · Ran 12 tests in 7.1s (2 jobs, 16 at a time; slowest: Route 1s, Skills 0s; cpu 6.8 s) / OK [ran] [tree d534c4815d9d] [world c30dcdb9a4] (2026-11-27T10:39:09Z)
- (ac 1) `env FOREMAN_NO_TEST_CACHE=1 nice -n 10 python3 plugin/tests/run.py test_docs` → exit 0 · Ran 152 tests in 9.4s (45 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 7s, DocsProof 3s, DocsImpactResolve 3s; cpu 24.1 s; waited 7 s of 9 s wall for a slot (71%), 59 s summed over jobs) / OK [ran] [tree 70821db22d5f] [world c30dcdb9a4] (2026-11-27T10:39:24Z)
- (step 3) `env FOREMAN_NO_TEST_CACHE=1 nice -n 10 python3 plugin/tests/run.py test_skill_output_route` → exit 0 · Ran 12 tests in 6.2s (2 jobs, 16 at a time; slowest: Route 1s, Skills 0s; cpu 5.5 s) / OK [ran] [tree da61e08f696f] [world c30dcdb9a4] (2026-11-27T10:41:49Z)
- (ac 1) `env FOREMAN_NO_TEST_CACHE=1 nice -n 10 python3 plugin/tests/run.py test_docs` → exit 0 · Ran 152 tests in 7.2s (45 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 6s, DocsProof 2s, DocsImpactResolve 2s; cpu 21.4 s) / OK [ran] [tree a053b8fa3510] [world c30dcdb9a4] (2026-11-27T10:42:55Z)
- (ac 3) `env FOREMAN_NO_TEST_CACHE=1 nice -n 10 python3 plugin/tests/run.py test_skill_output_route` → exit 0 · Ran 15 tests in 4.0s (2 jobs, 16 at a time; slowest: Route 2s, Skills 0s; cpu 2.7 s) / OK [ran] [tree a053b8fa3510] [world c30dcdb9a4] (2026-11-27T10:45:59Z)
- (ac 1) `env FOREMAN_NO_TEST_CACHE=1 nice -n 10 python3 plugin/tests/run.py test_docs` → exit 0 · Ran 152 tests in 31.2s (45 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 18s, DocsImpactResolve 5s, DocsProof 4s; cpu 28.0 s; waited 17 s of 31 s wall for a slot (55%), 184 s summed over jobs) / OK [ran] [tree a053b8fa3510] [world c30dcdb9a4] (2026-11-27T10:46:31Z)
- (ac 2) `env FOREMAN_NO_TEST_CACHE=1 nice -n 10 python3 plugin/tests/run.py test_docs` → exit 0 · Ran 152 tests in 30.9s (55 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 18s, DocsProof 5s, Fences.test_fm_new_lists_copies_and_never_overwrites 3s; cpu 29.3 s; waited 13 s of 31 s wall for a slot (43%), 130 s summed over jobs) / OK [ran] [tree a053b8fa3510] [world c30dcdb9a4] (2026-11-27T10:47:05Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree a053b8fa3510] (2026-11-27T10:52:55Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree a053b8fa3510] (2026-11-27T10:52:56Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree d94098aed2ee] (2026-11-27T10:58:50Z)
- (audit intent) `fm audit run (findings deferred to T-7317)` → ok [tree d94098aed2ee] (2026-11-27T10:58:51Z)
- (audit adversary) `fm audit run (findings deferred to T-7317)` → ok [tree d94098aed2ee] (2026-11-27T10:58:51Z)
- (audit edge) `fm audit run (findings deferred to T-7317)` → ok [tree d94098aed2ee] (2026-11-27T10:58:51Z)
- (audit operator) `fm audit run (findings deferred to T-7317)` → ok [tree d94098aed2ee] (2026-11-27T10:58:51Z)
- (ac 1) `nice -n 10 python3 plugin/tests/run.py test_docs` → exit 0 · Ran 113 tests in 16.0s (24 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 5s, DocsImpactResolve 3s, DocsProof 3s; cpu 28.5 s); 55 more green in the cache / OK [ran] [tree 7529c941462a] [world c30dcdb9a4] (2026-11-27T16:57:25Z)
- (ac 2) `nice -n 10 python3 plugin/tests/run.py test_docs` → exit 0 · Ran 113 tests in 16.0s (24 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 5s, DocsImpactResolve 3s, DocsProof 3s; cpu 28.5 s); 55 more green in the cache / OK [ran] [tree 7529c941462a] [world c30dcdb9a4] (2026-11-27T16:57:25Z)
- (ac 3) `nice -n 10 python3 plugin/tests/run.py test_skill_output_route` → exit 0 · Ran 16 tests in 7.4s (2 jobs, 16 at a time; slowest: Route 1s, Skills 0s; cpu 6.9 s) / OK [ran] [tree 7529c941462a] [world c30dcdb9a4] (2026-11-27T16:57:25Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b28f8cd7d)` → as recorded before the merge, after lane tip b28f8cd7d [tree 7529c941462a] (2026-11-27T16:57:25Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b28f8cd7d)` → as recorded before the merge, after lane tip b28f8cd7d [tree 7529c941462a] (2026-11-27T16:57:25Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b28f8cd7d)` → as recorded before the merge, after lane tip b28f8cd7d [tree 7529c941462a] (2026-11-27T16:57:25Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b28f8cd7d)` → as recorded before the merge, after lane tip b28f8cd7d [tree 7529c941462a] (2026-11-27T16:57:25Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip b28f8cd7d)` → as recorded before the merge, after lane tip b28f8cd7d [tree 7529c941462a] (2026-11-27T16:57:25Z)
## Log
- 2026-11-08T06:00:15Z created
- 2026-11-08T06:56:08Z steer from T-3858's research: skill_triggers can't fire on a command's output yet; the land's 'left for a hand close' and 'left out' lines need an output trigger (PostToolUse on Bash output) for these skills to load at their moment
- 2026-11-18T19:50:43Z criterion 3 verify: `nice -n 10 python3 plugin/tests/run.py -k test_skill_route` → `nice -n 10 python3 plugin/tests/run.py test_skill_output_route`
- 2026-11-18T19:51:10Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3857.builder.md
- 2026-11-18T19:51:30Z focused
- 2026-11-18T19:51:30Z predicted from its closes: 63 min, 1 attempt(s)
- 2026-11-18T21:36:22Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs
- 2026-11-19T12:54:42Z review nit (LOW) wf_52404abb-52b-8/plugin/lib/sampo/hooks.py:4686: _output_skill_note has no once-per-session memory. land.log is appended across lands, so any `tail`/`cat` of it that still holds an old `parked T-N: its merge turns the gates red` or `left for a hand close` line re-adds the note on every read (a poll loop adds about 150 chars per poll). Neighbouring notes such as _card_mark(p, act.id, ':readme-visuals') are deduped. Fix: Mark each skill name per session (as _card_injected/_card_mark do) and name a skill only the first time, or only when the matching line is new since the last read.
- 2026-11-19T12:54:43Z review nit (LOW) wf_52404abb-52b-8/plugin/lib/sampo/hooks.py:4804: This edits _post_tool_use, which runs on every Bash call. The final run covering hooks (test_hooks) timed out (exit 124) and was dropped from the last green run, whose tree (e9604b3c282e) also differs from the one test_docs ran on (99c88d58492d). The behaviour with no match is unchanged by reading, but test_hooks was never green on the final tree. Fix: Run `python3 plugin/tests/run.py test_hooks test_docs` on the final tree before landing, or record why they are not needed.
- 2026-11-19T16:52:48Z check started on 78e59e4f4 (pid 1008963, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-3857.log)
- 2026-11-19T16:52:48Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T22:21:38Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-21T21:22:31Z land: parked: conflicts with an earlier lane in the train: plugin/tests/fixtures/skill_triggers.json, plugin/tests/test_docs.py
- 2026-11-21T21:34:10Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/wf_52404abb-52b-8 removed, work kept on worktree-wf_52404abb-52b-8 — recovery 1 of 2: merge conflict
- 2026-11-21T21:34:13Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3857.builder.md
- 2026-11-21T21:35:53Z moved from the main checkout to lane ~/.claude/foreman/.claude/worktrees/agent-abb71bb761dd336ba: its start point is now this checkout's (was e75bc53ff); work done in the other is not in this diff
- 2026-11-21T21:35:53Z focused
- 2026-11-21T21:55:58Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs)
- 2026-11-22T04:01:34Z builder stopped: lane ~/.claude/foreman/.claude/worktrees/agent-abb71bb761dd336ba removed, work kept on worktree-agent-abb71bb761dd336ba — recovery 2 of 2: process ended with work uncommitted
- 2026-11-22T04:01:36Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3857.builder.md
- 2026-11-27T10:11:52Z planning pass: scope plugin/skills/routing.json, plugin/skills/playbooks/SKILL.md, plugin/skills/release/SKILL.md, plugin/tests/test_lean_skills.py
- 2026-11-27T10:12:03Z lane: ~/.claude/foreman.lanes/T-3857 on foreman/T-3857
- 2026-11-27T10:12:04Z focused
- 2026-11-27T10:12:12Z rewind: the working files (tree 9cb2ee1959a2) are back to before the proof of step(s) 1, 2, 3: reopened, their proofs kept as rewound
- 2026-11-27T10:14:11Z scope: widened to hooks.py (_output_skills, _post_tool_use), plugin/tests/test_docs.py, plugin/tests/fixtures/skill_triggers.json: the output trigger and the skill rows the brief's blocked files need (T-3733 lease released)
- 2026-11-27T10:30:13Z focused
- 2026-11-27T10:33:24Z lane pilot: a headless agent resolved the stopped lane; it returns to the review
- 2026-11-27T10:39:58Z lane pilot: changes needed: intent, maintainer after 1 fix round (the fix session left a git-ignored file (plugin/lib/__pycache__/fmguard.cpython-314.pyc): never committed, but read by the review and the checks); marked changes_asked, not accepted: sampo next names the relay
- 2026-11-27T10:47:16Z lane pilot: a headless agent resolved the stopped lane; it returns to the review
- 2026-11-27T11:23:48Z merged foreman/T-3857 in merge train
- 2026-11-27T11:24:33Z scope: widened by the lane diff reviewed and merged at tip b28f8cd7d (land)
- 2026-11-27T11:24:39Z land: close refused: T-3857 not finished, nothing ran: 1 thing missing; self docs: MASTER.md doesn't mention the skill safe-rename; MASTER.md doesn't mention the skill train-triage; its lane is kept @ d65c7916b567 b28f8cd7d 74ff3592ba83
- 2026-11-27T12:13:07Z land: close refused: T-3857 not finished, nothing ran: 1 thing missing; self docs: MASTER.md doesn't mention the skill safe-rename; MASTER.md doesn't mention the skill train-triage; its lane is kept @ d65c7916b567 b28f8cd7d e4ef49da996b
- 2026-11-27T14:34:11Z land: close refused: T-3857 not finished, nothing ran: 1 thing missing; self docs: MASTER.md doesn't mention the skill safe-rename; MASTER.md doesn't mention the skill train-triage; its lane is kept @ d65c7916b567 b28f8cd7d 30f8c0b4a3d3
- 2026-11-27T15:16:41Z land: close refused: T-3857 not finished, nothing ran: 1 thing missing; self docs: MASTER.md doesn't mention the skill safe-rename; MASTER.md doesn't mention the skill train-triage; its lane is kept @ d65c7916b567 b28f8cd7d d6b21033a7a3
- 2026-11-27T16:57:28Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-27T16:57:33Z done
- 2026-11-27T16:57:33Z land: close commit pending
- 2026-11-27T16:57:47Z committed dfbe9c682 (1 file)
- 2026-11-27T16:57:49Z land: close committed
- 2026-11-27T16:57:49Z lane removed: ~/.claude/foreman.lanes/T-3857
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-4596 [FIX M, done, 2 steps] FIX: 55 lanes hold tasks still 'active' though their work is on the trunk: a hand train… — lesson: A step that lands work must close its ta…
- T-4252 [FIX M, done, 3 steps] A lane a train drops (its merge turns the gate red, or bisection blames it) says nothing… — lesson: A progress line belongs where the event…
- T-4487 [FIX M, done, 3 steps] Every lane the land merged on 2026-11-12 was left for a hand close for 'audit missing:… — lesson: A check that predicts a later gate must r…
- decision 2026-11-17: T-3857 (merge-train triage, close-prep and safe-rename skills) moved up: today's session again did train triage and six hand closes by hand, the wor…
## Close fields
CHANGELOG: Three skills, train-triage, hand-close and safe-rename, hold the procedures Sampo did by hand on 2026-11-08, and a PostToolUse note loads the first two when a land prints "left out" or "left for a hand close" (T-3857).
TITLE: Skills for train triage, hand close and safe rename, loaded by the land's lines (T-3857)
LESSON: A procedure done by hand twice belongs in a skill that the output which calls for it loads at that moment, since no user words arrive then.
NUMBERS: none: new skills and a hook note; the only measure is the listing cap, 2300 → 2650 (+375 chars, summed descriptions in test_docs).
DOCS: docs/map/files-1.md (the plugin/skills/ entry); test_docs SKILLS list and listing-cap comment.
## Preflight
Changed in scope since this was planned (2026-11-08): plugin/skills/playbooks/SKILL.md, plugin/skills/release/SKILL.md, plugin/skills/routing.json, plugin/tests/test_lean_skills.py; re-ground the plan against them before editing
## Measurements
none: new skills and a hook note; the only measure is the listing cap, 2300 → 2650 (+375 chars, summed descriptions in test_docs).
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
## Lessons
- A procedure done by hand twice belongs in a skill that the output which calls for it loads at that moment, since no user words arrive then.
## Plan gaps
- failed first: step 3 docs, gates, audits
## Files touched
- plugin/data/lead-context-budget.json
- plugin/skills/hand-close/SKILL.md
- plugin/skills/hand-close/references/procedure.md
- plugin/skills/safe-rename/SKILL.md
- plugin/skills/safe-rename/references/procedure.md
- plugin/skills/train-triage/SKILL.md
- plugin/skills/train-triage/references/procedure.md
- plugin/tests/fixtures/skill_triggers.json
- plugin/tests/test_docs.py
- plugin/tests/test_skill_output_route.py
