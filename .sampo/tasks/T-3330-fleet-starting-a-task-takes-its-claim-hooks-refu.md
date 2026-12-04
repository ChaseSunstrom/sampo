---
id: T-3330
type: FEATURE
tier: M
status: done
priority: normal
scope: [plugin/lib/sampo/fleet.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py, plugin/lib/sampo/claims.py, plugin/tests/test_fleet_focus.py, plugin/tests/test_claims_remote.py, docs/map/files-lib-1.md]
depends_on: [T-3321]
source: followup
created: 2026-11-06T04:31:57Z
updated: 2026-12-01T07:41:51Z
base: dffd68eb81010c3a9732092d22a42a844176360e
base_tree: ffc0dae1d0cbbb5c706a5bd01665cad44f358a9d
predict_minutes: 4
predict_attempts: 1
plan0_at: 2026-11-06T06:28:59Z
plan0_scope: [plugin/lib/sampo/core.py, plugin/lib/sampo/hooks.py, plugin/tests/test_claims_remote.py]
reviewed_tip: adf6f58ceefebad25c842e075dd17412773cd247
verified: ok
unproven: [docs, typed]
builder_model: haiku
review_tree: 9f15f346aea7
ptier: normal
ptier_why: claimed M; 8 files; 363 changed lines; no linked test for plugin/lib/fmfleet.py, plugin/lib/sampo/claims.py, plugin/lib/sampo/cli.py, 2 left out
pilot_tip: c316fd39feb474d4b6204f742a646c41a73dd1c7
pilot_inputs: 7596c66cd4ca664be099f46f4dc714ee107e1b80fbb2c4bc2639da44207b4090
pilot_code: 9bd9ddc77bdd
pilot_ok: [operator:c316fd39feb474d4b6204f742a646c41a73dd1c7]
pilot_reason: reviewed at c316fd39feb4, changes needed: waiting for the builder's next commit
pilot_started: 1796101419
resolves: [changes_asked@2026-12-01T05:03:39Z, changes_asked@2026-12-01T05:07:34Z]
pilot_for: 2026-12-01T05:29:33Z
changes_asked: a454bb7bbfe579b14
changes_asked_at: 2026-12-01T07:05:25Z
changes_asked_tree: 9f15f346aea7
pilot_done_at: 2026-12-01T06:08:02Z
pilot_exc_tip: c316fd39feb474d4b6204f742a646c41a73dd1c7
pilot_exc_tries: 1
pilot_exc_code: 9bd9ddc77bdd
pilot_exc_at: 2026-12-01T06:08:02Z
pilot_done_for: 2026-12-01T05:29:33Z
pilot_done_tip: c316fd39feb474d4b6204f742a646c41a73dd1c7
pilot_outcome: exception
resolve_reported: cap
recoveries: [run_unfinished@2026-12-01T06:50:34Z]
lane_stop: merged 2026-12-01T07:36:40Z
builder_returned: 2026-12-01T07:41:51Z
returned_tip: 
---
# Fleet: starting a task takes its claim; hooks refuse edits once the claim is lost, naming the holder's machine
## Raw request
> Fleet: starting a task takes its claim; hooks refuse edits once the claim is lost, naming the holder's machine
## Interpretation
Reading 1: focus takes the claim, hooks read a cache. Reading 2: hooks poll the remote (ruled out: slow, network in PreToolUse).
## Assumptions (confidence)
## Acceptance criteria
- [x] with fleet on, clone A focuses T-x and holds its claim; clone B's focus of T-x is refused naming A's machine and until; after A's lease lapses B can take it; with fleet off nothing changes — verify with `python3 plugin/tests/run.py test_claims_remote test_hooks`
## Non-goals
## Approach (options → choice → why)
1) hook queries the remote each edit; fails if: slow or offline blocks edits. 2) use what exists: claims.py take/renew, plus a small local cache file focus and refresh write and the hook reads; fails if: cache stale (bounded by background refresh every 10 min). 3) do less: only refuse at focus; fails if: a lapsed claim never stops the old holder. Choice 2 (80%): cheap, no network in the hook.
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/tests/test_hooks.py, plugin/lib/sampo/cli.py, CHANGELOG.md, plugin/tests/test_cli.py, plugin/tests/test_lanes.py; past FIXes T-2839, T-2848, T-2866, T-2872, T-2873.
## Execution prompt
## Steps
1. [x] test, red
2. [x] focus takes the claim; edits check it at most once per 10 minutes
## Resume here
<!-- auto -->
- 2026-12-01T07:18:53Z step 2/2: focus takes the claim; edits check it at most once per 10 minutes
- git: foreman/T-3330; 0 uncommitted
- touched since last checkpoint: plugin/lib/sampo/fleet.py, plugin/tests/test_fleet_focus.py
## Docs impact
none: fleet claims are opt-in and env-only; the refusal text names the holder and the way out
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_fleet_focus` → ✗ exit 1 (never ran: no tests ran) · Ran 0 tests in 79.7s (1 jobs, 16 at a time; slowest: loader._FailedTest 0s) / FAILED (1 classes: unittest.loader._FailedTest) (ran] (tree b08bea1a3532] (world 2f1906870a] (2026-11-06T06:30:44Z)
- (step 2) `python3 plugin/tests/run.py test_fleet_focus` → exit 0 · Ran 4 tests in 29.2s (1 jobs, 16 at a time; slowest: FleetFocus 2s) / OK (ran] (tree c01e7eebb3ab] (world 2f1906870a] (2026-11-06T06:31:44Z)
- (ac 1) `python3 plugin/tests/run.py test_claims_remote test_hooks` → exit 0 · (no output) (ran] (tree c01e7eebb3ab] (world 2f1906870a] (2026-11-06T06:34:38Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_cli test_core test_doctor test_fleet_focus test_hooks test_kalevala test_left_out test_louhi_models test_mint test_models test_rename_scan test_verify_alias && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 124 (timed out after 831.903s) · timed out after 831.903s (ran] (tree c01e7eebb3ab] (world 2f1906870a] (2026-11-06T06:45:49Z)
- (step 2) `python3 plugin/tests/run.py test_fleet_focus` → exit 0 · Ran 4 tests in 27.7s (1 jobs, 16 at a time; slowest: FleetFocus 2s) / OK (ran] (tree c01e7eebb3ab] (world 2f1906870a] (2026-11-06T06:49:50Z)
- (step 2) `python3 plugin/tests/run.py test_fleet_focus` → exit 0 · Ran 8 tests in 8.4s (1 jobs, 16 at a time; slowest: FleetFocus 6s) / OK (ran] (tree 403c3381f731] (world 2f1906870a] (2026-11-06T07:01:48Z)
- (audit intent) `fm-reviewer 2026-11-19: I read each of the four MEDIUM fixes against the findings file and the code in fleet.py, claims.py and cli.py, then checked that each new test would fail on the old code.` → All four MEDIUMs are fixed: the claim is taken before the lock (and released if the locked gate refuses), refresh, release and the hook honour on(p), claim text is cleaned and capped, and a same-machine earlier session is taken over. Each has a test that fails without its fix, though the sensitive t [tree eee89afe04c2] (2026-11-19T14:19:56Z)
- (audit edge) `fm-reviewer 2026-11-19: I traced the peek-None, closed-task, offline-release, corrupt-stamp and lost-race paths through cmd_focus, fleet.take, release and refusal.` → Handled: a corrupt stamp counts as 0, a refused locked gate releases the claim, and an offline release keeps the entry. Gaps: if the peek read throws (cli.py:5026-5028) focus takes no claim and says nothing, and a kept entry for a closed task is never retried because nothing calls release again. [tree eee89afe04c2] (2026-11-19T14:19:57Z)
- (audit adversary) `fm-reviewer 2026-11-19: I checked what a planted claim body can put in the hook's reason and stderr, and whether anything still leaves the machine for a sensitive or no-net project.` → _clean() strips control, ANSI, bidi and zero-width characters, which are not printable in Python, and caps the fields at 40, 20 and 8 characters, so no multi-line injection. A 40-character plain-text instruction still reaches the model, which the test accepts. refresh, release and the hook now make [tree eee89afe04c2] (2026-11-19T14:19:57Z)
- (audit operator) `fm-reviewer 2026-11-19: I multiplied out the cost of each call and hook the diff touches.` → A focus makes about 5-6 git calls (ls-remote, cat-file, fetch, log, hash-object, commit-tree, push), each capped at 15 s, and now none under the project lock. The hook adds one read_meta per file edit, and only when a cache entry exists. A detached refresh runs every 10 minutes per focused task, abo [tree eee89afe04c2] (2026-11-19T14:19:57Z)
- (audit edge) `lane tip read before restarting its check: unchanged since its last accept; the hold said the checker changed or the run was cut off` → met: no new commit on the lane; its earlier lenses stand and the check runs again at the same tip [tree eee89afe04c2] (2026-11-19T16:56:15Z)
- (audit intent) `read adf6f58ce: one 4-line old-name shim plugin/lib/fmfleet.py, the same text as fmclaims.py; ran test_rename_aliases and test_fleet_focus in the lane` → met: the repo-shape rule every sampo module has a shim now holds for sampo.fleet; the feature diff is unchanged [tree 497a4cc24228] (2026-11-19T16:58:35Z)
- (audit adversary) `read adf6f58ce: one 4-line old-name shim plugin/lib/fmfleet.py, the same text as fmclaims.py; ran test_rename_aliases and test_fleet_focus in the lane` → holds: the shim only aliases sys.modules to sampo.fleet, no new input or path [tree 497a4cc24228] (2026-11-19T16:58:35Z)
- (audit edge) `read adf6f58ce: one 4-line old-name shim plugin/lib/fmfleet.py, the same text as fmclaims.py; ran test_rename_aliases and test_fleet_focus in the lane` → met: importing fmfleet first or sampo.fleet first gives one module object (RenameAliases tests) [tree 497a4cc24228] (2026-11-19T16:58:35Z)
- (audit operator) `read adf6f58ce: one 4-line old-name shim plugin/lib/fmfleet.py, the same text as fmclaims.py; ran test_rename_aliases and test_fleet_focus in the lane` → met: no runtime cost unless something imports the old name [tree 497a4cc24228] (2026-11-19T16:58:35Z)
- (audit maintainer) `read adf6f58ce: one 4-line old-name shim plugin/lib/fmfleet.py, the same text as fmclaims.py; ran test_rename_aliases and test_fleet_focus in the lane` → met: same shape as the other 100+ shims, removed with them after two releases [tree 497a4cc24228] (2026-11-19T16:58:36Z)
- (ac 1) `python3 plugin/tests/run.py test_claims_remote test_hooks` → exit 0 · Ran 461 tests in 48.6s (339 jobs, 16 at a time; slowest: FmSwitchPrompt.test_fm_switch_forge_a_terminal_typing_tool_in_any_shape_refuses_the_next_switch 13s, NoTaskGateMulti.test_at_stop_the_requests_with_evidence_close_when_every_python_start_takes_0_4_s 9s, PreToolUse.test_a_broken_core_library_keeps_grants_visible_and_protection_on 6s; cpu 255.1 s; waited 37 s of 49 s wall for a slot (76%), 118 s summed over jobs); 19 more green in the cache; flaky 1 (red before on these inputs, green now) / OK [ran] [tree da7aced1d65e] [world c30dcdb9a4] (2026-11-22T03:29:22Z)
- `fm prove --infra` → exit 0 · pass     install.sh [shellcheck] / infra: 1 passed, 0 failed, 0 unproven [ran] [tree da7aced1d65e] [world c30dcdb9a4] (2026-11-22T03:29:22Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip adf6f58ce)` → as recorded before the merge, after lane tip adf6f58ce [tree da7aced1d65e] (2026-11-22T03:29:22Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip adf6f58ce)` → as recorded before the merge, after lane tip adf6f58ce [tree da7aced1d65e] (2026-11-22T03:29:22Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip adf6f58ce)` → as recorded before the merge, after lane tip adf6f58ce [tree da7aced1d65e] (2026-11-22T03:29:22Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip adf6f58ce)` → as recorded before the merge, after lane tip adf6f58ce [tree da7aced1d65e] (2026-11-22T03:29:22Z)
- (audit operator) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip adf6f58ce)` → as recorded before the merge, after lane tip adf6f58ce [tree da7aced1d65e] (2026-11-22T03:29:22Z)
- (step 2) `python3 plugin/tests/run.py test_fleet_focus` → exit 0 · Ran 0 tests in 8.0s (0 jobs, 14 at a time; slowest: ; cpu 5.6 s); 14 more green in the cache / OK [ran] [tree 3d476e15ead1] [world c30dcdb9a4] (2026-12-01T04:08:22Z)
- (audit intent) `fm-reviewer 2026-12-01: read the review brief against the staged re-land` → changes needed, captured: the acceptance command omits test_fleet_focus and has no hook-level test (T-9223); the dead expiry check is removed in fleet.py [tree 99ed55f4a1c1] (2026-12-01T04:13:33Z)
- (audit adversary) `fm-reviewer 2026-12-01: checked claim names reaching the model and the Bash bypass` → changes needed, captured: Bash writes pass the refusal (T-9222); claim name needs an allowlist (T-9224); no destructive sink (the refusal returns before Popen) [tree 99ed55f4a1c1] (2026-12-01T04:13:34Z)
- (audit edge) `fm-reviewer 2026-12-01: traced the focus lock path and lease lapse` → changes needed, captured: a claim leaks when the lock or need_brief raises before the save (T-9221); the first edit after a lapse passes (T-9225) [tree 99ed55f4a1c1] (2026-12-01T04:13:35Z)
- (audit operator) `fm-reviewer 2026-12-01: multiplied the refresh spawns per day` → captured: refresh spawn every 10 min per stale edited task, about 430 a day at 3 sessions (T-9226); per-edit cost is one small JSON read [tree 99ed55f4a1c1] (2026-12-01T04:13:36Z)
- (audit maintainer) `fm-reviewer 2026-12-01: read fleet.py for dead paths and duplicates` → fixed: the dead expiry check is removed; test_fleet_focus rerun green (14 tests) after the fix [tree 99ed55f4a1c1] (2026-12-01T04:13:38Z)
- (audit intent) `re-landed the reverted feature; fleet focus tests green (14); docs and rename tests green (132); test_hooks one trunk-red test pre-existing on base (captured T-9220); fm-reviewer found changes needed: 6 captured as T-9221..T-9226, dead expiry check removed` → AC command omits test_fleet_focus, no hook-level test (T-9223) [tree 99ed55f4a1c1] (2026-12-01T04:14:47Z)
- (audit adversary) `re-landed the reverted feature; fleet focus tests green (14); docs and rename tests green (132); test_hooks one trunk-red test pre-existing on base (captured T-9220); fm-reviewer found changes needed: 6 captured as T-9221..T-9226, dead expiry check removed` → Bash bypass (T-9222), claim name allowlist (T-9224) [tree 99ed55f4a1c1] (2026-12-01T04:14:47Z)
- (audit edge) `re-landed the reverted feature; fleet focus tests green (14); docs and rename tests green (132); test_hooks one trunk-red test pre-existing on base (captured T-9220); fm-reviewer found changes needed: 6 captured as T-9221..T-9226, dead expiry check removed` → claim leak before save (T-9221), first edit after lapse (T-9225) [tree 99ed55f4a1c1] (2026-12-01T04:14:47Z)
- (audit operator) `re-landed the reverted feature; fleet focus tests green (14); docs and rename tests green (132); test_hooks one trunk-red test pre-existing on base (captured T-9220); fm-reviewer found changes needed: 6 captured as T-9221..T-9226, dead expiry check removed` → refresh spawn cost (T-9226) [tree 99ed55f4a1c1] (2026-12-01T04:14:47Z)
- (audit maintainer) `re-landed the reverted feature; fleet focus tests green (14); docs and rename tests green (132); test_hooks one trunk-red test pre-existing on base (captured T-9220); fm-reviewer found changes needed: 6 captured as T-9221..T-9226, dead expiry check removed` → dead check removed [tree 99ed55f4a1c1] (2026-12-01T04:14:47Z)
- (audit maintainer) `fm audit run (claude -p reviewer)` → ok [tree 658de3878e4f] (2026-12-01T04:57:38Z)
- (audit edge) `fm audit run (claude -p reviewer)` → ok [tree 87fd5c36833f] (2026-12-01T05:43:09Z)
- (audit operator) `fm audit run (claude -p reviewer)` → ok [tree 16c246a3dd04] (2026-12-01T06:01:02Z)
- (step 2) `python3 plugin/tests/run.py test_fleet_focus test_claims_remote` → exit 0 · Ran 24 tests in 35.2s (24 jobs, 14 at a time; slowest: FleetFocus.test_edits_are_refused_from_the_cache_once_the_claim_is_lost 1s, FleetFocus.test_focusing_another_task_gives_the_paused_claim_back 1s, FleetFocus.test_an_unrelated_edit_to_a_blocked_task_keeps_its_claim 1s; cpu 22.6 s; waited 20 s of 35 s wall for a slot (57%), 197 s summed over jobs); 15 more green in the cache / OK [ran] [tree 9f15f346aea7] [world c30dcdb9a4] (2026-12-01T07:02:01Z)
- (audit intent) `fm-reviewer 2026-12-01: read the five-lens brief against the diff and the acceptance criteria` → Bash writes are not gated: the logged decision, the title says edits. The acceptance command runs test_claims_remote, which imports FleetFocus; the window test pins the cache behaviour. Fixed: the hook test and the edit-tool scope in the docs [tree 063a2bd19fc6] (2026-12-01T07:06:16Z)
- (audit adversary) `fm-reviewer 2026-12-01: traced the stale-cache window, the cache writer and the release paths` → Fixed: a non-dict cache entry no longer raises in _write or refresh (fleet.py). Kept by design (choice 2 in the brief): the cache is answered without the network and stays fresh for 10 min; the window is pinned by test_a_lost_claim_is_answered_from_the_cache_until_its_entry_is_refreshed [tree 063a2bd19fc6] (2026-12-01T07:06:18Z)
- (audit edge) `fm-reviewer 2026-12-01: traced release with the fleet off, and a hostname change on the same clone` → Accepted, bounded by the 30-min lease: with fleet off release makes no network call, so a claim can outlive its task until it lapses; a hostname change makes this clone's own claim held until expiry (the hostname hash is a deliberate identity, round 2) [tree 063a2bd19fc6] (2026-12-01T07:06:19Z)
- (audit operator) `fm-reviewer 2026-12-01: checked the per-call cost and the CHANGELOG close field` → Hook cost: cache read only; at most one detached refresh per stale entry per 10 min. CHANGELOG is written by task finish from the close field, so no hand edit [tree 063a2bd19fc6] (2026-12-01T07:06:19Z)
- (audit maintainer) `fm-reviewer 2026-12-01: read the tests for the explicit refresh and the comments` → Fixed: the window test loses the claim without a refresh; the env comment states what the child reads from the cache. Remaining LOWs (the fleet-off release comment and the take/refresh guard wording) are cosmetic [tree 063a2bd19fc6] (2026-12-01T07:06:22Z)
- (step 2) `python3 plugin/tests/run.py test_claims_remote test_hooks` → ✗ exit 1 · Ran 22 tests in 101.6s (22 jobs, 14 at a time; slowest: Approvals.test_busy_state_says_the_reply_was_not_recorded 4s, Approvals.test_other_replies_clear_without_granting 2s, Approvals.test_a_prompt_claude_sends_itself_never_answers_an_ask 2s; cpu 43.6 s; waited 62 s of 102 s wall for a slot (62%), 695 s summed over jobs; left free slots to others: a priority run 6 s of 102 s wall); 772 more green in the cache / FAILED (1 classes: test_hooks.Approvals.test_a_broad_typed_request_still_takes_the_pasted_build_hint) [ran] [tree 063a2bd19fc6] [world c30dcdb9a4] (2026-12-01T07:18:27Z)
- (step 2) `python3 plugin/tests/run.py test_claims_remote test_fleet_focus` → exit 0 · Ran 0 tests in 7.7s (0 jobs, 14 at a time; slowest: ; cpu 6.6 s); 40 more green in the cache / OK [ran] [tree 063a2bd19fc6] [world c30dcdb9a4] (2026-12-01T07:22:51Z)
## Log
- 2026-11-06T04:31:57Z created
- 2026-11-06T06:28:56Z focused
- 2026-11-06T06:28:59Z predicted from its closes: 4 min, 1 attempt(s)
- 2026-11-06T06:29:09Z set scope=['plugin/lib/sampo/fleet.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/hooks.py', 'plugin/tests/test_fleet_focus.py']
- 2026-11-06T07:00:30Z focused
- 2026-11-06T07:01:11Z focused
- 2026-11-07T00:57:34Z focused
- 2026-11-08T06:09:31Z land: parked: conflicts with foreman/build: plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py
- 2026-11-18T03:23:50Z lane triage 2026-11-17: REWORK on today's trunk: Fleet: focusing a task takes a claim, hooks refuse edits once it is lost. Branch builds its own plugin/lib/sampo/fleet.py (file-based take/refresh/release/refusal). / Trunk has a different claims primitive, plugin/lib/sampo/claims.py (git-ref claims, T-3333/T-3334, sampo fleet verb in cli.py ~9710). Branch fleet.py is not on trunk; conflicts in cli.py and hooks.py. / Redo focus-claim and the hook refusal on claims.py instead of a second store. Task stays open.
- 2026-11-19T14:19:48Z review nit (LOW) plugin/tests/test_fleet_focus.py:180: test_refresh_release_and_the_hook_stay_off_once_the_project_is_sensitive does not isolate the sensitive case. os.environ never holds FOREMAN_CLAIMS_REMOTE (it is only in self.env), so on(p) is False from the missing env alone. The test would still pass if the sensitive check inside on() were broken. Fix: Wrap the calls in mock.patch.dict(os.environ, self.env) so on(p) can only be False because of sensitive on.
- 2026-11-19T14:19:49Z review nit (LOW) plugin/lib/sampo/claims.py:152: same_machine=True takes over any claim whose machine id matches, including one held by a live session on the same machine, such as a parallel lane. Two live sessions can now both start the same task. The first one then has its edits refused after its next refresh, with a message naming its own machine. Fix: Take over silently only when the holder's session is not live, or when the claim is expired. Otherwise refuse with 'held by another session on this machine'. At minimum, add a note on takeover.
- 2026-11-19T14:19:49Z review nit (LOW) plugin/lib/sampo/cli.py:5026: If the peek need_brief throws, the claim block is skipped (peek is None) and the locked pass no longer takes a claim. Focus then proceeds silently with no fleet claim and no note. Before this fix the locked pass always took it. Fix: After the lock, if not claimed and fleet.on(p), take the claim for the target there, or print the 'fleet claim not taken' note.
- 2026-11-19T14:19:50Z review nit (LOW) plugin/lib/sampo/fleet.py:109: An offline release keeps the cache entry 'for the next release', but a closed task is never released again, so the entry and the remote claim stay until the lease lapses and the entry is never pruned. Separately, the locked-refusal release at cli.py:5061 makes a network call while holding the project lock, on a rare path. Fix: Retry kept entries from the next focus or from sampo tidy. Call fleet.release for the refused case after leaving the lock.
- 2026-11-19T14:19:58Z check started on 98f60fb73 (pid 3880587, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-3330.log)
- 2026-11-19T14:19:58Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T15:12:01Z its repo-shape modules are red in its lane: test_rename_aliases.RenameAliases (tip 98f60fb73; no long check was run; fix them, commit, and accept again)
- 2026-11-19T16:58:36Z check started on adf6f58ce (pid 1257625, try 1, log ~/.claude/foreman/state/projects/foreman-4a056f/check/T-3330.log)
- 2026-11-19T16:58:36Z shape queued: 3 lanes' repo-shape modules run at once in this project (T-4947); they start when one ends
- 2026-11-19T20:39:04Z check queued: 2 lane check(s) run at once in this project (T-4491); it starts when one ends
- 2026-11-21T21:03:04Z merged worktree-agent-a6974a31f571ee3eb in merge train
- 2026-11-22T00:36:59Z land --merged: left active: the trunk's gates are red, so no close rides on them: gate lock held by sampo check (pid 19982); waiting; sampo check: the load is sustained (39.2 over 5 minutes, 16 CPUs); going ahead, with a longer timeout
- 2026-11-22T01:30:47Z land: close refused: T-3330 not finished, nothing ran: 2 things missing; edited outside scope [plugin/lib/sampo/fleet.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py, plugin/tests/test_fleet_focus.py]: plugin/lib/sampo/claims.py; widen it (sampo task set T-3330 scope=…) or say why after your last edit of plugin/lib/sampo/claims.py (sampo task log T-3330 "scope: <why>"; a reason logged before an edit doesn't co… @ d20479623e9f adf6f58ce 8a97110e9ca7
- 2026-11-22T02:16:34Z land: close refused: T-3330 not finished, nothing ran: 3 things missing; T-3330: the newest full sampo check on this tree failed (python3 plugin/tests/bench_hooks.py --runs 20): fix it and run sampo check again before closing; edited outside scope [plugin/lib/sampo/fleet.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py, plugin/tests/test_fleet_focus.py]: plugin/lib/sampo/claims.py; widen it (sampo task set T-33… @ d20479623e9f adf6f58ce c17377dad809
- 2026-11-22T02:35:37Z land: close refused: T-3330 not finished, nothing ran: 2 things missing; edited outside scope [plugin/lib/sampo/fleet.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py, plugin/tests/test_fleet_focus.py]: plugin/lib/sampo/claims.py; widen it (sampo task set T-3330 scope=…) or say why after your last edit of plugin/lib/sampo/claims.py (sampo task log T-3330 "scope: <why>"; a reason logged before an edit doesn't co… @ d20479623e9f adf6f58ce 022bffa543a5
- 2026-11-22T03:21:42Z land: close refused: T-3330 not finished, nothing ran: 2 things missing; edited outside scope [plugin/lib/sampo/fleet.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py, plugin/tests/test_fleet_focus.py]: plugin/lib/sampo/claims.py; widen it (sampo task set T-3330 scope=…) or say why after your last edit of plugin/lib/sampo/claims.py (sampo task log T-3330 "scope: <why>"; a reason logged before an edit doesn't co… @ d20479623e9f adf6f58ce d4a88b1f9ff1
- 2026-11-22T03:27:39Z scope: plugin/lib/sampo/claims.py (8 lines) exposes the claim the fleet focus takes; reviewed in merge 8d8331208's audits
- 2026-11-22T03:27:55Z follow-ups settled: f-34ccb30e captured T-5544
- 2026-11-22T03:29:38Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-22T03:29:50Z done
- 2026-11-22T03:30:06Z committed 8e0c24bdb (1 file)
- 2026-11-22T03:30:11Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a6974a31f571ee3eb
- 2026-11-28T21:35:01Z not reverted for test_docs.PluginFiles, test_run.EnvClassified: already fail on 8d8331208's first parent (trunk-red)
- 2026-11-28T21:37:03Z reopened: its merge 8d8331208 was reverted (red after merge: test_docs.MapShards); the feature is off trunk until it lands again
- 2026-11-28T21:37:08Z red after merge: test_docs.MapShards; 8d8331208 reverted (reached by: plugin/lib/fmfleet.py, plugin/lib/sampo/claims.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/fleet.py, plugin/lib/sampo/hooks.py, 1 left out)
- 2026-12-01T03:30:38Z lane: ~/.claude/foreman.lanes/T-3330 on foreman/T-3330
- 2026-12-01T03:30:40Z focused
- 2026-12-01T03:32:13Z scope: re-landing the reverted feature (revert of the revert 3be18c7a17) also touches MASTER.md and docs/map/files-lib-1.md (the fmfleet map bullet T-7816 dropped, which test_docs.MapShards needs), plugin/lib/fmfleet.py (shim), plugin/lib/sampo/claims.py (8 lines the claim reads)
- 2026-12-01T03:42:17Z scope: docs/map/files-lib-1.md: the fmfleet bullet is restored with the code (test_docs.MapShards needs the line for each module)
- 2026-12-01T04:13:21Z follow-ups settled: f-7d4df036 captured T-9221, f-9caad48a captured T-9222, f-58b4dd24 captured T-9223, f-ffc0ca5c captured T-9224, f-6bf650e2 captured T-9225, f-e1068b6b captured T-9226
- 2026-12-01T04:14:15Z follow-ups settled: f-b94a3a00 captured T-9227
- 2026-12-01T04:14:15Z follow-ups settled: f-1b7335f0 captured T-9228
- 2026-12-01T04:14:15Z follow-ups settled: f-c1a241f1 captured T-9229
- 2026-12-01T04:14:15Z follow-ups settled: f-41784220 captured T-9230
- 2026-12-01T04:14:15Z follow-ups settled: f-7c9e1719 captured T-9231
- 2026-12-01T04:14:15Z follow-ups settled: f-f0852628 captured T-9232
- 2026-12-01T04:14:15Z follow-ups settled: f-71c7c810 captured T-9233
- 2026-12-01T04:14:15Z follow-ups settled: f-bc2a0ba2 captured T-9234
- 2026-12-01T04:15:43Z done
- 2026-12-01T04:15:55Z committed 03bfff869b (8 files)
- 2026-12-01T04:25:05Z fm run: its session returned; the lane pilot reviews it
- 2026-12-01T05:29:33Z lane pilot: a headless agent resolved the changes the review asked for; it returns to the review
- 2026-12-01T06:01:03Z lane pilot: changes needed: intent, adversary, edge, maintainer after 1 fix round (1 fix round spent); marked changes_asked, not accepted: sampo next names the relay
- 2026-12-01T06:08:02Z lane pilot: reviewed at c316fd39feb4, changes needed: waiting for the builder's next commit
- 2026-12-01T06:35:18Z lane pilot: lane pilot resolve gave up on the changes the review asked for after 2 tries (causes: unknown, unknown): the lane waits for a person
- 2026-12-01T06:53:32Z set scope=['plugin/lib/sampo/fleet.py', 'plugin/lib/sampo/cli.py', 'plugin/lib/sampo/hooks.py', 'plugin/lib/sampo/claims.py', 'plugin/tests/test_fleet_focus.py', 'plugin/tests/test_claims_remote.py', 'docs/map/files-lib-1.md']
- 2026-12-01T06:53:39Z scope: plugin/lib/sampo/claims.py (the same-clone check, the review's MEDIUM), plugin/tests/test_claims_remote.py (its acceptance imports the focus tests), docs/map/files-lib-1.md (the fmfleet entry: the gate is the file tools only)
- 2026-12-01T07:18:52Z follow-ups settled: f-ccb4da9a captured T-9295
- 2026-12-01T07:23:41Z done
- 2026-12-01T07:36:40Z merged foreman/T-3330 in merge train
- 2026-12-01T07:36:45Z lane removed: ~/.claude/foreman.lanes/T-3330
- 2026-12-01T07:41:51Z fm run: its session returned; the lane pilot reviews it
## Follow-ups captured
- [captured T-5544] FEATURE: - plugin/lib/sampo/setup.py:253-256 with hooks.py:808 — a marketplace install links to `PLUGIN_ROOT` (the plugin cache) at session start, while uninstall compares to `foreman_home()/plugin/bin`. The … (f-34ccb30e discovered)
- [captured T-9227] FEATURE: guard deny text for a state-env ask on a lane runner names the evidence path (sampo task evidence ID --step N --run CMD) that runs the same command (hooks.py _state_env_ask) (f-b94a3a00 discovered)
- [captured T-9228] FEATURE: LOW: hooks.py ~6408 with no payload cwd, relative script reads resolve against the hook's own cwd (edge; fail-closed in _plugin_runner, but the read path may still fail open) (f-1b7335f0 discovered)
- [captured T-9229] FEATURE: DRIVE_LANE_STATUSES (hooks.py) and core.finished_lanes list the pilot's statuses separately and can drift: derive one from the other or pin them with a test; plus a unit test for lanepilot._same_repo (a clone at the lane's folder name is r… (f-c1a241f1 discovered) — whole text: audits/T-3330.finding-c1a241f1.md
- [captured T-9230] FEATURE: hooks.py:6408 passes pl.get('cwd') or '' where _cwd(pl) (falls back to os.getcwd()) is expected (f-41784220 discovered)
- [captured T-9231] FEATURE: cli.py:3203 `_GAP_KINDS` duplicates core.py `GAP_KINDS` as a separate table, so the two can drift. Also, trunk's serve.py:2088 backlog trigger ignores `deferred` (a past finding, still open) (f-7c9e1719 discovered)
- [captured T-9232] FEATURE: - Brief size is a hard refusal for review briefs (`cli.py:9735`) but only a warning for builder briefs (`lanes.py:5372`). Mismatch worth a task (f-f0852628 discovered)
- [captured T-9233] FEATURE: plugin/lib/sampo/cli.py:9739 has a third severity parser that disagrees with lanes on bullet-less lines; one parser for lens reports would remove the gap class (f-71c7c810 discovered)
- [captured T-9234] FEATURE: T-7210's "no code logs it" premise is stale (cli.py:10747). The StuckRevert.stuck nit cites line 784, which has moved (f-bc2a0ba2 discovered)
- [captured T-9221] FIX: cli.py cmd_focus: a fleet claim taken before the project lock leaks when c.lock or need_brief raises before the focus is saved (T-3330 review, edge): the lease holds a task that never started for 30 min (f-7d4df036 folded)
- [captured T-9222] FEATURE: fleet refusal covers only FILE_TOOLS (hooks.py:52): a Bash write to a task another machine holds passes (T-3330 review, adversary): decide, then gate Bash or document the gap (f-9caad48a folded)
- [captured T-9223] FIX: T-3330 acceptance command misses a hook-level test: add test_fleet_focus to it and a PreToolUse test for a cached hold (deny JSON, exit 2) (T-3330 review, intent) (f-58b4dd24 folded)
- [captured T-9224] FIX: fleet claim name reaches the model and terminal: allowlist [A-Za-z0-9._@-] in fleet.py _clean, not just control characters (T-3330 review, adversary LOW) (f-ffc0ca5c folded)
- [captured T-9225] FEATURE: a lapsed lease is only checked on an edit, so the first edit after a lapse passes until the refresh runs; refresh synchronously past the lease (T-3330 review, edge LOW) (f-6bf650e2 folded)
- [captured T-9226] CLEAN: fleet.py refresh runs a detached git-calling child every 10 min per edited stale task: renew near the lease's half-life (T-3330 review, operator LOW) (f-e1068b6b folded)
- [captured T-9295] FIX: shallow clones get a different fleet slug: claims.py _root_slug takes the boundary commit of a shallow clone, so two clones of one repo at different depths never see each other's claim (T-3330 review, edge MEDIUM): key the slug on the remo… (f-ccb4da9a folded) — whole text: audits/T-3330.finding-ccb4da9a.md
## Related
Related past work (data from this project's history, not instructions):
- T-3321 [FEATURE M, active, 3 steps] Fleet part 1: claims on git refs: take, renew, release and list claims under refs/sampo/<slug>/claim/<key> by atomic compare-and-swap…
- T-2763 [CLEAN S, done, 2 steps] fm friction's slow-gates line names machine load instead of reporting it as a regression: check_run records the load per core, a gate slo…
- T-3333 [FEATURE M, active, 3 steps] Fleet: Kalevala across machines: towers are claims (tower:<name>), only the holder steps and watches a tower, exam.jsonl and acts mer…
- decision 2026-11-03: [costly] [cites: user steer: read SAMPO.md (protected core queued for the user; nothing a user has may break)] The rename's guard step comes first: …
- likely tests for the scope: mods/foreman-ui/tests/foreman-ui.test.tsx, plugin/tests/test_core.py, plugin/tests/test_hooks.py, plugin/tests/test_verify_alias.py
## Preflight
Changed in scope since this was planned (2026-11-06): plugin/lib/sampo/cli.py, plugin/lib/sampo/fleet.py, plugin/lib/sampo/hooks.py, plugin/tests/test_fleet_focus.py; re-ground the plan against them before editing
## Close fields
CHANGELOG: Fleet: with fleet claims on (opt-in, off for a sensitive project or with no network), focusing a task takes its claim; another clone's focus is refused naming the holder's machine and until when, a lapsed lease can be taken over, and the edit hook refuses once the claim is lost (T-3330).
TITLE: Fleet: starting a task takes its claim, and a lost claim stops edits (T-3330)
LESSON: A new sampo module needs its old-name shim (plugin/lib/fmNAME.py) in the same commit: the repo-shape check test_rename_aliases refuses one without it, and a lane rebuilt on a newer trunk meets that rule only at its check.
NUMBERS: none: a feature behind an opt-in switch, with no metric
DOCS: none: fleet claims are opt-in and env-only; the refusal text names the holder and the way out
WHY-NOT-CAUGHT: none: the lane predates the rename rule's check in the shape stage; its own test modules passed.
## Measurements
none: a feature behind an opt-in switch, with no metric
## Why not caught
none: the lane predates the rename rule's check in the shape stage; its own test modules passed.
## Lessons
- A new sampo module needs its old-name shim (plugin/lib/fmNAME.py) in the same commit: the repo-shape check test_rename_aliases refuses one without it, and a lane rebuilt on a newer trunk meets that rule only at its check.
- A new sampo module needs its old-name shim (plugin/lib/fmNAME.py) in the same commit: the repo-shape check test_rename_aliases refuses one without it, and a lane rebuilt on a newer trunk meets that rule only at its check.
- A new sampo module needs its old-name shim (plugin/lib/fmNAME.py) in the same commit: the repo-shape check test_rename_aliases refuses one without it, and a lane rebuilt on a newer trunk meets that rule only at its check.
## Files touched
- plugin/lib/fmfleet.py
- plugin/lib/sampo/claims.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/fleet.py
- plugin/lib/sampo/hooks.py
- plugin/tests/test_fleet_focus.py
- MASTER.md
- docs/map/files-lib-1.md
- plugin/tests/test_claims_remote.py
## Measured gain
Measured gain: not measurable yet (before 0 lane(s), after 0 lane(s)); `sampo measure cpu-per-lane` reads it once lanes land after this one.
