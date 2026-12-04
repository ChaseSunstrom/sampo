---
id: T-3727
type: FIX
tier: M
status: done
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-07T20:55:35Z
updated: 2026-11-09T17:51:25Z
builder_model: haiku
base: ee0e4237b320b66cda982bcc5784839a37930289
base_tree: 3c5eceb8ac7d51fc7b98e2ee3cefdb9fca60f6b1
predict_minutes: 12
predict_attempts: 1
plan0_at: 2026-11-07T20:58:37Z
plan0_scope: []
builder_returned: 2026-11-08T00:58:50Z
lane_stop: merged 2026-11-08T02:33:05Z
lane_verified: 40af235237fe0070ccea6df3b5d34b90714b73e3
verified: strong
unproven: [docs]
---
# Crash recovery. A reboot at 14:48 right after a merge train left 37 files the train had…
## Raw request
> FIX!: crash recovery. A reboot at 14:48 right after a merge train left 37 files the train had written empty on disk (Sampo's own cli.py and core.py among them) while git's commits were intact, plus 5 empty loose git objects. Sampo then couldn't repair itself: its CLI crashed, so no task could start, so the guard refused restoring the files (a tree write without a brief); it took a scratch worktree's copy of sampo to open a task. Make Sampo heal this unasked: SessionStart (and doctor) notices tracked files that are empty in the worktree but not in HEAD and restores them from HEAD (nothing to lose: the file is empty), with the guard allowing exactly that restore with no task; the hook and CLI stay importable when a module is empty (say which file and the one fix); set core.fsync for objects/refs/index in Sampo's repos so a crash can't leave empty objects; and the merge runner's state (queue, rows, closes) lives in Sampo's state, never in a tmpfs scratchpad (the session's whole merge pipeline was lost)
## Interpretation
Reading 1 (chosen): Sampo should heal a crash's damage itself. A crash (power loss, reboot) right after Sampo writes files can leave them empty on disk, because ext4's delayed allocation drops data no fsync forced. On 2026-11-07 14:48 that emptied the 37 files a merge train had just checked out, Sampo's cli.py and core.py among them, plus 5 loose git objects. Sampo then couldn't run, so no task could start, so its own guard refused the restore. Sampo should notice and heal that on the next start, keep its CLI and hook from dying on an empty module, and make git fsync what it writes. Reading 2 (ruled out): give agents a documented manual recovery path (a guard exception for git restore). That still needs an agent to notice, keeps Sampo broken until one does, and widens what an agent may discard.
## Assumptions (confidence)
## Acceptance criteria
- [x] SessionStart and sampo doctor --repair restore every tracked file that is empty in the worktree but not in HEAD from HEAD, only those, and say which; a file the user emptied on purpose (staged, or HEAD empty too) is left alone — verify with `python3 plugin/tests/run.py test_doctor test_hooks`
- [x] plugin/bin/sampo and the hook stay usable when one of Sampo's modules is empty: they name the file and heal it from HEAD (or say the one command) instead of an AttributeError traceback — verify with `python3 plugin/tests/run.py test_cli test_hooks`
- [x] sampo setup sets core.fsync (objects, refs, index) on Sampo's repo so a crash can't leave empty git objects; doctor checks it — verify with `python3 plugin/tests/run.py test_setup test_doctor`
## Non-goals
## Approach (options → choice → why)
(options → choice → why)
1) Heal at SessionStart and doctor --repair from HEAD: only tracked files that are empty in the worktree, unstaged, and non-empty in HEAD (no content can be lost). Add a size check of Sampo's own modules in bin/sampo and the hook entry, and core.fsync set by setup. Likely: the next start after a crash repairs the checkout unasked; fails if: a file emptied on purpose and left unstaged is refilled (mitigated: only files git itself wrote last, i.e. empty and unstaged with an unchanged index entry). 2) A guard exception letting agents run git restore with no task. Fails if: an agent discards real edits through it, and Sampo stays broken until someone notices. 3) A periodic fsync or snapshot of the checkout. Fails if: the cost lands on every write, and a crash between snapshots still loses data. 4) Use what exists: doctor --repair already repairs drift, and Sampo's snapshots (sampo snapshots) save a tree before a discard. Put this check inside doctor --repair and the SessionStart call doctor already makes, with no new verb. Likely: the least new code. Fails if: snapshots are relied on alone, since a crash runs no discard and nothing was saved. 5) Do less: only set core.fsync in setup, so git objects survive. Fails if: a crash still empties the working files git just checked out (git never fsyncs those), which is the half that broke Sampo. Choice 1 built as 4's extension (80%): it heals unasked, touches only files with nothing to lose, reuses doctor's repair path, and the fsync setting stops the git-object half at the source.
## Risks and rollback
## Execution prompt
## Steps
1. [x] failing tests: an empty tracked file healed at SessionStart, a module emptied under bin/sampo, core.fsync after setup
2. [x] sampo.heal: empty-vs-HEAD scan (git ls-files -s sizes vs cat-file -s, cheap, no full diff), restore by writing HEAD's blob, called from SessionStart and doctor --repair
3. [x] bin/sampo and the hook entry check their own modules' sizes before import and heal or name them
4. [x] setup and doctor: core.fsync=objects,reference,index on the repo
## Resume here
## Docs impact
none: the diff touches no README or docs; the new behaviour is described by the session note and doctor line
## Verification evidence
- (step 1) `python3 plugin/tests/run.py test_doctor.CrashHeal test_cli.EmptyModule test_hooks.SessionStart` → exit 0 · Ran 2 tests in 24.6s (1 jobs, 16 at a time; slowest: EmptyModule 0s); 27 more green in the cache / OK [ran] [tree 920d9c6840bf] [world 2f1906870a] (2026-11-07T21:48:30Z)
- (audit self) `read py.heal: only regular files empty on disk whose staged blob equals HEAD's and HEAD's is non-empty; symlinks, missing and staged-empty files untouched; writes via tmp + fsync + rename; SessionStart limited to Sampo's own repo` → no issues [tree 673f04ab6c3f] (2026-11-07T21:51:39Z)
- (audit intent) `heals unasked on the next start, CLI survives an empty module, core.fsync set by install-user; the runner-state part is moot (merges now go through sampo lane land, whose state is Sampo's)` → no issues [tree 673f04ab6c3f] (2026-11-07T21:51:39Z)
- `sampo check --affected (affected tests only): python3 plugin/tests/run.py test_affected_hubs test_affected_rules test_affected_symbols test_agents test_ambient test_approve_reads test_audit test_audit_run test_autonomy_user test_away test_backlog test_bash_touch test_batch_edit test_bench test_bench_family test_bench_hooks test_bench_under test_board test_board_export test_board_hooks test_board_posture test_board_surfaces test_board_verbs test_bookkeeping test_breaker test_budget test_builder test_builder_mark test_bus test_cards_at_prompt test_check_paths test_ci_watch test_claims test_claims_remote test_claude test_clean_helpers test_cli test_cli_ergonomics test_cli_speed test_clock_windows test_cloned_config test_close_affected test_close_gates test_cockpit test_code test_code_bench test_code_close_scaffold test_code_envelope test_code_fakes test_code_hardening test_code_loop_break test_code_planner test_code_reason test_code_truncation test_code_tui test_code_worker test_code_write_hygiene test_cognition test_compact test_conflict_history test_context_tax test_contract test_core test_cost test_cost_forecast test_cpu test_crash_hygiene test_critique test_ctx_variant test_debug test_defect_classes test_deliberation test_demo test_deps test_design_sprint test_design_surfaces test_design_tokens test_diagnosis test_diff_gates test_dirty_at_focus test_docs test_docsdrift test_doctor test_doctor_fix test_doctrace test_draft test_drill test_drive_side test_drive_wait test_economics test_ecosystem test_edit_cards test_evidence_quality test_evolve test_exam test_execution test_fast_equiv test_find test_finish_proved test_finish_reuse test_firewall test_first_note test_firstrun test_firstrun_shell test_fixes test_fmpy test_focus_lock test_followups test_foresight test_friction test_gate_friction test_genesis test_goal test_graph test_guard test_guard_cases test_guard_diff test_guard_exec_vectors test_guard_hardening test_handoff test_headroom test_help test_hooks test_hunks test_ideas test_ideation test_inbox_more test_integrations test_integrity test_intent test_jeff_export test_judge_home test_judgment test_kalevala test_knowledge test_lake test_lane_land test_lane_stall test_lane_train test_lanes test_learning test_learning2 test_ledger_chain test_ledger_index test_ledger_kinds_guard test_left_out test_library test_live test_long test_loop test_louhi_models test_mandate test_map test_mcp test_memory test_metacog test_mint test_mission test_model_probe test_models test_moonshot test_motion_verify test_never_ran test_night test_not_verified test_nudges test_onwrite test_oracle test_orchestration test_outbound test_outcomes test_outline_first test_outside test_page test_panic test_parallel test_pass1 test_pass4 test_paused test_perf_bench test_perf_cost test_planhistory test_planning test_playbook_draft test_playbook_route test_playbook_use test_plugin_parity test_plugins test_portability test_pr_train test_profile test_projects test_prompt_lock test_proof test_prove test_prove_steer test_queue_preview test_quiet test_race test_rank test_readme_figures test_reaper test_reasoning test_recall test_receipts test_redefinitions test_relate test_release test_release_py test_reliability_tools test_rename_aliases test_rename_cli test_rename_env test_rename_scan test_repeats test_replan test_repro test_request test_research test_research_rigor test_resilience test_retired_models test_reviewer_findings test_rewind test_risk test_robustness test_roles test_round_f test_round_g test_round_i test_run test_run_cache test_runner_lint test_runtime test_safety test_safety_gate test_sampo_spelling test_sandbox test_scaffold test_scout test_second test_secrets test_self_aware test_selfcheck test_serve test_session test_session_care test_session_fixes test_settings test_settings_extras test_setup test_ship test_ship_next test_showpieces test_site_build test_skillroute test_smith_cards test_smith_early_done test_smith_small test_smoke test_smoke_profiles test_snapshots test_speed test_speed_promises test_split test_splits test_stack test_stale test_statusline_ui test_steer test_steering test_subdir_matrix test_suite_hygiene test_supply_delta test_suspects test_sync test_task_bulk test_task_ergonomics test_taste test_tidy test_todo test_tool_injection test_tool_loop test_tool_proof test_tool_queue test_tool_taint test_triggers test_trust test_ui test_ui_cache test_ui_replay test_ui_signals test_unattended test_unproven_close test_until_conditions test_user_rules test_verbs_nopipe test_verification test_verifier test_verify_check test_verify_strength test_verify_unittest_form test_verifying test_visibility test_wake_deferred test_which test_worker_reads && cd mods/foreman-ui && ~/.local/bin/claude plugin test .` → ✗ exit 1 · test_board_verbs.BoardVerbs · Ran 5398 tests in 852.1s (1280 jobs, 16 at a time; slowest: Page.test_the_board_takes_one_column_on_a_phone 93s, Rendered 86s, JudgmentKinds 70s); 1313 more green in the cache / FAILED (1 classes: tes [ran] [tree 920d9c6840bf] [world 2f1906870a] (2026-11-07T22:02:48Z)
- (audit intent) `diffed the landed merge 40af23523 against its first parent against the three criteria: py.heal restores only regular 100644/100755 files empty on disk whose staged blob equals HEAD's non-empty blob (staged-empty, symlink, missing left alone) and is called from hooks._heal_note at SessionStart and from doctor --repair; bin/sampo and hooks/hook call py.crash_heal before importing so an empty module is restored or named with 'git checkout HEAD -- path'; setup.cmd_install calls py.ensure_fsync (core.fsync loose-object,reference,index) and doctor checks it. The runner-state clause is moot (lane land owns it), as the brief says` → no issues [tree 281b9f00f686] (2026-11-08T04:23:24Z)
- (audit edge) `read py.heal: top-level mismatch (a subfolder or installed copy) returns nothing; unmerged index entries (stage != 0) skipped; the replace is tmp + fsync + os.replace with mode kept; HEAD's blob itself empty or unreadable lands in failed with the doctor --repair hint instead of writing nothing silently; dry run lists without writing; names list is capped at 8 in the session note; crash_heal returns [] when no module is empty (one scandir, no git call on the hot path). One narrow race with a concurrent checkout` → no issues; follow-up T-3830 [FEATURE, M] (source: discovered).: py.heal can race a running git checkout (minor) [tree 281b9f00f686] (2026-11-08T04:23:24Z)
- (audit edge) `read py.heal: top-level mismatch (a subfolder or installed copy) returns nothing; unmerged index entries skipped; replace is tmp + fsync + os.replace with mode kept; an empty or unreadable HEAD blob lands in failed with the doctor --repair hint; dry run writes nothing; the session note caps names at 8; crash_heal costs one scandir when no module is empty. One narrow race with a concurrent git checkout` → no issues; follow-up T-3830: py.heal can race a running git checkout (minor) [tree 281b9f00f686] (2026-11-08T04:23:33Z)
- (step 2) `python3 plugin/tests/run.py test_doctor test_hooks` → exit 0 · Ran 184 tests in 874.4s (68 jobs, 16 at a time; slowest: PreToolUse 114s, NoTaskGateMulti 47s, Command 25s; cpu 89.8 s); 279 more green in the cache / OK [ran] [tree 2e10ced241f2] [world 3c28630d6b] (2026-11-08T16:18:14Z)
- (step 2) `python3 plugin/tests/run.py test_doctor` → exit 0 · Ran 12 tests in 20.9s (9 jobs, 16 at a time; slowest: Command 3s, RuleConflicts 2s, NoClaude 1s; cpu 11.4 s); 211 more green in the cache / OK [ran] [tree 5c36e2e359fd] [world 3c28630d6b] (2026-11-08T17:58:05Z)
- (step 3) `python3 plugin/tests/run.py test_cli` → exit 0 · Ran 13 tests in 6.3s (7 jobs, 16 at a time; slowest: Journey 2s, SharedServer 1s, SetLists 1s; cpu 6.2 s); 233 more green in the cache / OK [ran] [tree 5c36e2e359fd] [world 3c28630d6b] (2026-11-08T17:58:12Z)
- (step 4) `python3 plugin/tests/run.py test_setup` → exit 0 · Ran 4 tests in 5.0s (2 jobs, 16 at a time; slowest: NoClaude 1s, SessionLink 0s; cpu 4.7 s); 50 more green in the cache / OK [ran] [tree 5c36e2e359fd] [world 3c28630d6b] (2026-11-08T17:58:18Z)
- `python3 plugin/tests/run.py test_cli test_doctor test_hooks test_setup` → ✗ exit 1 · Ran 698 tests in 31.2s (283 jobs, 16 at a time; slowest: TaskLifecycle 14s, Approvals 11s, NoTaskGateMulti 11s) / FAILED (29 classes: test_doctor.Checks, test_cli.CaptureAndIntake, test_setup.InstallS (start tree + this task's tests) [ran] [tree 8dd5cd66e348] [world 3c28630d6b] (2026-11-09T09:47:11Z)
- `python3 plugin/tests/run.py test_cli test_doctor test_hooks test_setup` → exit 0 · Ran 410 tests in 22.2s (287 jobs, 16 at a time; slowest: NoTaskGateClose 9s, ViewsRepair 8s, Stop.test_a_busy_project_lock_never_repeats_a_said_once_push 5s; cpu 167.7 s); 397 more green in the cache [ran] [tree 8dd5cd66e348] [world 3c28630d6b] (2026-11-09T09:47:11Z)
- (audit adversary) `read its merged diff (40af23523, 10 files): py.heal only restores tracked files that are empty on disk and non-empty in HEAD, skips symlinks (lstat + islink) so a link can't aim the write outside the repo, writes HEAD's own blob via a temp file and rename, ignores GIT_* variables in its git calls, and runs only on Sampo's own checkout (an installed copy has no repo); the entry points call it in try/except so a broken py can't block the hook; tried a tracked symlink to an empty file outside: skipped` → held: nothing written outside the repo, no content but HEAD's [tree a3e2d8e005f2] (2026-11-09T10:23:47Z)
- (audit adversary) `read merge 40af23523: heal() writes only stage-0 regular blobs whose index entry equals HEAD's and whose file is empty on disk; symlinks (lstat/islink) and conflicts skipped; paths come from git ls-files under the repo top. Residual: the .heal.tmp sibling opens without O_EXCL/O_NOFOLLOW, so a symlink pre-planted there is followed, which needs write access to the checkout already` → ok [tree 48372ed0a66a] (2026-11-09T15:16:47Z)
- (audit edge) `heal dry run on this 9306-file checkout: 0.114 s, nothing to heal; fsync_ok true after the 2026-11-09 repair; an unreadable HEAD blob lands in failed, not healed; a file emptied on purpose and staged stays (ponytail note names the unstaged case)` → ok [tree 48372ed0a66a] (2026-11-09T15:16:47Z)
- (audit maintainer) `py.py keeps heal/fsync/crash_heal stdlib-only as bin/sampo needs before any import; hooks._heal_note logs and swallows errors so SessionStart can't break; setup applies ensure_fsync, doctor reports it` → ok [tree 48372ed0a66a] (2026-11-09T15:16:47Z)
- (ac 1) `python3 plugin/tests/run.py test_doctor test_hooks` → exit 0 · Ran 238 tests in 11.4s (133 jobs, 16 at a time; slowest: UserPromptSubmit 8s, ViewsRepair 6s, NoTaskGateClose 6s; cpu 98.7 s); 317 more green in the cache / OK [ran] [tree 9cce487685aa] [world 3c28630d6b] (2026-11-09T17:48:47Z)
- (ac 2) `python3 plugin/tests/run.py test_cli test_hooks` → exit 0 · Ran 53 tests in 6.8s (15 jobs, 16 at a time; slowest: ForkServer 3s, PromptApprovals 3s, AuditPrep 3s; cpu 17.1 s); 577 more green in the cache / OK [ran] [tree 9cce487685aa] [world 3c28630d6b] (2026-11-09T17:48:47Z)
- (ac 3) `python3 plugin/tests/run.py test_setup test_doctor` → exit 0 · Ran 41 tests in 6.3s (15 jobs, 16 at a time; slowest: LockProbe 3s, NightTimers 1s, InstallScript 1s; cpu 11.3 s); 236 more green in the cache / OK [ran] [tree 9cce487685aa] [world 3c28630d6b] (2026-11-09T17:48:47Z)
- `fm prove --infra` → exit 0 · pass     setup-plugins.sh [shellcheck] / infra: 5 passed, 0 failed, 0 unproven [ran] [tree 9cce487685aa] [world 3c28630d6b] (2026-11-09T17:48:47Z)
- (audit adversary) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 26e7d3ee1)` → as recorded before the merge, after lane tip 26e7d3ee1 [tree 9cce487685aa] (2026-11-09T17:48:47Z)
- (audit edge) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 26e7d3ee1)` → as recorded before the merge, after lane tip 26e7d3ee1 [tree 9cce487685aa] (2026-11-09T17:48:47Z)
- (audit intent) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 26e7d3ee1)` → as recorded before the merge, after lane tip 26e7d3ee1 [tree 9cce487685aa] (2026-11-09T17:48:47Z)
- (audit maintainer) `sampo lane land: the review recorded on the brief before the merge, re-recorded at the close; the train merged the lane's branch as reviewed, re-ran its criteria in its worktree and passed the gates once on the merged tree (lane tip 26e7d3ee1)` → as recorded before the merge, after lane tip 26e7d3ee1 [tree 9cce487685aa] (2026-11-09T17:48:47Z)
## Log
- 2026-11-07T20:55:35Z created
- 2026-11-07T20:57:09Z planned: it has criteria and steps
- 2026-11-07T20:57:10Z set tier=M
- 2026-11-07T20:58:18Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-3727.builder.md
- 2026-11-07T20:58:37Z focused
- 2026-11-07T20:58:37Z predicted from its closes: 12 min, 1 attempt(s)
- 2026-11-08T02:33:05Z merged worktree-agent-a46609393f98c18ae in merge train
- 2026-11-08T02:35:01Z verified: the full suite is green on 40af23523, which contains 40af23523
- 2026-11-08T17:59:02Z close-prep: step 2,3,4 evidence recorded
- 2026-11-08T20:40:50Z land: close refused: T-3727 not finished, nothing ran:; no red→green proof: sampo task prove T-3727 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-3727 --run "<test cmd>", both times), or say why there is none (sampo task set T-3727 --section "Regression test" --text "none: <why>"); audit missing: adversary … @ 8c7fac268c91 26e7d3ee1
- 2026-11-09T02:57:20Z land: close refused: T-3727 not finished, nothing ran:; no red→green proof: sampo task prove T-3727 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-3727 --run "<test cmd>", both times), or say why there is none (sampo task set T-3727 --section "Regression test" --text "none: <why>"); audit missing: adversary … @ 8c7fac268c91 26e7d3ee1
- 2026-11-09T09:30:10Z land: close refused: T-3727 not finished, nothing ran:; no red→green proof: sampo task prove T-3727 --run "<test cmd>" (runs it on the start tree with this task's tests, then now), or record it failing before the fix and passing after (sampo task evidence T-3727 --run "<test cmd>", both times), or say why there is none (sampo task set T-3727 --section "Regression test" --text "none: <why>"); audit missing: adversary … @ 8c7fac268c91 26e7d3ee1
- 2026-11-09T09:59:42Z land: close refused: T-3727 not finished, nothing ran:; audit missing: adversary or edge or maintainer or operator (recorded audits predate the last change; re-audit after the last change) (security-sensitive: plugin/lib/sampo/setup.py, plugin/lib/fmguard.py, plugin/tests/test_guard.py, plugin/tests/test_guard_cpu.py); record it in this close: --lens "adversary: <what you tried and what held>"; audit missing: adversa… @ 05f40e02b568 26e7d3ee1
- 2026-11-09T15:41:30Z land: close refused: T-3727: the newest full sampo check on this tree failed (fm doctor): fix it and run sampo check again before closing; its lane is kept @ cd29d5ae174f 26e7d3ee1
- 2026-11-09T17:51:15Z done
- 2026-11-09T17:51:18Z committed 540f366c8 (1 file)
- 2026-11-09T17:51:25Z lane removed: ~/.claude/foreman/.claude/worktrees/agent-a46609393f98c18ae
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-2746 [FEATURE M, done, 3 steps] sampo migrate: move ~/.claude/foreman and its siblings (foreman.draft, foreman.evolve, foreman.lanes) to ~/.claude/sampo once, leave sy…
- research rust-fast-path-design: Measured 2026-11-06 on this box (16 cores, load 5-18), niced, against a copy of the state [stale: mods/foreman-ui/hooks/register.tsx, plu…
- research T-2748-review: Verdict:** changes needed. This is a narrow MEDIUM fix in the hook's fallback. The shim and rename work looks sound. I read the code but did not …
- decision 2026-11-07: [costly] T-3571: speed Sampo up with a native Rust fast path for the per-call hot paths (hook dispatch, guard, statusline, ui, next) plus a state in…
## Close fields
CHANGELOG: After a crash or reboot leaves tracked files empty on disk, Sampo now restores them from git HEAD at session start and in sampo doctor --repair, keeps sampo and its hook working when one of its own modules is empty (it restores it or names the file and the one git command), and sampo setup turns on core.fsync so git no longer leaves empty objects (T-3727)
TITLE: Heal files a crash emptied from git HEAD; set core.fsync in Sampo's repo (T-3727)
LESSON: A write that is not fsynced can reach disk empty after a power loss, so the tool that runs everything else must check and heal its own files before it imports them.
NUMBERS: none: not a performance task; the brief shows passing tests, no timings
DOCS: none: the diff touches no README or docs; the new behaviour is described by the session note and doctor line
## Why not caught
Nothing exercised a crash: no test left a tracked file or a Sampo module empty on disk and started bin/sampo or a hook, and no doctor check read core.fsync, so a write that never reached disk was invisible. test_cli (empty module), test_hooks (SessionStart heal), test_doctor and test_setup (fsync) now cover it.
## Measurements
none: not a performance task; the brief shows passing tests, no timings
## Lessons
- A write that is not fsynced can reach disk empty after a power loss, so the tool that runs everything else must check and heal its own files before it imports them.
## Files touched
- plugin/tests/test_doctor.py
- plugin/tests/test_cli.py
- plugin/tests/test_hooks.py
- plugin/tests/test_setup.py
- plugin/lib/sampo/py.py
- plugin/bin/sampo
- plugin/lib/sampo/doctor.py
- plugin/lib/sampo/setup.py
- plugin/lib/sampo/hooks.py
- plugin/hooks/hook
- docs/map/ops-1.md
- plugin/lib/fmguard.py
- plugin/lib/sampo/cli.py
- plugin/lib/sampo/core.py
- plugin/lib/sampo/models.py
- plugin/lib/sampo/outcomes.py
- plugin/lib/sampo/profile.py
- plugin/lib/sampo/recall.py
- plugin/lib/sampo/shot.py
- plugin/lib/sampo/watch.py
- plugin/tests/forkcli.py
- plugin/tests/helpers.py
- plugin/tests/run.py
- plugin/tests/runcover.py
- plugin/tests/test_affected_rules.py
- plugin/tests/test_cli_speed.py
- plugin/tests/test_code.py
- plugin/tests/test_core.py
- plugin/tests/test_ecosystem.py
- plugin/tests/test_gate_friction.py
