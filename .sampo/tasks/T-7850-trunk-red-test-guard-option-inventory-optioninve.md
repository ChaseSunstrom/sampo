---
id: T-7850
type: FIX
tier: M
status: dropped
priority: urgent
scope: []
depends_on: []
source: trunk-red
created: 2026-11-29T03:40:41Z
updated: 2026-12-03T07:50:52Z
asked: derived
trigger: trunk-red
trigger_key: a2247157fa44dd6a
---
# Trunk red: test_guard_option_inventory.OptionInventory, test_guard.FrictionFalseBlocks,…
## Raw request
> Trunk red: test_guard_option_inventory.OptionInventory, test_guard.FrictionFalseBlocks, test_guard.InterpreterWrites, test_guard.PluginChanges, test_guard_option_inventory.OptionInventory, test_guard_overrefusal.HeredocFilterTail, test_guard_pipes.ScriptPipeShell
> 
> The repo-shape classes fail on trunk at ae624bfa1; a live train lands past them and refuses only a class it turns red itself. Fix them or find what turned them red.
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
- 2026-11-29T03:40:41Z created
- 2026-11-29T23:28:16Z batched into T-8439
- 2026-12-02T08:51:38Z unbatched: T-8439 was dropped
- 2026-12-03T07:50:52Z dropped: stale: OptionInventory, test_guard FrictionFalseBlocks/InterpreterWrites/PluginChanges, HeredocFilterTail and ScriptPipeShell all pass alone on trunk 6cb83238f2 (38 + 96 passed)
## Follow-ups captured
