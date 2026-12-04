---
id: T-9598
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: trunk-red
created: 2026-12-01T17:04:18Z
updated: 2026-12-03T18:06:15Z
asked: derived
trigger: trunk-red
trigger_key: 9a3f72ed2a054b6c
---
# Trunk red: test_docs.PluginFiles, test_docs.Skills, test_kalevala_landed.Landed,…
## Raw request
> Trunk red: test_docs.PluginFiles, test_docs.Skills, test_kalevala_landed.Landed, test_panels_term.Look, test_panels_term.Width, test_release.PushHold, test_state_write_inventory.StateWriteInventory, test_suite_hygiene.SuiteHygiene
> 
> The full suite fails these classes on trunk before 24d39d810 (the verify of T-5496 found them red on its first parent as well). Fix them or find what turned them red; no merge is reverted for them.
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
- 2026-12-01T17:04:18Z created
- 2026-12-03T18:06:15Z dropped: stale: test_docs, test_kalevala_landed, test_panels_term, test_release, test_state_write_inventory, test_suite_hygiene all green on trunk foreman/build (run.py, OK)
## Follow-ups captured
