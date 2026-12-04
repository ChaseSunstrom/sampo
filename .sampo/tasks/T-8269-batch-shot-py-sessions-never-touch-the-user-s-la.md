---
id: T-8269
type: FIX
tier: M
status: done
priority: normal
scope: [plugin/tests/test_bench_family.py, mods/sampo-ui/tools/shot.py, plugin/tests/test_shot.py]
depends_on: []
source: discovered
created: 2026-11-29T23:24:56Z
updated: 2026-12-01T03:20:35Z
asked: derived
batch: [T-3254, T-7092, T-7509, T-8192]
inferred_deps: [T-6342]
inferred_why: T-6342: named in its request
base: cf3e79618ab20b8626c38939343e62e6405e23af
base_tree: e80888cd6be227f1f47d730a88f2ee0a7034fa3a
predict_minutes: 36
predict_attempts: 1
plan0_at: 2026-11-30T19:11:36Z
plan0_scope: [plugin/tests/test_bench_family.py]
builder_model: haiku
review_tree: bc1a3bb2e81b
changes_asked: aa76e4e087f0d77f1
changes_asked_at: 2026-12-01T02:06:14Z
changes_asked_tree: e6367b71f52f
ptier: normal
ptier_why: claimed M; 131 changed lines
verified: ok
unproven: [meaning, typed]
deferred_to: T-9191
deferred_tree: bc1a3bb2e81b
reviewed_tip: 1335af5933dd0e690dd549f5747c0b56155ee805
accepted_tip: 1335af5933dd0e690dd549f5747c0b56155ee805
accepted_at: 1796091225.3
pilot_outcome: accepted
pilot_reason: 
lane_stop: merged 2026-12-01T03:20:26Z
lane_stop_tip: 6d600b3b393af04d957bc8b0b3fdfe2426e1f34d
recoveries: [run_unfinished@2026-12-01T01:50:24Z]
builder_returned: 2026-12-01T02:11:05Z
returned_tip: fcc1aceeb27602300df60f94f837a4bfe18444fe
---
# Batch: shot.py sessions never touch the user's…; lanepilot._accept asks breaker.stage fo…; Worktree lane for T-6342 is …
## Raw request
> T-3254: shot.py sessions never touch the user's settings: start uses its own settings file (a /model typed in a shot rewrote ~/.claude/settings.json's model, T-3163) and turns the installed foreman-ui plugin off so --plugin-dir shows the worktree's mod, not main's
> T-7092: FIX: lanepilot._accept asks breaker.stage for a project from c.find_project(main), which is None when main has none; the stage then fails before the accept runs. Give the land stage a null deadline when there is no project, or refuse with the reason.
> T-7509: FIX: worktree lane for T-6342 is 7418 commits and 8657 files ahead of main (main lacks plugin/skills and lead-context-budget.json); find why the lane base diverged before any land merges it
> T-8192: FIX: find why test_bench_family.Versions and the test_exam LeanKindGate* classes go red on the bare base (a date or old-output flake, T-5413): reproduce on a5f7e2086 in a worktree, then fix the cause, not the base-red rule
## Interpretation
Reading 1: do T-3254, T-7092, T-7509, T-8192 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-8269. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [x] T-3254: shot.py sessions never touch the user's settings: start uses its own settings file (a… works
- [x] T-7509: Worktree lane for T-6342 is 7418 commits and 8657 files ahead of main (main lacks… works
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_evolve.py, plugin/tests/test_relate.py, plugin/tests/test_session_fixes.py, plugin/tests/test_suite_hygiene.py, docs/map/ops-2.md.
## Execution prompt
## Steps
1. [x] T-3254: shot.py sessions never touch the user's settings: start uses its own settings file (a…
2. [x] T-7509: Worktree lane for T-6342 is 7418 commits and 8657 files ahead of main (main lacks…
## Resume here
<!-- auto -->
- 2026-11-30T19:19:51Z step 3/3: T-8192: FIX: find why test_bench_family.Versions and the test_exam LeanKindGate* classes go red…
- git: foreman/T-8269; 2 uncommitted: mods/sampo-ui/tools/shot.py, plugin/tests/test_shot.py
- touched since last checkpoint: plugin/tests/test_shot.py, mods/sampo-ui/tools/shot.py
- failures met: sed: -e expression #0, char 0: unknown command: ','; 0 merge t-0: fix: the lane pilot's judge of declined findings never runs: --agent sampo:f…
## Docs impact
none: the --settings help text in shot.py is updated
## Verification evidence
- (step 1) `python3 -m unittest discover -s plugin/tests -p test_shot.py` → exit 0 · started fmui (10x5) in . / started fmui (10x5) in . [ran] [tree 7e85d74c2469] [world c30dcdb9a4] (2026-11-30T19:14:02Z)
- (step 1) `python3 -m unittest discover -s plugin/tests -p test_shot.py` → OK, 23 tests (2026-11-30T19:14:07Z)
- (ac 1) `python3 -m unittest discover -s plugin/tests -p test_shot.py` → OK, 23 tests (2026-11-30T19:14:08Z)
- (step 2) `git merge-base --is-ancestor f17d058778a8d7c24e3772b7c663ae749f04a703 foreman/build && test $(git rev-list --count f17d058778a8d7c24e3772b7c663ae749f04a703..foreman/T-6342) -le 20` → exit 0 · (no output) [ran] [tree 7e85d74c2469] [world c30dcdb9a4] (2026-11-30T19:18:40Z)
- (ac 2) `git merge-base --is-ancestor f17d058778 foreman/build` → base on trunk; 9 lane commits (2026-11-30T19:18:41Z)
- (step 2) `git merge-base --is-ancestor f17d058778 foreman/build` → base on trunk (2026-11-30T19:18:41Z)
- (step 1) `python3 -m unittest discover -s plugin/tests -p test_shot.py` → exit 0 · started fmui (10x5) in . / started fmui (10x5) in . [ran] [tree 7e85d74c2469] [world c30dcdb9a4] (2026-11-30T19:22:27Z)
- `python3 -m unittest discover -s plugin/tests -p test_shot.py` → ✗ exit 1 · started fmui (10x5) in . / started fmui (10x5) in . (start tree + this task's tests) [ran] [tree 7e85d74c2469] [world c30dcdb9a4] (2026-11-30T19:24:20Z)
- `python3 -m unittest discover -s plugin/tests -p test_shot.py` → exit 0 · started fmui (10x5) in . / started fmui (10x5) in . [ran] [tree 7e85d74c2469] [world c30dcdb9a4] (2026-11-30T19:24:20Z)
- (step 1) `python3 -m unittest discover -s plugin/tests -p test_shot.py` → exit 0 · started fmui (10x5) in . / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-2808920-x2hpdfc0/.runlock' mode='w' encoding='UTF-8'> [ran] [tree 058755bef62f] [world c30dcdb9a4] (2026-11-30T19:30:03Z)
- (step 1) `python3 -m unittest discover -s plugin/tests -p test_shot.py` → exit 0 · started fmui (10x5) in . / <sys>:0: ResourceWarning: unclosed file <_io.TextIOWrapper name='/tmp/fmfork-3208991-koughr2b/.runlock' mode='w' encoding='UTF-8'> [ran] [tree f82cfc877756] [world c30dcdb9a4] (2026-11-30T19:37:40Z)
- (audit intent) `fm-reviewer pass 2 (read-only) on the fixed diff` → clean after fixes: the off set covers sampo-ui@sampo, sampo-ui@foreman, foreman-ui@foreman; the criterion reads /model-only; T-7092 and T-8192 moved out by logged decisions [tree f82cfc877756] (2026-11-30T19:37:54Z)
- (audit adversary) `fm-reviewer passes 1 and 2 (read-only)` → found and fixed with tests: split /mo, Ctrl-A prefix hiding /model, unquoted --model, kill before a bad --settings, MOD unquoted; left: the copied --settings file in a temp folder, captured to T-8415 [tree f82cfc877756] (2026-11-30T19:37:54Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree c366aea1836d] (2026-11-30T19:50:32Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 3fbbc21542b8] (2026-11-30T19:52:08Z)
- (audit intent) `fm audit run (findings deferred to T-9035)` → ok [tree 3fbbc21542b8] (2026-11-30T19:52:08Z)
- (audit adversary) `fm audit run (findings deferred to T-9035)` → ok [tree 3fbbc21542b8] (2026-11-30T19:52:09Z)
- (step 1) `python3 plugin/tests/run.py test_shot` → exit 0 · Ran 27 tests in 37.6s (16 jobs, 14 at a time; slowest: FullPage.test_full_shoots_every_frame_the_poster_and_every_view_whole 8s, FullPage.test_full_is_the_whole_page_whatever_the_viewport 4s, FullPage.test_the_viewport_stops_at_the_fold_and_height_moves_the_fold 3s; cpu 28.1 s; waited 18 s of 38 s wall for a slot (48%), 158 s summed over jobs; left free slots to others: a priority run 5 s of 38 s wall); 4 more green in the cache / OK [ran] [tree 2b2cf51e5c1a] [world c30dcdb9a4] (2026-12-01T01:56:39Z)
- (step 2) `python3 plugin/tests/run.py test_rename_scan` → exit 0 · Ran 24 tests in 32.8s (13 jobs, 14 at a time; slowest: RenameScan.test_no_fm_only_command_regex 10s, RenameScan.test_no_library_code_hardcodes_the_old_mirror_name 7s, RenameScan.test_user_visible_foreman_only_goes_down 2s; cpu 29.3 s; waited 20 s of 33 s wall for a slot (62%), 59 s summed over jobs) / OK [ran] [tree 2b2cf51e5c1a] [world c30dcdb9a4] (2026-12-01T01:57:13Z)
- (step 1) `python3 plugin/tests/run.py test_shot` → exit 0 · Ran 15 tests in 27.1s (14 jobs, 14 at a time; slowest: FullPage.test_full_shoots_every_frame_the_poster_and_every_view_whole 7s, FullPage.test_full_is_the_whole_page_whatever_the_viewport 4s, FullPage.test_the_viewport_stops_at_the_fold_and_height_moves_the_fold 2s; cpu 23.2 s; waited 12 s of 27 s wall for a slot (45%), 81 s summed over jobs); 17 more green in the cache / OK [ran] [tree db7fe6fbb0b6] [world c30dcdb9a4] (2026-12-01T02:08:31Z)
- (step 2) `python3 plugin/tests/run.py test_rename_scan` → exit 0 · Ran 15 tests in 22.1s (12 jobs, 14 at a time; slowest: RenameScan.test_no_fm_only_command_regex 11s, RenameScan.test_no_library_code_hardcodes_the_old_mirror_name 8s, RenameScan.test_user_visible_foreman_only_goes_down 2s; cpu 28.9 s; waited 10 s of 22 s wall for a slot (45%), 31 s summed over jobs); 9 more green in the cache / OK [ran] [tree db7fe6fbb0b6] [world c30dcdb9a4] (2026-12-01T02:08:54Z)
- `python3 plugin/tests/run.py test_shot` → exit 0 · reused: the same command passed on this tree and world at 2026-12-01T02:08:31Z [ran] [tree db7fe6fbb0b6] [world c30dcdb9a4] (2026-12-01T02:10:15Z)
- (audit intent) `fm-reviewer, two passes (intent, adversary, edge); round 1 fixes re-reviewed in pass 2; round 3 (control-key rule) self-reviewed, no fresh pass` → the CHANGELOG bullet now says what keys refuses, as shipped [tree db7fe6fbb0b6] (2026-12-01T02:10:15Z)
- (audit adversary) `fm-reviewer, two passes (intent, adversary, edge); round 1 fixes re-reviewed in pass 2; round 3 (control-key rule) self-reviewed, no fresh pass` → DEL, backspace and cursor keys edit an earlier call's text, so keys refuses every control character; a command can only be typed by one checked call (test_keys_refuses_a_settings_command_that_editing_keys_would_make) [tree db7fe6fbb0b6] (2026-12-01T02:10:15Z)
- (audit edge) `fm-reviewer, two passes (intent, adversary, edge); round 1 fixes re-reviewed in pass 2; round 3 (control-key rule) self-reviewed, no fresh pass` → the settings file is read in a with-block; the rename scan's allowlist entries have a stated reason [tree db7fe6fbb0b6] (2026-12-01T02:10:15Z)
- (audit adversary) `fm audit run (claude -p reviewer)` → ok [tree db7fe6fbb0b6] (2026-12-01T02:11:52Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree db7fe6fbb0b6] (2026-12-01T02:11:55Z)
- (audit intent) `fm audit run (claude -p reviewer)` → ok [tree bc1a3bb2e81b] (2026-12-01T02:13:41Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree bc1a3bb2e81b] (2026-12-01T02:13:41Z)
- (audit adversary) `fm audit run (findings deferred to T-9191)` → ok [tree bc1a3bb2e81b] (2026-12-01T02:13:42Z)
## Log
- 2026-11-29T23:24:56Z created
- 2026-11-30T19:11:34Z lane: ~/.claude/foreman.lanes/T-8269 on foreman/T-8269
- 2026-11-30T19:11:36Z focused
- 2026-11-30T19:11:36Z predicted from its closes: 36 min, 1 attempt(s)
- 2026-11-30T19:11:52Z focused
- 2026-11-30T19:12:51Z set scope=['plugin/tests/test_bench_family.py', 'mods/sampo-ui/tools/shot.py', 'plugin/tests/test_shot.py']
- 2026-11-30T19:12:52Z scope widened for step 1 (T-3254): the shot harness and its test live in these two files; the step's fix cannot land in test_bench_family.py
- 2026-11-30T19:18:31Z criterion 2 removed: T-7092: lanepilot._accept asks breaker.stage for a project from c.find_project(main), which is… works
- 2026-11-30T19:18:32Z step 2 removed: T-7092: lanepilot._accept asks breaker.stage for a project from c.find_project(main), which is…
- 2026-11-30T19:18:32Z step 2 (T-7092) moved out of this batch: its breaker.stage code exists only on the blocked, unmerged foreman/T-7047; this base's _accept does not call breaker. Logged on T-7092 and linked there (depends_on T-7047)
- 2026-11-30T19:21:44Z step 3 removed: T-8192: FIX: find why test_bench_family.Versions and the test_exam LeanKindGate* classes go red…
- 2026-11-30T19:21:44Z step 3 moved out: T-8192 duplicates T-5413, whose cause fix (train-red classifier, cooldown, base-red shape; T-6681) is on foreman/T-6681 (active, urgent, not on trunk). Repro on base a5f7e2086: Versions OK; LeanKindGate 7/7 OK (214 s, 48 s earlier). No deterministic red found; left to T-6681.
- 2026-11-30T19:21:47Z criterion 3 removed: T-8192: FIX: find why test_bench_family.Versions and the test_exam LeanKindGate* classes go red… works
- 2026-11-30T19:40:44Z done
- 2026-11-30T19:40:55Z committed 7f19721645 (3 files)
- 2026-11-30T19:49:50Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T01:24:13Z left out of a merge train: its merge turns the repo-shape classes red (test_rename_scan.PluginIds)
- 2026-12-01T01:27:07Z land: parked: its merge turns the repo-shape classes red (test_rename_scan.PluginIds)
- 2026-12-01T01:51:50Z scope widened: plugin/tests/test_rename_scan.py: the land's red_after_merge (PluginIds) is the rename scan's producer check; shot.py's old-id settings are a reader-writer (T-3254), so they go on OLD_NS_ALLOWED with the reason
- 2026-12-01T02:01:57Z scope: CHANGELOG.md (its line names the refusal this round widens) and plugin/tests/test_rename_scan.py (the red_after_merge producer scan; shot.py's old-id settings go on its allowlist)
- 2026-12-01T02:08:03Z scope: CHANGELOG.md (its bullet names the keys refusal) and plugin/tests/test_rename_scan.py (the red_after_merge producer scan), both as of the final commit
- 2026-12-01T02:10:30Z done
- 2026-12-01T02:11:05Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T03:20:26Z merged foreman/T-8269 in merge train
- 2026-12-01T03:20:35Z lane removed: ~/.claude/foreman.lanes/T-8269
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-6681 [FIX M, active, 9 steps] Batch: Train smart blame (T-3602) blamed T-365…; FIX: merge train 4 left T-3931 out on a…; test_left_out prints a Resou… — lesson: Mod te…
- T-6711 [FIX M, active, 6 steps] Batch: Breakage ahead: plugin/lib/sampo/budget…; Breakage ahead: plugin/lib/sampo/models…; Breakage ahead: plugin/tests… — lesson: none: …
- T-8418 [FIX M, done, 2 steps] Batch: Merged lanes become hand closes because…; A land leaves merged lanes for a hand c… — lesson: Blob equality proves content, not a fil…
- decision 2026-11-29: [confidence: 60%] T-5413: keep the base-red rule as it stands (a class red on the bare base blames no lane); the base-red root cause (the date/old-o…
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx
## Why not caught
the shot tests did not cover a split /model, a control-character prefix, the legacy plugin ids, or a bad --settings; the reviewer pass found them and tests now do
## Lessons
- T-5413 was marked done in T-6681, but its fix never reached the trunk: check the merge, not the status, before calling a red a dup
## Files touched
- plugin/tests/test_shot.py
- mods/sampo-ui/tools/shot.py
- CHANGELOG.md
- plugin/tests/test_rename_scan.py
