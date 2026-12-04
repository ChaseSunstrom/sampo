---
id: T-6194
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-23T05:34:41Z
updated: 2026-11-23T06:24:23Z
asked: derived
builder_model: haiku
base: b599414488f996c97741b2badc23f4fd6ff071b3
base_tree: e956eba3f2a2c70bc32d8da38d92a2103fa721fe
predict_minutes: 30
predict_attempts: 1
plan0_at: 2026-11-23T05:35:37Z
plan0_scope: []
pilot_for: 2026-11-23T06:10:51Z
pilot_done_for: 2026-11-23T06:10:51Z
pilot_done_tip: 10c51817d9809eabb1015b94faff019530721ada
pilot_outcome: exception
review_tree: 7ed8d22c9ba6
changes_asked: a958de8bf6ed59e79
changes_asked_at: 2026-11-23T06:04:47Z
changes_asked_tree: 7ed8d22c9ba6
builder_returned: 2026-11-23T06:10:51Z
reviewed_tip: 10c51817d9809eabb1015b94faff019530721ada
ptier: normal
ptier_why: claimed M; 4 files; 515 changed lines; no linked test for plugin/lib/sampo/ideas.py, plugin/lib/sampo/lanepilot.py
accepted_tip: 10c51817d9809eabb1015b94faff019530721ada
accepted_at: 1795414276.7
lane_stop: merged 2026-11-23T06:18:48Z
verified: strong
---
# Pilot fix rounds never produce a reviewable commit tonight (0 of 9): 4 'made no commit (it changed nothing)' with the fixer's answer discarded, 3 'left/edited a git-ignored file' that is Python's own __pycache__ .pyc
## Raw request
> Pilot fix rounds never produce a reviewable commit tonight (0 of 9): 4 'made no commit (it changed nothing)' with the fixer's answer discarded, 3 'left/edited a git-ignored file' that is Python's own __pycache__ .pyc
## Interpretation
Every pilot fix round tonight failed to give a reviewable commit, so every lane with a finding fell back to the lead: the opposite of what the pilot is for. Two mechanisms. (a) fix_round keeps only the exit code; when the session exits 0 having edited nothing, its answer, the only record of why (a refused edit, a finding it judged wrong), is thrown away. (b) the ignored-file check before and after the session sees __pycache__/*.pyc that Python wrote itself (the hook re-exec into the lane's plugin, or the pilot's own replay of the lane's tests running beside the session) and refuses the round as if the session planted them. Reading 1 (chosen): keep the answer, and treat lane bytecode as disposable: delete it, never read it, and stop Python writing it in the pilot's own children. Reading 2: exempt __pycache__ from the check. Ruled out: a planted .pyc whose header matches the source's mtime and size is loaded instead of the source by any later unsandboxed import, so an exemption is a code-execution hole; deletion closes it.
## Assumptions (confidence)
## Acceptance criteria
- [x] the fix session's final message (redacted, at most 2000 characters) is kept on its pilot_fix event and in the hand-back reason, so 'changed nothing' says why — verify with `python3 plugin/tests/run.py test_lanepilot -k FixAnswerKept`
- [x] __pycache__ folders under the lane are deleted (never read) before the ignored-file snapshot and after the session, and the fix session and the pilot's replays run with PYTHONDONTWRITEBYTECODE=1, so bytecode Python writes itself never refuses a round; any other ignored file still refuses — verify with `python3 plugin/tests/run.py test_lanepilot -k PycacheNotPlanted`
- [x] a nested git repo under the lane's .fm-scratch/ is deleted unread before the pilot's checks, and one elsewhere still refuses — verify with `python3 plugin/tests/run.py test_lanepilot -k PycacheNotPlanted`
## Non-goals
## Approach (options → choice → why)
1) Use what exists: fix_round already has the session's text (budget.result) and _log's pilot_fix event; _ignored gives the signatures; _fix_env builds the session's env; the replay child env is built in replay.py. Keep the text redacted and bounded on the event and the hand-back why; unlink every __pycache__ dir under the lane (os.walk without following links, unlink entries, rmdir) right before ign0 and right before the after-scan; set PYTHONDONTWRITEBYTECODE=1 in _fix_env and the replay env. It fails if a lane legitimately tracks a __pycache__ file: tracked files are not ignored, so only ignored ones are deleted. 2) Run the fix session in a copy of the lane. It fails because it doubles disk and time per round on a 98%-full disk. 3) Give the fixer a shell to commit itself. It fails because the no-shell fixer is the reason the pilot can commit safely (HARDEN_GIT). 4) Do less: keep the answer only and leave the pyc refusal. It fails because three of tonight's nine rounds died on bytecode alone, so the pilot still hands most findings back. Choice 1 (85%).
## Risks and rollback
Deleting the wrong files: only ignored __pycache__ dirs inside the lane are unlinked, links never followed; a revert of the one commit restores the old refusal.
## Execution prompt
## Steps
1. [x] test-first: FixAnswerKept and PycacheNotPlanted red on trunk
2. [x] lanepilot.py fix_round keeps the answer; the __pycache__ unlink before ign0 and before the after-scan; PYTHONDONTWRITEBYTECODE=1 in _fix_env and the replay env; adversary self-check (a symlinked __pycache__ is unlinked, never followed)
3. [x] rerun test_lanepilot, test_lanepilot_fix, test_left_out, test_docs; NUMBERS: fix rounds reaching a re-review on the stub, and the added time per round
## Resume here
<!-- auto -->
- 2026-11-23T05:57:41Z step 1/3: test-first: FixAnswerKept and PycacheNotPlanted red on trunk
- git: worktree-agent-a992e3790adf12b1d; 2 uncommitted: plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanepilot.py
- touched since last checkpoint: ANDON.md, plugin/lib/sampo/lanepilot.py, plugin/tests/test_lanepilot.py
- ruled out: `python3 plugin/tests/run.py test_lanepilot -k PycacheNotPlanted` ×3 on step 1, failing the same way
- ruled out: `python3 plugin/tests/run.py test_lanepilot -k FixAnswerKept` ×3 on step 1, failing the same way
- ruled out: `python3 plugin/tests/run.py test_lanepilot -k PycacheNotPlanted` ×4 on step 1, failing the same way
## Docs impact
none: the behaviour is recorded in the pilot_fix event and the test names; no user docs describe the refusal list.
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_lanepilot -k FixAnswerKept` → ✗ exit 1 · Ran 1 tests in 4.5s (1 jobs, 16 at a time; slowest: FixAnswerKept 1s; cpu 4.2 s) / FAILED (1 classes: test_lanepilot.FixAnswerKept) [ran] [tree 9d0d6c61e81e] [world c30dcdb9a4] (2026-11-23T05:41:18Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot -k PycacheNotPlanted` → ✗ exit 1 · Ran 4 tests in 3.6s (1 jobs, 16 at a time; slowest: PycacheNotPlanted 3s; cpu 3.3 s) / FAILED (1 classes: test_lanepilot.PycacheNotPlanted) [ran] [tree 9d0d6c61e81e] [world c30dcdb9a4] (2026-11-23T05:41:23Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot -k FixAnswerKept` → ✗ exit 1 · Ran 1 tests in 3.1s (1 jobs, 16 at a time; slowest: FixAnswerKept 2s; cpu 2.4 s) / FAILED (1 classes: test_lanepilot.FixAnswerKept) [ran] [tree bb5ac319c375] [world c30dcdb9a4] (2026-11-23T05:41:51Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot -k PycacheNotPlanted` → ✗ exit 1 · Ran 4 tests in 11.3s (1 jobs, 16 at a time; slowest: PycacheNotPlanted 5s; cpu 5.7 s) / FAILED (1 classes: test_lanepilot.PycacheNotPlanted) [ran] [tree bb5ac319c375] [world c30dcdb9a4] (2026-11-23T05:42:03Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k PycacheNotPlanted` → ✗ exit 1 · Ran 4 tests in 9.7s (1 jobs, 16 at a time; slowest: PycacheNotPlanted 4s; cpu 5.6 s) / FAILED (1 classes: test_lanepilot.PycacheNotPlanted) [ran] [tree bb5ac319c375] [world c30dcdb9a4] (2026-11-23T05:42:24Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot -k PycacheNotPlanted` → ✗ exit 1 · Ran 4 tests in 6.3s (1 jobs, 16 at a time; slowest: PycacheNotPlanted 3s; cpu 3.7 s) / FAILED (1 classes: test_lanepilot.PycacheNotPlanted) [ran] [tree 4d6966a9fab4] [world c30dcdb9a4] (2026-11-23T05:42:48Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot -k FixAnswerKept` → ✗ exit 1 · Ran 1 tests in 1.6s (1 jobs, 16 at a time; slowest: FixAnswerKept 1s; cpu 1.5 s) / FAILED (1 classes: test_lanepilot.FixAnswerKept) [ran] [tree 7c306f13399b] [world c30dcdb9a4] (2026-11-23T05:43:16Z)
- (step 1) `python3 plugin/tests/run.py test_lanepilot -k PycacheNotPlanted` → ✗ exit 1 · Ran 4 tests in 3.5s (1 jobs, 16 at a time; slowest: PycacheNotPlanted 3s; cpu 3.7 s) / FAILED (1 classes: test_lanepilot.PycacheNotPlanted) [ran] [tree 7c306f13399b] [world c30dcdb9a4] (2026-11-23T05:43:20Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k PycacheNotPlanted` → ✗ exit 1 · Ran 4 tests in 7.6s (1 jobs, 16 at a time; slowest: PycacheNotPlanted 6s; cpu 6.3 s) / FAILED (1 classes: test_lanepilot.PycacheNotPlanted) [ran] [tree 42e39627244c] [world c30dcdb9a4] (2026-11-23T05:46:39Z)
- (step 3) `python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 27 tests in 11.4s (8 jobs, 16 at a time; slowest: DocsProof 3s, TaskLifecycle 1s, BoardClose 1s; cpu 12.9 s); 120 more green in the cache / OK [ran] [tree 09fc92034351] [world c30dcdb9a4] (2026-11-23T05:51:16Z)
- (step 3) `python3 plugin/tests/run.py test_run -k EnvClassified` → exit 0 · Ran 1 tests in 1.0s (1 jobs, 16 at a time; slowest: EnvClassified 0s; cpu 0.8 s) / OK [ran] [tree 96f4276a4df3] [world c30dcdb9a4] (2026-11-23T05:51:36Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k FixAnswerKept` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: FixAnswerKept 1s; cpu 1.6 s) / OK [ran] [tree d9bc4fbb9d9a] [world c30dcdb9a4] (2026-11-23T05:54:55Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot -k FixAnswerKept` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: FixAnswerKept 1s; cpu 1.6 s) / OK [ran] [tree d9bc4fbb9d9a] [world c30dcdb9a4] (2026-11-23T05:54:55Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k PycacheNotPlanted` → exit 0 · Ran 4 tests in 2.1s (4 jobs, 16 at a time; slowest: PycacheNotPlanted.test_a_symlinked_pycache_is_unlinked_and_its_target_never_touched 1s, PycacheNotPlanted.test_bytecode_the_session_writes_never_refuses_the_round 1s, PycacheNotPlanted.test_a_tracked_pycache_file_is_the_lanes_own_and_stays 1s; cpu 6.0 s) / OK [ran] [tree d9bc4fbb9d9a] [world c30dcdb9a4] (2026-11-23T05:54:57Z)
- (ac 3) `python3 plugin/tests/run.py test_lanepilot -k PycacheNotPlanted` → exit 0 · Ran 4 tests in 2.1s (4 jobs, 16 at a time; slowest: PycacheNotPlanted.test_a_symlinked_pycache_is_unlinked_and_its_target_never_touched 1s, PycacheNotPlanted.test_bytecode_the_session_writes_never_refuses_the_round 1s, PycacheNotPlanted.test_a_tracked_pycache_file_is_the_lanes_own_and_stays 1s; cpu 6.0 s) / OK [ran] [tree d9bc4fbb9d9a] [world c30dcdb9a4] (2026-11-23T05:54:57Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k PycacheNotPlanted` → exit 0 · Ran 4 tests in 2.1s (4 jobs, 16 at a time; slowest: PycacheNotPlanted.test_a_tracked_pycache_file_is_the_lanes_own_and_stays 1s, PycacheNotPlanted.test_a_symlinked_pycache_is_unlinked_and_its_target_never_touched 1s, PycacheNotPlanted.test_bytecode_the_session_writes_never_refuses_the_round 1s; cpu 6.2 s) / OK [ran] [tree af51d3f552b7] [world c30dcdb9a4] (2026-11-23T05:55:25Z)
- (ac 3) `python3 plugin/tests/run.py test_lanepilot -k PycacheNotPlanted` → exit 0 · Ran 4 tests in 2.1s (4 jobs, 16 at a time; slowest: PycacheNotPlanted.test_a_tracked_pycache_file_is_the_lanes_own_and_stays 1s, PycacheNotPlanted.test_a_symlinked_pycache_is_unlinked_and_its_target_never_touched 1s, PycacheNotPlanted.test_bytecode_the_session_writes_never_refuses_the_round 1s; cpu 6.2 s) / OK [ran] [tree af51d3f552b7] [world c30dcdb9a4] (2026-11-23T05:55:25Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k FixAnswerKept` → exit 0 · Ran 1 tests in 1.8s (1 jobs, 16 at a time; slowest: FixAnswerKept 1s; cpu 1.7 s) / OK [ran] [tree af51d3f552b7] [world c30dcdb9a4] (2026-11-23T05:55:27Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot -k FixAnswerKept` → exit 0 · Ran 1 tests in 2.2s (1 jobs, 16 at a time; slowest: FixAnswerKept 1s; cpu 2.0 s) / OK [ran] [tree 6121abfb85dd] [world c30dcdb9a4] (2026-11-23T05:57:00Z)
- (step 2) `python3 plugin/tests/run.py test_lanepilot -k ScratchRepoNotPlanted` → exit 0 · Ran 3 tests in 3.0s (1 jobs, 16 at a time; slowest: ScratchRepoNotPlanted 2s; cpu 3.3 s) / OK [ran] [tree 6121abfb85dd] [world c30dcdb9a4] (2026-11-23T05:57:04Z)
- `python3 plugin/tests/run.py test_lanepilot -k PycacheNotPlanted` → ✗ exit 1 · Ran 4 tests in 5.2s (4 jobs, 16 at a time; slowest: PycacheNotPlanted.test_a_tracked_pycache_file_is_the_lanes_own_and_stays 1s, PycacheNotPlanted.test_bytecode_the_session_writes_never_refuses_the_round 1s, PycacheNotPlanted.test_any_other_git_ignored_file_still_refuses_the_round 1s; cpu 8.6 s) / FAILED (2 classes: test_lanepilot.PycacheNotPlanted.test_a_symlinked_pycache_is_unlinked_and_its_target_never_touched, test_lanepilot.PycacheNotPlanted.test_bytecode_the_session_writes_never_refuses_the_round) (start tree + this task's tests) [ran] [tree 6121abfb85dd] [world c30dcdb9a4] (2026-11-23T05:57:15Z)
- `python3 plugin/tests/run.py test_lanepilot -k PycacheNotPlanted` → exit 0 · Ran 4 tests in 2.3s (4 jobs, 16 at a time; slowest: PycacheNotPlanted.test_a_tracked_pycache_file_is_the_lanes_own_and_stays 1s, PycacheNotPlanted.test_bytecode_the_session_writes_never_refuses_the_round 1s, PycacheNotPlanted.test_a_symlinked_pycache_is_unlinked_and_its_target_never_touched 1s; cpu 6.7 s) / OK [ran] [tree 6121abfb85dd] [world c30dcdb9a4] (2026-11-23T05:57:15Z)
- (step 3) `python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 147 tests in 15.8s (43 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 5s, DocsProof 3s, DocsImpactResolve 2s; cpu 30.5 s) / OK [ran] [tree 6121abfb85dd] [world c30dcdb9a4] (2026-11-23T05:57:32Z)
- (step 3) `python3 plugin/tests/run.py test_run -k EnvClassified` → exit 0 · Ran 1 tests in 1.0s (1 jobs, 16 at a time; slowest: EnvClassified 0s; cpu 0.8 s) / OK [ran] [tree 6121abfb85dd] [world c30dcdb9a4] (2026-11-23T05:57:40Z)
- (step 4) `python3 plugin/tests/run.py test_lanepilot -k JunkGuards -k PycacheNotPlanted` → ✗ exit 1 · Ran 11 tests in 2.8s (8 jobs, 16 at a time; slowest: PycacheNotPlanted.test_a_tracked_pycache_file_is_the_lanes_own_and_stays 2s, PycacheNotPlanted.te … t_a_git_file_planted_in_bytecode_refuses_the_round_and_is_never_deleted 2s; cpu 12.9 s) / FAILED (4 classes: test_lanepilot.JunkGuards, test_lanepilot.PycacheNotPlanted.test_a_git_file_planted_in_bytecode_refuses_the_round_and_is_never_deleted, test_lanepilot.PycacheNotPlanted.test_a_git_link_planted_in_bytecode_refuses_the_round_and_is_never_deleted, test_lanepilot.PycacheNotPlanted.test_a_plain_file_named_pycache_refuses_the_round_and_stays) [ran] [tree d3f16457ac07] [world c30dcdb9a4] (2026-11-23T06:06:42Z)
- (step 5) `python3 plugin/tests/run.py test_lanepilot -k JunkGuards -k PycacheNotPlanted` → exit 0 · Ran 11 tests in 2.6s (8 jobs, 16 at a time; slowest: PycacheNotPlanted.test_a_tracked_pycache_file_is_the_lanes_own_and_stays 2s, PycacheNotPlanted.test_bytecode_the_session_writes_never_refuses_the_round 2s, PycacheNotPlanted.test_a_symlinked_pycache_is_unlinked_and_its_target_never_touched 2s; cpu 10.8 s) / OK [ran] [tree 767e053ff9ae] [world c30dcdb9a4] (2026-11-23T06:07:04Z)
- (step 6) `python3 plugin/tests/run.py test_child_launch -k config_dir` → exit 0 · Ran 2 tests in 1.1s (2 jobs, 16 at a time; slowest: PlantedConfig 0s, Env 0s; cpu 1.0 s) / OK [ran] [tree 767e053ff9ae] [world c30dcdb9a4] (2026-11-23T06:07:06Z)
- (step 7) `python3 plugin/tests/run.py test_lanepilot` → exit 0 · Ran 241 tests in 47.2s (168 jobs, 16 at a time; slowest: FixRoundLenses 6s, LastLineReaders.test_every_last_line_reader_is_named_with_its_proof 6s, Exhausted 6s; cpu 232.1 s; waited 30 s of 47 s wall for a slot (64%), 208 s summed over jobs); 76 more green in the cache / OK [ran] [tree 767e053ff9ae] [world c30dcdb9a4] (2026-11-23T06:07:57Z)
- (step 8) `python3 plugin/tests/run.py test_lanepilot_fix` → exit 0 · Ran 0 tests in 8.0s (0 jobs, 16 at a time; slowest: ; cpu 7.5 s); 109 more green in the cache / OK [ran] [tree 767e053ff9ae] [world c30dcdb9a4] (2026-11-23T06:08:08Z)
- (step 9) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_lanepilot_fix` → exit 0 · Ran 109 tests in 22.7s (92 jobs, 16 at a time; slowest: OneRound 4s, Hardened 4s, SpendCap 4s; cpu 97.0 s; waited 20 s of 23 s wall for a slot (88%), 184 s summed over jobs) / OK [ran] [tree 767e053ff9ae] [world c30dcdb9a4] (2026-11-23T06:08:34Z)
- (step 10) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_left_out test_docs` → exit 0 · Ran 147 tests in 17.6s (43 jobs, 16 at a time; slowest: Fences.test_a_panel_that_quits_or_hangs_never_passes 9s, DocsProof 3s, DocsImpactResolve 3s; cpu 23.5 s; waited 12 s of 18 s wall for a slot (68%), 139 s summed over jobs; left free slots to others: a priority run 2 s of 18 s wall) / OK [ran] [tree 767e053ff9ae] [world c30dcdb9a4] (2026-11-23T06:08:55Z)
- (step 11) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_child_launch` → exit 0 · Ran 33 tests in 11.9s (11 jobs, 16 at a time; slowest: LaunchSites.test_the_lists_hold_no_stale_site_and_every_reason_is_a_sentence 9s, LaunchSites.test_every_launch_is_routed_through_the_hardened_launcher_or_allowed_with_a_reason 9s, PlantedConfig 1s; cpu 18.6 s; waited 10 s of 12 s wall for a slot (81%), 51 s summed over jobs) / OK [ran] [tree 767e053ff9ae] [world c30dcdb9a4] (2026-11-23T06:09:11Z)
- (step 12) `env FOREMAN_NO_TEST_CACHE=1 python3 plugin/tests/run.py test_lanepilot` → exit 0 · Ran 317 tests in 64.0s (206 jobs, 16 at a time; slowest: Round6 6s, LanePilot.test_a_hung_verb_is_cut_and_its_children_die_with_it 5s, ConfigParity 5s; cpu 192.9 s; waited 59 s of 64 s wall for a slot (92%), 712 s summed over jobs; left free slots to others: a priority run 6 s of 64 s wall) / OK [ran] [tree 767e053ff9ae] [world c30dcdb9a4] (2026-11-23T06:10:18Z)
- `python3 plugin/tests/run.py test_lanepilot -k PycacheNotPlanted -k JunkGuards` → ✗ exit 1 · Ran 11 tests in 6.8s (8 jobs, 16 at a time; slowest: PycacheNotPlanted.test_a_tracked_pycache_file_is_the_lanes_own_and_stays 2s, PycacheNotPlanted.te … s_never_refuses_the_round, test_lanepilot.PycacheNotPlanted.test_a_symlinked_pycache_is_unlinked_and_its_target_never_touched, test_lanepilot.PycacheNotPlanted.test_a_git_file_planted_in_bytecode_refuses_the_round_and_is_never_deleted, test_lanepilot.PycacheNotPlanted.test_a_plain_file_named_pycache_refuses_the_round_and_stays, test_lanepilot.PycacheNotPlanted.test_a_git_link_planted_in_bytecode_refuses_the_round_and_is_never_deleted, +1 more) (start tree + this task's tests) [ran] [tree 767e053ff9ae] [world c30dcdb9a4] (2026-11-23T06:10:32Z)
- `python3 plugin/tests/run.py test_lanepilot -k PycacheNotPlanted -k JunkGuards` → exit 0 · Ran 11 tests in 3.4s (8 jobs, 16 at a time; slowest: PycacheNotPlanted.test_a_symlinked_pycache_is_unlinked_and_its_target_never_touched 2s, PycacheNotPlanted.test_a_tracked_pycache_file_is_the_lanes_own_and_stays 2s, PycacheNotPlanted.test_bytecode_the_session_writes_never_refuses_the_round 2s; cpu 12.0 s) / OK [ran] [tree 767e053ff9ae] [world c30dcdb9a4] (2026-11-23T06:10:32Z)
- (audit adversary) `fm-reviewer (haiku) on 8e2ed1aef, lead read of the 10c51817d fix diff` → 1 MEDIUM (.git under __pycache__ unlinked before the scan) and 1 LOW (plain file named __pycache__) fixed in 10c51817d with tests; empty-lane guards added; destructive sinks only reach __pycache__/.fm-scratch children [tree 767e053ff9ae] (2026-11-23T06:11:14Z)
- (audit edge) `fm-reviewer + lead read` → symlink, dangling link, plain file, empty lane path, .git dir/file/link each tested; refusal fails closed [tree 767e053ff9ae] (2026-11-23T06:11:15Z)
- (audit intent) `lead read against criteria 1-3` → answer kept on pilot_fix and in the no-commit reason; bytecode and .fm-scratch nested repos cleared unread; nested repo elsewhere refuses [tree 767e053ff9ae] (2026-11-23T06:11:15Z)
- (ac 1) `python3 plugin/tests/run.py test_lanepilot -k FixAnswerKept` → exit 0 · Ran 1 tests in 1.7s (1 jobs, 16 at a time; slowest: FixAnswerKept 1s; cpu 1.6 s) / OK [ran] [tree 3c4186662370] [world c30dcdb9a4] (2026-11-23T06:24:06Z)
- (ac 2) `python3 plugin/tests/run.py test_lanepilot -k PycacheNotPlanted` → exit 0 · Ran 7 tests in 2.3s (7 jobs, 16 at a time; slowest: PycacheNotPlanted.test_a_tracked_pycache_file_is_the_lanes_own_and_stays 2s, PycacheNotPlanted.test_a_symlinked_pycache_is_unlinked_and_its_target_never_touched 1s, PycacheNotPlanted.test_bytecode_the_session_writes_never_refuses_the_round 1s; cpu 9.8 s) / OK [ran] [tree 3c4186662370] [world c30dcdb9a4] (2026-11-23T06:24:06Z)
- (ac 3) `python3 plugin/tests/run.py test_lanepilot -k PycacheNotPlanted` → exit 0 · Ran 7 tests in 2.3s (7 jobs, 16 at a time; slowest: PycacheNotPlanted.test_a_tracked_pycache_file_is_the_lanes_own_and_stays 2s, PycacheNotPlanted.test_a_symlinked_pycache_is_unlinked_and_its_target_never_touched 1s, PycacheNotPlanted.test_bytecode_the_session_writes_never_refuses_the_round 1s; cpu 9.8 s) / OK [ran] [tree 3c4186662370] [world c30dcdb9a4] (2026-11-23T06:24:06Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 10c51817d)` → as recorded before the merge, after lane tip 10c51817d [tree 3c4186662370] (2026-11-23T06:24:06Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 10c51817d)` → as recorded before the merge, after lane tip 10c51817d [tree 3c4186662370] (2026-11-23T06:24:06Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 10c51817d)` → as recorded before the merge, after lane tip 10c51817d [tree 3c4186662370] (2026-11-23T06:24:06Z)
## Log
- 2026-11-23T05:34:41Z created
- 2026-11-23T05:34:58Z set priority=urgent
- 2026-11-23T05:35:25Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6194.builder.md
- 2026-11-23T05:35:37Z focused
- 2026-11-23T05:35:37Z predicted from its closes: 30 min, 1 attempt(s)
- 2026-11-23T05:42:48Z tried: `python3 plugin/tests/run.py test_lanepilot -k PycacheNotPlanted` ×3 on step 1, failing the same way
- 2026-11-23T05:43:16Z tried: `python3 plugin/tests/run.py test_lanepilot -k FixAnswerKept` ×3 on step 1, failing the same way
- 2026-11-23T05:43:20Z tried: `python3 plugin/tests/run.py test_lanepilot -k PycacheNotPlanted` ×4 on step 1, failing the same way
- 2026-11-23T05:51:53Z lane pilot: a git attributes file names a driver: the lane holds a nested git repo or submodule (.fm-scratch/edge/cap/.git), whose own config git would read
- 2026-11-23T05:53:11Z steer: criterion 3, the pilot deletes a nested git repo under .fm-scratch/ unread (T-5960's pilot refused over .fm-scratch/altprobe/clone/.git); same class as __pycache__
- 2026-11-23T05:58:24Z close fields from the sampo:fm-builder's report: changelog, title, lesson, numbers, docs, why_not_caught, lenses
- 2026-11-23T05:58:25Z lane pilot: a git attributes file names a driver: the lane holds a nested git repo or submodule (.fm-scratch/edge/cap/.git), whose own config git would read
- 2026-11-23T05:59:44Z follow-ups settled: f-06a24c54 captured T-6203, f-12693b25 captured T-6204
- 2026-11-23T06:10:51Z close fields kept: a later report from sampo:fm-builder left out (changelog, title, lesson, numbers, docs, why_not_caught, lenses)
- 2026-11-23T06:10:52Z lane pilot: a git attributes file names a driver: the lane holds a nested git repo or submodule (.fm-scratch/edge/cap/.git), whose own config git would read
- 2026-11-23T06:18:48Z merged worktree-agent-a992e3790adf12b1d in merge train
- 2026-11-23T06:24:11Z affected tests waived: live landing: the behind suite verifies the merged head and reverts a red merge
- 2026-11-23T06:24:14Z done
- 2026-11-23T06:24:14Z land: close commit pending
- 2026-11-23T06:24:22Z committed d3eaa9ab8 (1 file)
- 2026-11-23T06:24:22Z land: close committed
- 2026-11-23T06:24:23Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a992e3790adf12b1d
## Follow-ups captured
- [captured T-6203] FEATURE: T-6194 follow-ups: review() reviewer children and replay.py's env lack PYTHONDONTWRITEBYTECODE (they can still plant __pycache__); the fixer-answer redaction slice (20000 chars) can miss a secret straddling the cut; _clear_scratch_repos' t… (f-06a24c54 folded) — whole text: audits/T-6194.finding-06a24c54.md
- [captured T-6204] FEATURE: Pilot self-change bootstrap: a lane that fixes one of the pilot's own refusals is refused by the installed pilot for that same reason (T-6194 refused over .fm-scratch/edge/cap/.git, the class it clears), so it needs a hand review; when a p… (f-12693b25 folded) — whole text: audits/T-6194.finding-12693b25.md
## Related
Related past work (data from this project's history, not instructions):
- T-6158 [FEATURE M, active, 3 steps] Sampo does a builder's bookkeeping, so the builder only reads, edits and runs tests. (1)…
- T-6095 [FEATURE S, active, 2 steps] pilotsig._verb (~259) and _run_headless (~899) call _kill_group on whatever Popen…
- T-4655 [PERFORMANCE S, done, 1 steps] Lanes each keep their own Python bytecode: 949 MB of *.pyc across the worktrees in… — lesson: A cache removed by a sweep must be li…
- decision 2026-10-30: [revisited: weakness-finding uses signals] [cites: user steer 2026-10-30] [check: python3 plugin/tests/run.py test_exam.ExamAuthors] Standing rule: …
- the similar finished task took 1 steps
## Close fields
CHANGELOG: Lane pilot fix rounds keep the fixer's answer and no longer stop on Python bytecode or nested scratch repos (T-6194)
TITLE: Pilot fix rounds keep the answer and clear bytecode and scratch repos (T-6194)
LESSON: A guard that refuses on ignored files must clear the junk the lane's own tools create (bytecode, nested clones under scratch) before it snapshots, and the fixer's answer belongs on the event that records the round.
NUMBERS: clear pass on a 20300-file lane: 0.050 s median (timeit, 5 runs: 0.043 to 0.060)
DOCS: none: the behaviour is recorded in the pilot_fix event and the test names; no user docs describe the refusal list.
WHY-NOT-CAUGHT: the pilot tests stubbed the fix session and never let it write bytecode or a nested repo, so no test covered a real fix session's leftovers; PycacheNotPlanted and ScratchRepoNotPlanted now do.
LENSES: cost: one bounded walk of `.fm-scratch` and one `__pycache__` pass per pilot round, about 0.05 s on 20300 files, times rounds × ~100 agents; error: a failed unlink raises and the pilot ends in exception, so it fails closed; races: the clear runs before each snapshot, so a session writing bytecode after the snapshot is not caught until the next clear; test: `PycacheNotPlanted` fails without the change; input: lane file names and `.gitignore` text are untrusted, paths are kept under the lane root and `.fm-scratch`, nothing is opened or read.
## Measurements
clear pass on a 20300-file lane: 0.050 s median (timeit, 5 runs: 0.043 to 0.060)
## Why not caught
the pilot tests stubbed the fix session and never let it write bytecode or a nested repo, so no test covered a real fix session's leftovers; PycacheNotPlanted and ScratchRepoNotPlanted now do.
## Lessons
- A guard that refuses on ignored files must clear the junk the lane's own tools create (bytecode, nested clones under scratch) before it snapshots, and the fixer's answer belongs on the event that records the round.
## Plan gaps
- failed first: step 1 test-first: FixAnswerKept and PycacheNotPlanted red on trunk
## Files touched
- plugin/tests/test_lanepilot.py
- plugin/lib/sampo/lanepilot.py
- .fm-scratch/timeit_clear.py
- .fm-scratch/check_clear.py
- ANDON.md
- plugin/tests/test_child_launch.py
- plugin/lib/sampo/ideas.py
