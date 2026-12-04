---
id: T-7539
type: FIX
tier: M
status: dropped
priority: urgent
scope: []
depends_on: []
source: baseline
created: 2026-11-28T00:51:04Z
updated: 2026-12-03T18:00:40Z
asked: derived
trigger: baseline
trigger_key: 3b8fcf40e6285b93
baseline: true
---
# Baseline red: `python3 plugin/tests/run.py -j 6` fails…
## Raw request
> Baseline red: `python3 plugin/tests/run.py -j 6` fails test_bench_hooks.HotPathImports.test_the_hot_events_load_no_heavy_module, test_big_tiers.TiersUnchanged.test_unchanged_no_bare_tier_literal_left, test_board_posture.BoardPosture.test_tripwire_reads_detached_when_background_is_allowed, test_board_posture.BoardPosture.test_tripwire_starts_at_most_four_readers_at_once, test_child_launch.LaunchSites.test_every_launch_is_routed_through_the_hardened_launcher_or_allowed_with_a_reason, test_cloned_config.ClonedConfig.test_settings_commands_and_unread_files_come_first …. Captured by sampo check: the gates are red, so fix this before new work (it may not be this task's doing).
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-28T00:51:04Z created
- 2026-12-03T18:00:40Z dropped: stale: baseline red classes (test_bench_hooks, test_big_tiers, test_board_posture, test_child_launch, test_cloned_config) all green on trunk foreman/build at edfdf46c83 (run.py, 104 tests OK)
## Follow-ups captured
