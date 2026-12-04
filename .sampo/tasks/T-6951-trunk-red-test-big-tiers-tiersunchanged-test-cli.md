---
id: T-6951
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: trunk-red
created: 2026-11-26T20:41:59Z
updated: 2026-12-01T06:28:00Z
asked: derived
trigger: trunk-red
trigger_key: 3bbcee4416f55bf5
inferred_deps: [T-3971]
inferred_why: T-3971: named in its request
done_in: T-8335
---
# Trunk red: test_big_tiers.TiersUnchanged, test_cli.HelpRegistrations,…
## Raw request
> Trunk red: test_big_tiers.TiersUnchanged, test_cli.HelpRegistrations, test_docexamples.DocExamples, test_docs.PluginFiles, test_guard.KnownVars, test_kalevala_landed.Landed, test_map_room.MapRoom, test_night.KalevalaNight, 7 left out
> 
> The full suite fails these classes on trunk before 51220b14b (the verify of T-3971 found them red on its first parent as well). Fix them or find what turned them red; no merge is reverted for them.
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
- 2026-11-26T20:41:59Z created
- 2026-11-29T23:26:12Z batched into T-8335
- 2026-12-01T06:28:00Z done in T-8335 (batch)
## Follow-ups captured
