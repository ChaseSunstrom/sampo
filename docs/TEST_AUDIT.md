# Test costs and duplicate checks

T-12824 • 15 December 2026 • Sampo only

At 3b1155af41, the read-only source audit parsed 30,378 nonempty test methods with zero unreadable modules. It found 12 groups of equal bodies after removing method names, locations and docstrings. Decorators and literals are significant. At 3b6c1be271 the scan covered 30,628 methods and five groups remained. Their fixtures exercise different cases. We consolidated seven equivalent pairs and retained every distinct input.

## Cost by group

The table ranks historical pairs or triples by the sum of the observed method durations. A separate offline unittest run at 3b1155af41 took 8.961 s for those 25 selectors, including two skips. Method time includes per-test setup and cleanup. Class setup, import and process startup are outside those timers. A group total includes the copy we keep. It is an upper bound on removable test work in that sample. Class costs come from an independent full run and overlap between rows. Never sum them to predict savings.

|Group seconds|Historical selectors and seconds|Local helpers to review|Decision|
|---:|---|---|---|
|2.25939|test_audit_run.AuditRun.test_a_sentence_that_says_there_is_no_finding_names_no_severity • 1.35409<br>test_audit_run.AuditRun.test_no_finding_or_real_finding_a_no_finding_sentence_still_names_no_severity • 0.90530|No direct local helper found|Kept one parser assertion in ParseReplies.|
|1.52256|test_lanepilot.ChangesNeededNotRepeated.test_three_escalated_changes_needed_in_a_row_raise_no_andon • 0.50538<br>test_lanepilot.AwaitingMergeNotRepeated.test_three_lanes_not_awaiting_a_merge_in_a_row_raise_no_andon • 0.50061<br>test_lanepilot.BuilderReturnedNotRepeated.test_three_lanes_with_a_builder_still_out_in_a_row_raise_no_andon • 0.51657|No direct local helper found|Kept the three different wait reasons. Removed the unnecessary builder checkout from the shared setup.|
|1.04165|test_lanes.DoneUnmerged.test_a_done_task_whose_lane_is_merged_is_removed • 0.53946<br>test_lanes.DoneUnlanded.test_a_done_lane_already_on_the_trunk_is_removed • 0.50219|test_lanes.DoneUnlanded.set_done<br>test_lanes.DoneUnmerged.set_done|Kept FEATURE and FIX setups with different task metadata.|
|0.56399|test_site_landing.Landing.test_nothing_loads_from_another_host • 0.28710<br>test_site_sections.Built.test_nothing_loads_from_another_host • 0.27689|No direct local helper found|Kept the ordinary build and the build with an added decision record.|
|0.51026|test_lane_train.StallRoot.test_C_the_hold_line_of_an_exception_waits_out_the_cooldown • 0.24873<br>test_pilotsig.StallRoot.test_C_an_exception_at_this_tip_waits_out_the_cooldown • 0.26153|test_lane_train.StallRoot.ask<br>test_lane_train.StallRoot.exception<br>test_pilotsig.StallRoot.ask<br>test_pilotsig.StallRoot.exception|Kept test_lane_train. Same return marker, exception counter, tip and five-minute cooldown.|
|0.50961|test_lane_train.StallRoot.test_C_the_hold_line_says_the_three_tries_are_spent • 0.25288<br>test_pilotsig.StallRoot.test_C_an_exception_at_this_tip_is_asked_at_most_three_times • 0.25673|test_lane_train.StallRoot.ask<br>test_lane_train.StallRoot.exception<br>test_pilotsig.StallRoot.ask<br>test_pilotsig.StallRoot.exception|Kept test_lane_train. Both used three tries and 600 minutes at the same tip.|
|0.49873|test_lanepilot.StallRoot.test_B_the_sweep_lists_a_lane_whose_builder_never_returned_and_that_awaits_a_merge • 0.25700<br>test_pilotsig.StallRoot.test_B_the_sweep_lists_a_lane_whose_builder_never_returned_and_that_awaits_a_merge • 0.24173|test_lanepilot.StallRoot.awaiting<br>test_pilotsig.StallRoot.awaiting|Kept the waiting list check in test_lanepilot. Both fixtures installed the same tip and merge list.|
|0.49760|test_lanepilot.StallRoot.test_B_a_lane_whose_builder_never_returned_and_not_awaiting_a_merge_says_so • 0.24934<br>test_pilotsig.StallRoot.test_B_a_lane_whose_builder_never_returned_and_not_awaiting_a_merge_says_so • 0.24826|test_lanepilot.StallRoot.awaiting<br>test_lanepilot.StallRoot.gate<br>test_pilotsig.StallRoot.awaiting<br>test_pilotsig.StallRoot.gate|Kept the pilot gate check in test_lanepilot. Both fixtures installed the same gate and waiting state.|
|0.23569|test_selfcheck.SelfCheck.test_fresh_work_is_not_yet_unshipped • 0.12324<br>test_selfcheck.UnshippedFiles.test_fresh_or_shipped_work_files_nothing • 0.11245|test_selfcheck.SelfCheck.git<br>test_selfcheck.SelfCheck.land|Kept SelfCheck. UnshippedFiles used its git and land helpers with the same initialization.|
|0.00148|test_code_retry.Retry.test_a_reasoning_failure_of_a_budgeted_call_is_not_repeated_with_thinking_off • 0.00049<br>test_code_retry.AllReasoningRetry.test_a_budgeted_call_is_still_not_asked_again • 0.00099|No direct local helper found|Kept Retry. Both used isolated state and a 64-token thinking budget with the same reply sequence.|
|0.00042|test_factory_ui.Files.test_no_inline_handlers_style_attributes_or_script_urls • 0.00029<br>test_live_page.Files.test_no_inline_handlers_style_attributes_or_script_urls • 0.00013|No direct local helper found|Kept different HTML roots for factory and live status.|
|unmeasured|test_smith_keep_flaky.Pytest.test_breaking_a_held_pytest_test_is_red_and_fixing_the_red_one_is_green • unmeasured<br>test_smith_keep_split.PytestWarned.test_breaking_a_held_pytest_test_is_red_and_fixing_the_red_one_is_green • unmeasured|No direct local helper found|Kept ordinary and warning-emitting test projects. Both skipped without pytest in the isolated interpreter.|

No helper proved dead after removal. The remaining callers use the same setup and checks. A matching body alone never justifies removal. The analyzer can miss dynamically constructed cases and does not infer whether an input ever failed from a green run cache.

## Expensive setup candidates

The scan flagged 1,365 methods in 586 classes where direct use of self was confined to assertions or subtests. The first ten owners below are ranked by measured class cost. Each row needs inspection for ambient state such as an environment patch, a seeded directory or a global mock.

|Class|Class seconds|Methods to inspect|Fixture|One example|
|---|---:|---:|---|---|
|test_parallel.Parallel|481.11|2|test_parallel.Parallel.setUp|test_scopes_are_compared_as_paths|
|test_lanes.Lanes|210.51|9|test_lanes.Lanes.setUp|test_the_fast_build_names_the_lane_cache_keeps_match_fastbuild|
|test_lane_train.Train|124.39|15|test_lane_train.TrainCase.setUp|test_a_live_land_closes_its_leftovers_wide_whatever_the_load|
|test_louhi_models.BenchAudit|120.52|2|test_louhi_models.BenchAudit.setUp|test_the_night_deadline_is_under_the_nights_own_job_timeout|
|test_hooks.Stop|117.22|1|test_hooks.HookCase.setUp|test_a_lead_is_named_by_a_whole_word_basename_line_or_a_dotted_last_segment|
|test_ship.Ship|110.08|3|test_ship.Ship.setUp|test_forge_scp_remote_host_is_the_part_before_its_first_colon|
|test_code_worker.Worker|107.05|4|test_code_worker.Worker.setUp|test_the_reader_keeps_draining_when_a_callback_fails|
|test_bench.Bench|91.33|6|test_bench.Bench.setUp|test_unattended_claims_of_done|
|test_audit_run.AuditRun|75.23|17|test_audit_run.AuditBase.setUp|test_parse_reads_the_severity_and_a_medium_or_worse_finding_blocks|
|test_exam.ExamAuthors|73.98|2|test_exam.ExamAuthors.setUp|test_reply_parsing_takes_the_last_findings_object_and_survives_junk|

## Measured changes

|Isolated selection|Before|After|Change|
|---|---:|---:|---|
|17 audit parser cases, three runs before deduplication|12.938, 12.897, 13.280 s|0.008, 0.008, 0.008 s|Moved pure checks out of project setup. All 29 relocated parser methods kept their bodies. One redundant assertion was subsequently removed.|
|46 evidence redaction cases|23.392 s|0.095 s|Plain text tests now use RedactionText. Integration tests keep EvidenceRedacts.|
|Seven pilot, shipping and retry classes|76 tests in 18.987 s|70 tests in 18.245 s|Retained each equivalent selector in the owning suite and removed six duplicates. Removed methods accounted for 1.589 s in the first run.|
|Nine pilot wait and escalation cases|3.123 s|1.648 s|Removed nine lane creations, keeping real task records, event histories and positive escalation tests.|
|test_docs.PluginFiles, 16 tests, one run|6.035 s|6.035 s|No code change. Well inside the 60 s budget.|

The last three comparisons are single pairs. Treat these as local measurements subject to load. They cannot be added to predict a full train duration. Parallel execution, test selection and cache reuse determine the actual critical path.

## Reproduction

Run the following on a disposable Sampo checkout of the revision being profiled, using the script from 3b6c1be271 or later.

    python3 scripts/sampo_test_audit.py PROFILE.json --tests plugin/tests

PROFILE.json accepts the test runner's class-to-seconds dictionary. For a method-level run, add keys of the form module.Class.test_name with numeric seconds between unittest startTest and stopTest. Omit skips. Complete groups sort by method sum. For incomplete groups the tool reports a missing duration and falls back to class cost for review order. The scan does not import tests or execute their setup.

For the seven-class comparison run test_pilotsig.StallRoot, test_lanepilot.StallRoot, test_lane_train.StallRoot, test_selfcheck.SelfCheck, test_selfcheck.UnshippedFiles, test_code_retry.Retry and test_code_retry.AllReasoningRetry sequentially at 1f96ad6b7e and 02ffe828d6. For wait cases compare the four WaitStateCase subclasses at d432204b20 and 4c525c8c29. Use isolated project state and no live workers. See REPORT.md for rollback revisions.
