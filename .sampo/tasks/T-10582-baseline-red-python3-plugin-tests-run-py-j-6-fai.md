---
id: T-10582
type: FIX
tier: M
status: captured
priority: urgent
scope: []
depends_on: []
source: baseline
created: 2026-12-03T20:29:57Z
updated: 2026-12-03T20:29:59Z
asked: derived
trigger: baseline
trigger_key: cd551b07d707afa0
baseline: true
filed_classes: test_backtest.Backtest, test_builder.Contract, test_cardauthor.Grow, test_claude_gate.ClaudeGate, test_close_one_view.Guard, test_code.TaskRun, test_code_planner.VerifyDoor, test_code_worker.Worker, test_core.LazyPatterns, test_discovered_fold.Fold, test_exam.LanesKind, test_export.CallingCards, test_fast_equiv.Installer, test_friction.FailureClasses, test_integrations.Glance, test_judgment.SteerChecks, test_local_builder_resume.LocalRunTrailers, test_night.Night, test_panels_html.Browser, test_panic.Panic, test_postmerge.PmShapeFirst, test_profile.Profile, test_readme_figures.Check, test_rules_headroom.RulesHeadroom, test_secrets.Secrets, test_serve.HeldStartWaits, test_ship_waits_for_ship.DeadWait, test_ship_waits_for_ship.Liveness, test_ship_waits_for_ship.Phases, test_ship_waits_for_ship.ShipWaits, test_site_build.NoBareNulls, test_site_sections.ProvingLayout, test_small_cards.FillToThirtyThousand, test_split.ParentAllPartsClosed, test_state_override.Overridden, test_statusline_ui.StatuslineUi, test_task_verbs_in_lane.BuilderTaskInLane, test_train.ExcuseSitesKnownRed, test_urge_is_no_task.Urge, test_verify_check.VerifyCheck
---
# Baseline red: `python3 plugin/tests/run.py -j 6` fails…
## Raw request
> Baseline red: `python3 plugin/tests/run.py -j 6` fails test_backtest.Backtest.test_calling_card_bad_hand_pattern_is_refused, test_backtest.Backtest.test_calling_card_counts_result_bytes_in_utf8, test_backtest.Backtest.test_calling_card_counts_the_hand_runs_it_replaces, test_backtest.Backtest.test_calling_card_ignores_a_read_of_the_same_words, test_backtest.Backtest.test_calling_card_matches_the_command_not_its_description, test_backtest.Backtest.test_calling_card_reads_only_the_first_2000_characters_of_a_command …. Captured by sampo check: the gates are red, so fix this before new work (it may not be this task's doing).
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] the classes red on the base pass: test_backtest.Backtest, test_builder.Contract, test_cardauthor.Grow, test_claude_gate.ClaudeGate, test_close_one_view.Guard, test_code.TaskRun, test_code_planner.VerifyDoor, test_code_worker.Worker, test_core.LazyPatterns, test_discovered_fold.Fold, test_exam.LanesKind, test_export.CallingCards, test_fast_equiv.Installer, test_friction.FailureClasses, test_integrations.Glance, test_judgment.SteerChecks, test_local_builder_resume.LocalRunTrailers, test_night.Night, test_panels_html.Browser, test_panic.Panic, test_postmerge.PmShapeFirst, test_profile.Profile, test_readme_figures.Check, test_rules_headroom.RulesHeadroom, test_secrets.Secrets — verify with `python3 plugin/tests/run.py -j 6 test_backtest.Backtest test_builder.Contract test_cardauthor.Grow test_claude_gate.ClaudeGate test_close_one_view.Guard test_code.TaskRun test_code_planner.VerifyDoor test_code_worker.Worker test_core.LazyPatterns test_discovered_fold.Fold test_exam.LanesKind test_export.CallingCards test_fast_equiv.Installer test_friction.FailureClasses test_integrations.Glance test_judgment.SteerChecks test_local_builder_resume.LocalRunTrailers test_night.Night test_panels_html.Browser test_panic.Panic test_postmerge.PmShapeFirst test_profile.Profile test_readme_figures.Check test_rules_headroom.RulesHeadroom test_secrets.Secrets`
- [ ] the classes red on the base pass: test_serve.HeldStartWaits, test_ship_waits_for_ship.DeadWait, test_ship_waits_for_ship.Liveness, test_ship_waits_for_ship.Phases, test_ship_waits_for_ship.ShipWaits, test_site_build.NoBareNulls, test_site_sections.ProvingLayout, test_small_cards.FillToThirtyThousand, test_split.ParentAllPartsClosed, test_state_override.Overridden, test_statusline_ui.StatuslineUi, test_task_verbs_in_lane.BuilderTaskInLane, test_train.ExcuseSitesKnownRed, test_urge_is_no_task.Urge, test_verify_check.VerifyCheck — verify with `python3 plugin/tests/run.py -j 6 test_serve.HeldStartWaits test_ship_waits_for_ship.DeadWait test_ship_waits_for_ship.Liveness test_ship_waits_for_ship.Phases test_ship_waits_for_ship.ShipWaits test_site_build.NoBareNulls test_site_sections.ProvingLayout test_small_cards.FillToThirtyThousand test_split.ParentAllPartsClosed test_state_override.Overridden test_statusline_ui.StatuslineUi test_task_verbs_in_lane.BuilderTaskInLane test_train.ExcuseSitesKnownRed test_urge_is_no_task.Urge test_verify_check.VerifyCheck`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T20:29:57Z created
## Follow-ups captured
