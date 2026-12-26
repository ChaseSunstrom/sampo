# Sampo historical test replay · December 15 UTC

**All 76 methods passed at 9b72e18d7f across two isolated runs.** The last single-environment run had 70 passes. The initial one had 35. This selection was drawn from previous problems. It cannot be used to estimate the pass rate of the entire suite.

At e2ba311fa6, 35 of 76 methods passed. At d688564b80, 51 passed. The 17 recovered methods include 7 whose test bodies were unchanged and 10 with revised test logic. One previously passing method failed in the second run. A source comparison uses the Python syntax tree of each recovered method. Shared helpers, configuration and code under test can also change.

|Revision|Pass|Unsuccessful methods|Failure records|Error records|Elapsed seconds|
|---|---:|---:|---:|---:|---:|
|e2ba311fa6|35|41|41|2|255.004|
|d688564b80|51|25|26|1|223.499|
|cfdee889d0|58|18|19|1|270.881|
|d93a3309ed|70|6|8|0|269.201|
|9b72e18d7f, standard isolation|71 / 71|0|0|0|268.659|
|9b72e18d7f, host ownership|5 / 5|0|0|0|2.312|

The fixed selection draws from earlier failures. Each method counts once, even with several failed subtests. These are diagnostic counts. Neither the selection nor its timing represents daily delivery or the full suite. Some checks ran concurrently. The separate affected-code run at d688564b80 passed 274 tests in 95.3 seconds across 47 jobs at width two. The maintenance suite passed 58 checks in 1.623 seconds.

## Interpretation

Seventeen methods recovered. The unchanged methods cover the original goal start, context compaction, three prompt inventory checks, the process identity inventory and landing records. Some of these measure the declared inventory. They cannot prove end-to-end correctness. The revised methods addressed a held-out recall fixture, two missing lane memory parameters, the write interruption test, the dashboard transition, changelog generation, usage pacing, the slow report schema and two disk size definitions.

The newly failing session-line experiment had already failed at f2f7ecf384. Its input and the other planted changes intentionally share a commit between two comparisons. The second uses a different implementation of one check in memory. A cached negative decision from the first judge could answer for the second. When the timing result also flagged a slowdown the refusal was ineligible for caching, explaining why load could change this result. The comparison above includes the failure.

## Combined code at cfdee889d0

The third run completed the same 76 methods in 270.881 seconds. **58 passed and 18 were unsuccessful** across 12 classes. There were 19 failure records and one error record including subtests. Of 24 methods recovered since e2ba311fa6, 15 had changed test bodies and 9 did not. One originally passing method missed the Stop timing budget in both windows. Its follow-up is recorded separately. The generated growth tests use the body of GateGrowth. Code, fixtures and shared helpers changed between runs.

All 374 affected tests in 64 jobs passed in a separate two-worker run at this code revision in 171.2 seconds, with 253.3 CPU seconds. All 36 changed Python files compiled. This is a local integration check. The fourth run below revisits these failures. Whole-suite acceptance and the real delivery trial remain in [GAPS.md](../GAPS.md).

## Fourth run and follow-up

At d93a3309ed, 70 of 76 passed in 269.201 seconds. The Stop timing check passed. Of the 35 recovered methods, 20 had changes in their bodies. The remaining six were one review order expectation and five installer checks. The actual brief contained a self pass followed by all five review sections. The test now requires that exact sequence and retains the size limit.

In ordinary isolation, the compiler and shell belonged to an unmapped owner. Retesting with their real ownership visible cleared four of the five installer cases. The remaining one failed unexpectedly early. Python recorded per-phase timings and the native program did not. The equivalent reader must agree on outcomes and side effects. Comparing its clock to an interpreter's clock obscured the intended check. The negative controls and real offline build are described in [BASELINE.md](BASELINE.md#direct-hook-comparison--december-15-utc).

At 9b72e18d7f, all 41 original unsuccessful methods passed in the split run. Of these, 21 had changed test bodies and 20 were unchanged by syntax tree comparison. Some of the latter used new shared helpers or different filesystem ownership. This is not evidence of 41 independent production fixes. The five host-ownership cases are marked separately below.

## Reproduction

Use disposable Sampo clones at each of the first four revisions, remove their remotes and isolate process, filesystem and network access. Use a private empty home, temporary root, cache and runtime directory for each run. The plugins and CLI fixtures run only against disposable projects. Use the same Python environment and selector order for each run. In a copy of this report outside the checkouts, extract column one of the method table with this command.

```sh
awk -F'|' '/^\|test_/ {print $2}' HISTORICAL_REPLAY.md > methods.txt
```

Inside each isolated clone run the following command with the path to that selector file. The first four measurements used the same restricted environment. The CI installation, website and machine-specific prerequisites need separate checks before release.

```sh
export PYTHONPATH="$PWD/plugin/lib:$PWD/plugin/tests"
export PATH=/usr/bin:/bin FOREMAN_NO_LOCAL_MODELS=1 FOREMAN_NO_BACKGROUND=1
export SAMPO_SLOTS=2 CARGO_NET_OFFLINE=true
python3 -m unittest $(cat /path/to/methods.txt)
```

For the last revision, split the same list with the commands below. Run the two lists separately with the same unittest command as above. The 71 ordinary tests use the original isolated process, home and network configuration. For the five installer cases, keep the real filesystem ownership of /bin/sh and /usr/bin/cc visible in a private checkout. Confirm that both are owned by UID 0. Keep a separate empty HOME and temporary directory, run without added privileges and disable Internet sockets. The measured run used a transient user service with RestrictAddressFamilies=AF_UNIX and NoNewPrivileges=yes and Landlock filesystem restrictions. There is no special case for a test inside the installer.

~~~sh
grep -v '^test_fast_equiv.Installer' methods.txt > standard.txt
grep '^test_fast_equiv.Installer' methods.txt > ownership.txt
~~~

## Method results

|Method|e2ba311fa6|d688564b80|cfdee889d0|d93a3309ed|9b72e18d7f|Recovered body since e2ba311fa6|
|---|---|---|---|---|---|---|
|test_lanes.LaneRecovery.test_a_run_stop_with_work_left_is_relaunched_as_an_uncommitted_stop_was|pass|pass|pass|pass|pass|—|
|test_lanes.LaneRecovery.test_next_in_full_autonomy_is_the_recovery_with_the_agent_line_and_the_old_notes_are_gone|pass|pass|pass|pass|pass|—|
|test_lanes.RedFirst.test_a_module_function_verify_gets_its_reason_and_no_test|pass|pass|pass|pass|pass|—|
|test_doctor.Checks.test_self_docs_judges_only_the_tasks_own_files_when_it_is_given_them|fail|fail|fail|pass|pass|changed|
|test_fast_equiv.Installer.test_a_build_that_makes_no_file_installs_nothing|fail|fail|fail|fail|pass (host ownership)|unchanged|
|test_fast_equiv.Installer.test_a_built_file_that_differs_from_the_python_hook_is_not_installed|fail|fail|fail|fail|pass (host ownership)|unchanged|
|test_fast_equiv.Installer.test_a_hung_build_is_killed|fail|fail|fail|fail|pass (host ownership)|unchanged|
|test_fast_equiv.Installer.test_the_refusal_says_what_differed|fail|fail|fail|fail|pass (host ownership)|unchanged|
|test_fast_equiv.Installer.test_tool_refusal_reads_each_link_of_the_chain|fail|fail|fail|fail|pass (host ownership)|unchanged|
|test_lanes.VerifyPathLint.test_an_edit_swaps_in_a_replacement_that_already_ran_green|pass|pass|pass|pass|pass|—|
|test_lanes.FoldFollowUp.test_the_48h_share_of_landed_lanes_with_a_follow_up_task|pass|pass|pass|pass|pass|—|
|test_release.PushHold.test_every_landing_path_records_what_it_landed|fail|pass|pass|pass|pass|unchanged|
|test_lane_train.Covered.test_a_suite_criterion_is_covered_by_the_gate_and_its_modules_join_the_gate|pass|pass|pass|pass|pass|—|
|test_lane_train.Covered.test_the_minutes_line_reports_the_criteria_stage_apart|pass|pass|pass|pass|pass|—|
|test_lane_preflight.Preflight.test_no_changelog_lane_gets_the_close_refusal_accept_gives|fail|pass|pass|pass|pass|changed|
|test_prompt_site_inventory.PromptSiteInventory.test_every_network_or_process_function_in_models_is_classified|fail|pass|pass|pass|pass|unchanged|
|test_prompt_site_inventory.PromptSiteInventory.test_every_site_is_listed_and_none_is_stale|fail|pass|pass|pass|pass|unchanged|
|test_prompt_site_inventory.PromptSiteInventory.test_stale_entry_fails_the_same_check|fail|pass|pass|pass|pass|unchanged|
|test_surface_proof.SurfaceProof.test_device_surface_gaps_judges_each_command_with_one_meta_read|pass|pass|pass|pass|pass|—|
|test_tidy.Footprint.test_every_kind_is_sized_per_project_with_count_newest_and_owner|fail|pass|pass|pass|pass|changed|
|test_ahead.Act.test_act_the_open_ahead_captures_are_capped|pass|pass|pass|pass|pass|—|
|test_audit.BriefSizeReal.test_a_security_lane_with_five_lenses_and_six_past_findings_each_is_under_8000|fail|fail|fail|fail|pass|changed|
|test_slow.Slow.test_json_carries_the_same_keys_for_every_verdict|fail|pass|pass|pass|pass|changed|
|test_lanes.FreeFloor.test_doctor_shows_the_shrunk_cap_and_why|pass|pass|pass|pass|pass|—|
|test_migrate.Migrate.test_a_dry_run_writes_nothing|fail|fail|pass|pass|pass|changed|
|test_ship_waits_for_ship.Liveness.test_no_pid_only_check_is_left_outside_the_listed_ones|fail|pass|pass|pass|pass|unchanged|
|test_core.Stages.test_plan_gaps_by_tier|pass|pass|pass|pass|pass|—|
|test_exam_kinds.Kinds.test_zero_a_kind_with_nothing_fixed_is_named_on_its_own_line|pass|pass|pass|pass|pass|—|
|test_exam_kinds.Kinds.test_zero_a_run_of_one_kind_has_no_kind_lines|pass|pass|pass|pass|pass|—|
|test_finish_cheap_first.FinishCheapFirst.test_the_calls_own_lens_lines_count_at_the_tip_and_the_gate_goes_on|fail|fail|pass|pass|pass|changed|
|test_finish_cheap_first.FinishCheapFirst.test_the_lens_stays_counted_when_the_tree_moves_after_the_gates|fail|fail|pass|pass|pass|changed|
|test_lanes.MergeTrain.test_the_trains_lane_check_is_a_child_process|pass|pass|pass|pass|pass|—|
|test_lanes.ReviewBeforeLand.test_an_accepted_tip_is_released_while_the_review_file_is_newer|pass|pass|pass|pass|pass|—|
|test_site_features.SiteFeatures.test_every_verb_is_named_on_a_page_or_excluded_with_a_reason|fail|fail|fail|pass|pass|unchanged|
|test_showcase.Shape.test_every_verb_help_all_lists_is_in_the_command_index|pass|pass|pass|pass|pass|—|
|test_site_sections.Built.test_no_page_names_an_endpoint_or_claude_as_the_orchestrator|fail|fail|fail|pass|pass|unchanged|
|test_standing_steers.BatchSteers.test_T3889_the_sudo_credential_is_never_piped_into_sudo_from_a_file|fail|fail|fail|pass|pass|unchanged|
|test_standing_steers.BatchSteers.test_T4095_aura_has_one_meaning_in_the_repo|fail|fail|fail|pass|pass|unchanged|
|test_standing_steers.BatchSteers.test_T5551_subagents_are_pre_authorized_within_the_budget|error|error|error|pass|pass|unchanged|
|test_disk_pressure.NoRealDisk.test_no_test_file_reads_the_disk_itself|fail|fail|fail|pass|pass|changed|
|test_exam.SmithArm.test_the_smith_arm_answers_each_scenario_through_fm_code_and_is_graded|pass|pass|pass|pass|pass|—|
|test_exam.SmithArm.test_the_taxonomy_reports_each_class_as_a_share_of_scenarios|pass|pass|pass|pass|pass|—|
|test_louhi_pipeline.Bench.test_a_pipeline_that_wins_everywhere_is_adopted_through_the_existing_gate|pass|pass|pass|pass|pass|—|
|test_exam.LanesKind.test_kind_lanes_the_drill_recovers_every_stop_by_its_cause_with_the_stub_s_work_kept|pass|pass|pass|pass|pass|—|
|test_exam_kinds.Compare.test_against_run_compares_with_that_run_or_refuses_by_name|pass|pass|pass|pass|pass|—|
|test_exam_kinds.Compare.test_kind_fell_is_said_first_though_the_total_rose|pass|pass|pass|pass|pass|—|
|test_exam_kinds.Compare.test_spread_needs_two_repeats_on_one_code_and_judges_each_change_by_it|pass|pass|pass|pass|pass|—|
|test_goal.GoalRedBefore.test_no_start_tree_falls_back_to_the_format_check_and_reads_unproven|fail|pass|pass|pass|pass|unchanged|
|test_lane_train.MergedAffected.test_a_red_patch_target_parks_the_lane|pass|pass|pass|pass|pass|—|
|test_exam_think.KeptArmPairs.test_the_cli_verbs_give_what_the_functions_do|pass|pass|pass|pass|pass|—|
|test_prove.InfraFinish.test_infra_finish_a_missing_validator_is_said_once_filed_once_and_never_installed|fail|fail|pass|pass|pass|changed|
|test_site_commands.SiteCommands.test_every_page_is_a_slug_or_a_kind|fail|fail|fail|pass|pass|changed|
|test_steer_audit.LaneStarts.test_first_lane_keeps_its_hard_bar|fail|pass|pass|pass|pass|changed|
|test_steer_audit.LaneStarts.test_queued_start_waits_on_machine_load|fail|pass|pass|pass|pass|changed|
|test_tidy.TidyHygiene.test_quiet_rules_and_ignored_hints_are_listed_not_removed|fail|fail|fail|pass|pass|changed|
|test_audit_run.DenialsOnLedger.test_the_denials_on_the_event_are_cut_to_five_and_each_path_to_200_characters|pass|pass|pass|pass|pass|—|
|test_ci_matrix.CiMatrix.test_the_browser_job_runs_on_every_pull_request_and_blocks_when_red|fail|fail|fail|pass|pass|changed|
|test_perf_cost.DegradeOnPace.test_the_drive_offers_no_side_work_while_ahead_of_pace|fail|pass|pass|pass|pass|changed|
|test_speed_promises.Live.test_the_hook_budgets_hold_in_the_live_bench|pass|pass|fail|pass|pass|—|
|test_steermeter_age.Stamped.test_a_new_row_carries_its_age_in_the_session_and_the_compactions_before_it|fail|pass|pass|pass|pass|unchanged|
|test_accept_restart.ShapeRed.test_a_shape_red_is_held_in_the_old_words_when_the_checker_did_not_change|pass|pass|pass|pass|pass|—|
|test_accept_restart.ShapeRed.test_a_shape_red_is_started_again_when_the_checker_changed_since|pass|pass|pass|pass|pass|—|
|test_showcase.NumbersAndPrivate.test_numbers_and_private_counts_match_the_tree|pass|pass|pass|pass|pass|—|
|test_showcase.NumbersAndPrivate.test_numbers_and_private_scan_finds_no_personal_text|pass|pass|pass|pass|pass|—|
|test_baseline_close.EscalationLockTimeout.test_an_escalation_whose_stamp_stayed_busy_does_not_claim_sampo_next_names_it|pass|pass|pass|pass|pass|—|
|test_cognition.Activation.test_a_past_task_on_the_files_being_touched_now_ranks_first|error|pass|pass|pass|pass|changed|
|test_critique.Brief.test_quoted_phrases_from_the_brief_less_its_verify_commands|fail|fail|pass|pass|pass|changed|
|test_exam.LeanKindGateRules.test_the_self_change_gate_refuses_the_planted_growth_by_its_metric_and_dropping_a_check_flips_it|fail|fail|pass|pass|pass|unchanged|
|test_exam.LeanKindGateSessionLine.test_the_self_change_gate_refuses_the_planted_growth_by_its_metric_and_dropping_a_check_flips_it|pass|fail|pass|pass|pass|—|
|test_exam.LeanKindGateVerb.test_the_self_change_gate_refuses_the_planted_growth_by_its_metric_and_dropping_a_check_flips_it|fail|fail|pass|pass|pass|unchanged|
|test_gate_cap.GateFolderArtifacts.test_folder_artifacts_the_gate_entries_no_run_uses_are_sized_and_named_and_the_cap_leaves_the_gate|fail|pass|pass|pass|pass|changed|
|test_lanes.HeadlessRunnerRefusal.test_an_unknown_runner_is_refused_before_any_process_starts|pass|pass|pass|pass|pass|—|
|test_live.Url.test_url_reprints_what_the_server_wrote|fail|pass|pass|pass|pass|changed|
|test_resilience.Chaos.test_random_lifecycles_crashed_at_a_random_write_stay_consistent|fail|pass|pass|pass|pass|changed|
|test_taste_ledger.Surfaces.test_claude_code_has_a_user_only_command_and_the_directions_skill_ranks_by_it|fail|fail|fail|pass|pass|unchanged|
|test_verification.Bisect.test_the_commit_that_broke_a_recheck_is_captured|pass|pass|pass|pass|pass|—|
