---
id: T-6038
type: FIX
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-23T00:25:39Z
updated: 2026-11-26T01:49:47Z
asked: derived
batched_in: T-6628
---
# Base reds seen by T-6020's builder:…
## Raw request
> Base reds seen by T-6020's builder: test_which.Which.test_an_action_choice_is_found_as_its_own_command, test_cloned_config.ClonedConfig.test_settings_commands_and_unread_files_come_first, SuiteHygiene.test_inherited_test_methods_run_only_where_the_docstring_says_reruns on 4 test_ship_waits_for_ship classes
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
- 2026-11-23T00:25:39Z created
- 2026-11-23T00:26:35Z also red on trunk (T-6012 builder): test_pm_reopen.AncestorExitCodes — sampo/train.py _lane_own line 114 reads a git merge-base --is-ancestor exit code as a truth value
- 2026-11-26T01:49:47Z batched into T-6628
## Follow-ups captured
