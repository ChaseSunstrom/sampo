---
id: T-6229
type: FIX
tier: S
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-23T06:31:34Z
updated: 2026-11-23T07:03:07Z
asked: derived
builder_model: haiku
base: 542a38fa71344ce1d874a5f78f51b6b4aae99ef4
base_tree: e50a7602e0dec86716165f17bc8576540facf56b
predict_minutes: 20
predict_attempts: 1
plan0_at: 2026-11-23T06:32:07Z
plan0_scope: []
pilot_for: 2026-11-23T06:54:03Z
review_tree: 30e7ad8a7240
pilot_tip: 998f780b0cbf6864203a98c8b172be80a71d36bd
pilot_ok: [adversary:998f780b0cbf6864203a98c8b172be80a71d36bd]
changes_asked: lane-pilot
changes_asked_at: 2026-11-23T06:46:57Z
changes_asked_tree: 2c0d4506387a
pilot_done_for: 2026-11-23T06:54:03Z
pilot_done_tip: 998f780b0cbf6864203a98c8b172be80a71d36bd
pilot_outcome: changes
builder_returned: 2026-11-23T06:54:03Z
reviewed_tip: 998f780b0cbf6864203a98c8b172be80a71d36bd
ptier: small
ptier_why: claimed S
accepted_tip: 998f780b0cbf6864203a98c8b172be80a71d36bd
accepted_at: 1795416936.5
lane_stop: merged 2026-11-23T07:02:37Z
verified: strong
unproven: [meaning]
---
# Pilot fix rounds can never edit a lane under ~/.claude: fix_rules denies Edit/Write on…
## Raw request
> Pilot fix rounds can never edit a lane under ~/.claude: fix_rules denies Edit/Write on ~/.claude/** and a deny wins over the lane allow, so every Edit fails 'File is in a directory that is denied by your permission settings' (T-6226's fixer answer, kept by T-6194); that is why 0 of 12 fix rounds tonight committed. The fix session takes the resolver's path (pilotsig._permission_mode, T-5889): for a lane under a Claude folder, bypassPermissions only when _guard_denies just saw Sampo's guard refuse an outside write, the plugin dir and the lane env so the guard holds it to the lane, no shell, no network; the ~/.claude/** deny becomes the specific sensitive paths (settings, plugins, projects, Sampo state, the main checkout's .git), never the lane
## Interpretation
Reading 1 (chosen): lanepilot.fix_rules (~711) puts `Edit(~/.claude/**)` and `Write(~/.claude/**)` in the deny list. This repo, and so every lane (main/.claude/worktrees/agent-*), lives under ~/.claude, and a deny wins over the lane allow, so the fix session can edit nothing. T-6226's fixer said so verbatim, and it explains 0 of 12 fix rounds committing tonight. Claude Code's own sensitive-path rule for Claude folders also refuses edits there under acceptEdits and dontAsk; T-5889 probed this for the resolver. So fix_argv takes the resolver's proven path (pilotsig._permission_mode / _guard_denies / _claude_env with core.HEADLESS_ENV and core.PILOT_LANE_ENV, plus --plugin-dir so Sampo's guard loads). For a lane under a Claude folder that means bypassPermissions, but only after _guard_denies saw the guard refuse an outside write just now; otherwise it keeps dontAsk and fails as today. The broad ~/.claude/** deny is replaced by specific denies: ~/.claude/settings*.json, ~/.claude/plugins/**, ~/.claude/projects/**, Sampo's state dir, every .git, the CONFIG_NAMES. The tools stay FIX_TOOLS (no Bash), with no web and no MCP. Reading 2: move lanes out of ~/.claude. Ruled out: it is a cross-cutting layout change for every lane.
## Assumptions (confidence)
## Acceptance criteria
- [x] a fix session for a lane under a Claude folder runs bypassPermissions with the plugin dir and lane env only when the guard probe refused an outside write, else dontAsk; its deny list keeps every .git, config names, settings, plugins, projects and Sampo state but no rule that covers the lane; no Bash, no web, no MCP — verify with `python3 plugin/tests/run.py test_lanepilot_fix -k FixInClaudeFolder`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: pilotsig._permission_mode(lane, plugin, agent) and _claude_env, which already run the resolver in bypass bounded by the guard. fix_argv calls them and adds --plugin-dir and the env, keeping its allow/deny lists minus the broad home deny. Likely outcome: fix rounds edit the lane, and the guard refuses anything outside it. Fails if the guard does not load in the fix session, so the _guard_denies probe gates bypass, as for the resolver. 2) A Sampo-side file-edit proxy (the fixer outputs a patch, the pilot applies it). Fails because it is a larger new mechanism and duplicates the resolver path. 3) Do less: drop only the ~/.claude/** deny under dontAsk. Fails because Claude Code's own sensitive-path rule still refuses edits under ~/.claude (T-5889's probe). Choice 1 (85%).
## Risks and rollback
## Execution prompt
## Steps
1. [x] test-first: FixInClaudeFolder (argv mode and flags for a lane under a fake ~/.claude with the probe true and false, deny list never matching the lane path, tools unchanged) red on trunk
2. [x] lanepilot.py fix_rules and fix_argv: pilotsig._permission_mode, _claude_env and --plugin-dir; the broad home deny replaced by the specific sensitive paths; adversary self-review in LENSES; docs line
## Resume here
<!-- auto -->
- 2026-11-23T06:49:46Z step 1/2: test-first: FixInClaudeFolder (argv mode and flags for a lane under a fake ~/.claude with the probe true and false, deny list never matching the lane path, tools unchanged) red on trunk
- git: worktree-agent-ae115e4a561f1e88e; 1 uncommitted: plugin/tests/test_lanepilot_fix.py
- touched since last checkpoint: plugin/lib/sampo/lanepilot.py, plugin/tests/test_claude_gate.py, plugin/tests/test_lanepilot_fix.py
## Docs impact
none: the _claude_walls docstring states the rule
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanepilot_fix -k FixInClaudeFolder` → ✗ exit 1 · Ran 5 tests in 4.2s (1 jobs, 16 at a time; slowest: FixInClaudeFolder 1s; cpu 3.9 s) / FAILED (1 classes: test_lanepilot_fix.FixInClaudeFolder) [ran] [tree 6091153eed97] [world c30dcdb9a4] (2026-11-23T06:33:01Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot_fix -k FixInClaudeFolder` → exit 0 · Ran 5 tests in 1.9s (1 jobs, 16 at a time; slowest: FixInClaudeFolder 1s; cpu 1.6 s) / OK [ran] [tree 221ed90c83e2] [world c30dcdb9a4] (2026-11-23T06:33:28Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot_fix test_lanepilot --deadline 500` → ✗ exit 1 · Ran 338 tests in 52.8s (246 jobs, 16 at a time; slowest: LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, LastLineReaders.test_every_last_line_reader_is_named_with_its_proof 5s, Unparsed 5s; cpu 255.8 s; waited 33 s of 53 s wall for a slot (63%), 233 s summed over jobs) / FAILED (1 classes: test_lanepilot_fix.Argv.test_edit_and_write_are_scoped_to_the_lane_and_the_git_dirs_and_home_claude_are_denied) [ran] [tree 221ed90c83e2] [world c30dcdb9a4] (2026-11-23T06:34:24Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot_fix -k Argv` → exit 0 · Ran 7 tests in 2.9s (7 jobs, 16 at a time; slowest: Argv.test_argv_runs_in_the_lane_with_the_drive_task_a_cap_and_no_push_merge_or_close 2s, Argv.test_argv_denies_the_credentials_the_network_and_mcp 2s, Argv.test_argv_has_the_launcher_hardening_of_the_reviewers_and_ideas 2s; cpu 11.8 s) / OK [ran] [tree ab986e219280] [world c30dcdb9a4] (2026-11-23T06:34:31Z)
- (step 2) `python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 146 tests in 17.4s (42 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 6s, DocsProof 2s, DocsImpactResolve 2s; cpu 29.1 s); 6 more green in the cache / OK [ran] [tree ab986e219280] [world c30dcdb9a4] (2026-11-23T06:34:51Z)
- (step 2) `python3 plugin/tests/run.py test_run -k EnvClassified` → exit 0 · Ran 1 tests in 1.1s (1 jobs, 16 at a time; slowest: EnvClassified 0s; cpu 0.9 s) / OK [ran] [tree ab986e219280] [world c30dcdb9a4] (2026-11-23T06:34:53Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree ab986e219280] (2026-11-23T06:36:13Z)
- (step 3) `python3 plugin/tests/run.py test_lanepilot_fix -k FixInClaudeFolder` → ✗ exit 1 · Ran 9 tests in 6.7s (1 jobs, 16 at a time; slowest: FixInClaudeFolder 3s; cpu 5.9 s) / FAILED (1 classes: test_lanepilot_fix.FixInClaudeFolder) [ran] [tree 04aca5844f73] [world c30dcdb9a4] (2026-11-23T06:40:12Z)
- (step 3) `python3 plugin/tests/run.py test_lanepilot_fix --deadline 500` → exit 0 · Ran 118 tests in 60.3s (77 jobs, 16 at a time; slowest: DriverNames 5s, LoopExits 5s, Exhausted 5s; cpu 132.6 s; waited 35 s of 60 s wall for a slot (59%), 427 s summed over jobs; left free slots to others: a priority run 1 s of 60 s wall) / OK [ran] [tree a1e6901dff58] [world c30dcdb9a4] (2026-11-23T06:41:34Z)
- (step 3) `python3 plugin/tests/run.py test_lanepilot -k Argv` → exit 0 · Ran 7 tests in 7.2s (7 jobs, 16 at a time; slowest: Argv.test_a_claude_that_refuses_the_agent_is_run_again_with_the_plain_argv 2s, Argv.test_the_session_has_no_bash_at_all 2s, Argv.test_argv_runs_in_the_lane_with_the_drive_task_a_cap_and_no_push_merge_or_close 2s; cpu 13.0 s) / OK [ran] [tree a1e6901dff58] [world c30dcdb9a4] (2026-11-23T06:41:43Z)
- (step 3) `python3 plugin/tests/run.py test_claude_gate --deadline 500` → exit 0 · Ran 116 tests in 45.4s (20 jobs, 16 at a time; slowest: ClaudeGate.test_each_backstop_gates_itself 27s, ClaudeGate.test_every_claude_start_path_is_gated 26s, UserDeclaredWorker 3s; cpu 81.4 s); 1 more green in the cache / OK [ran] [tree a1e6901dff58] [world c30dcdb9a4] (2026-11-23T06:42:29Z)
- (step 3) `python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 85 tests in 42.6s (21 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 17s, DocsProof 4s, DocsImpactResolve 4s; cpu 42.1 s; waited 10 s of 43 s wall for a slot (22%), 94 s summed over jobs); 67 more green in the cache / OK [ran] [tree a1e6901dff58] [world c30dcdb9a4] (2026-11-23T06:43:17Z)
- (step 3) `python3 plugin/tests/run.py test_run -k EnvClassified` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: EnvClassified 0s; cpu 1.3 s) / OK [ran] [tree a1e6901dff58] [world c30dcdb9a4] (2026-11-23T06:43:20Z)
- (step 3) `python3 plugin/tests/run.py test_claude_gate --deadline 500` → exit 0 · Ran 117 tests in 43.2s (21 jobs, 16 at a time; slowest: ClaudeGate.test_each_backstop_gates_itself 29s, ClaudeGate.test_every_claude_start_path_is_gated 29s, UserDeclaredWorker 3s; cpu 83.2 s) / OK [ran] [tree 2c0d4506387a] [world c30dcdb9a4] (2026-11-23T06:45:09Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree 2c0d4506387a] (2026-11-23T06:45:20Z)
- (step 3) `python3 plugin/tests/run.py test_lanepilot_fix --deadline 500` → exit 0 · Ran 118 tests in 61.6s (93 jobs, 16 at a time; slowest: Hardened 8s, OneRound 8s, SpendCap 7s; cpu 138.3 s; waited 31 s of 62 s wall for a slot (50%), 313 s summed over jobs; left free slots to others: a priority run 2 s of 62 s wall) / OK [ran] [tree 2c0d4506387a] [world c30dcdb9a4] (2026-11-23T06:46:12Z)
- (step 3) `python3 plugin/tests/run.py test_lanepilot -k Argv` → exit 0 · Ran 7 tests in 6.2s (7 jobs, 16 at a time; slowest: Argv.test_argv_has_the_launcher_hardening_of_the_reviewers_and_ideas 2s, Argv.test_a_claude_that_refuses_the_agent_is_run_again_with_the_plain_argv 2s, Argv.test_edit_and_write_are_scoped_to_the_lane_and_the_git_dirs_and_home_claude_are_denied 2s; cpu 13.0 s) / OK [ran] [tree 2c0d4506387a] [world c30dcdb9a4] (2026-11-23T06:46:19Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 2c0d4506387a] (2026-11-23T06:47:23Z)
- (step 3) `python3 plugin/tests/run.py test_lanepilot_fix --deadline 500` → exit 0 · Ran 119 tests in 92.1s (90 jobs, 16 at a time; slowest: LoopExits 5s, Rereview 4s, DriverNames 4s; cpu 138.4 s; waited 68 s of 92 s wall for a slot (74%), 733 s summed over jobs; left free slots to others: a priority run 17 s of 92 s wall) / OK [ran] [tree 30e7ad8a7240] [world c30dcdb9a4] (2026-11-23T06:52:08Z)
- (step 3) `python3 plugin/tests/run.py test_claude_gate --deadline 500` → exit 0 · Ran 117 tests in 92.2s (21 jobs, 16 at a time; slowest: ClaudeGate.test_every_claude_start_path_is_gated 32s, ClaudeGate.test_each_backstop_gates_itself 29s, UserDeclaredWorker 3s; cpu 91.2 s; waited 74 s of 92 s wall for a slot (80%), 517 s summed over jobs; left free slots to others: a priority run 23 s of 92 s wall) / OK [ran] [tree 30e7ad8a7240] [world c30dcdb9a4] (2026-11-23T06:53:42Z)
- (step 3) `python3 plugin/tests/run.py test_lanepilot -k Argv` → exit 0 · Ran 7 tests in 9.0s (7 jobs, 16 at a time; slowest: Argv.test_a_claude_that_refuses_the_agent_is_run_again_with_the_plain_argv 2s, Argv.test_the_session_has_no_bash_at_all 2s, Argv.test_argv_runs_in_the_lane_with_the_drive_task_a_cap_and_no_push_merge_or_close 2s; cpu 12.3 s; waited 7 s of 9 s wall for a slot (76%), 22 s summed over jobs) / OK [ran] [tree 30e7ad8a7240] [world c30dcdb9a4] (2026-11-23T06:53:52Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree 30e7ad8a7240] (2026-11-23T06:55:15Z)
- (audit intent) `lead read the whole diff at 998f780b (fix_rules walls, _fix_mode probe, _fix_session_env = the probe's env, fix_argv plugin dir, glob widening); the pilot's intent lens at this tip gave no finding text; its earlier point (mocked probe) is answered: the live proof is the first real fix round after landing, run by the lead; adversary passed at this tip` → ok [tree 30e7ad8a7240] (2026-11-23T06:55:34Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot_fix -k FixInClaudeFolder` → exit 0 · Ran 10 tests in 4.1s (1 jobs, 16 at a time; slowest: FixInClaudeFolder 3s; cpu 3.6 s) / OK [ran] [tree 56dbc94ffbe1] [world c30dcdb9a4] (2026-11-23T07:02:52Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 998f780b0)` → as recorded before the merge, after lane tip 998f780b0 [tree 56dbc94ffbe1] (2026-11-23T07:02:52Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 998f780b0)` → as recorded before the merge, after lane tip 998f780b0 [tree 56dbc94ffbe1] (2026-11-23T07:02:52Z)
- (audit self) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 998f780b0)` → as recorded before the merge, after lane tip 998f780b0 [tree 56dbc94ffbe1] (2026-11-23T07:02:52Z)
## Log
- 2026-11-23T06:31:34Z created
- 2026-11-23T06:31:54Z set tier=S, type=FIX, priority=urgent
- 2026-11-23T06:31:59Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6229.builder.md
- 2026-11-23T06:32:07Z focused
- 2026-11-23T06:32:07Z predicted from its closes: 20 min, 1 attempt(s)
- 2026-11-23T06:36:46Z lane pilot: changes needed: adversary after 1 fix round (the fix session made no commit (it changed nothing): The fix for T-6229 is not made. My one edit to `plugin/lib/sampo/lanepilot.py` was refused because the permission settings deny edits to that directory. I changed nothing, ran no tests and made no commi
- 2026-11-23T06:45:22Z lane pilot: tip moved during review (lane was at 9addde376ec9, now 9addde376ec9); nothing accepted, rerun the pilot
- 2026-11-23T06:48:50Z lane pilot: changes needed: intent after 1 fix round (the fix session made no commit (it changed nothing): Final answer for T-6229 fix round 1: I made no edits, so both review findings are still open.The harness denied every Edit call, because this lane's worktree sits under `~/.claude`. I tried absolute and re
- 2026-11-23T06:54:03Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, lenses
- 2026-11-23T07:02:37Z merged worktree-agent-ae115e4a561f1e88e in merge train
- 2026-11-23T07:02:55Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T07:02:58Z done
- 2026-11-23T07:02:58Z land: close commit pending
- 2026-11-23T07:03:06Z committed 3ffb7a314 (1 file)
- 2026-11-23T07:03:07Z land: close committed
- 2026-11-23T07:03:07Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-ae115e4a561f1e88e
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5889 [SECURITY M, active, 4 steps] Headless pilot runs can't edit any file in this repo: claude -p runs with --permission-mode acceptEdits, and the whole repo lives un…
- T-6194 [FIX M, done, 3 steps] Pilot fix rounds never produce a reviewable commit tonight (0 of 9): 4 'made no commit (it changed nothing)' with the fixer's answer discar…
- T-6158 [FEATURE M, active, 3 steps] Sampo does a builder's bookkeeping, so the builder only reads, edits and runs tests. (1)…
- decision 2026-11-22: T-5547 round 6 converges on two variable classes: a Sampo-specific state variable set in assignment shape anywhere in the command text (quotes, bodi…
- similar past tasks were M: consider --tier M
## Close fields
CHANGELOG: Pilot fix rounds start in a lane under ~/.claude even when a sibling entry has a glob character in its name, denied by a widened pattern (T-6229)
TITLE: Glob-named Claude folder siblings get a covering deny (T-6229)
LESSON: A deny rule must cover what it names: widen a glob-looking name to a wildcard pattern rather than refusing, and refuse only when the wider pattern would cover the lane itself.
NUMBERS: none: a correctness fix; test counts unchanged (119, 117, 7, all OK)
DOCS: none: the _claude_walls docstring states the rule
LENSES: cost: no new calls, a glob check per sibling entry at round start; error: an unmatched or clashing name raises OSError, so no fix session starts (fails closed); races: listing is taken once at round start, siblings created later are not walled; test: test_a_glob_sibling_whose_pattern_matches_the_lanes_own_path_refuses fails without the change (the old code raised for any glob name, so the covering-deny test fails too); input: sibling names under the Claude folder are untrusted, and their glob characters are widened to `*` before going into a deny rule.
## Measurements
none: a correctness fix; test counts unchanged (119, 117, 7, all OK)
## Lessons
- A deny rule must cover what it names: widen a glob-looking name to a wildcard pattern rather than refusing, and refuse only when the wider pattern would cover the lane itself.
## Plan gaps
- failed first: step 1 test-first: FixInClaudeFolder (argv mode and flags for a lane under a fake ~/.claude with the probe…
## Files touched
- plugin/tests/test_lanepilot_fix.py
- plugin/lib/sampo/lanepilot.py
- plugin/tests/test_claude_gate.py
