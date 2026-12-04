---
id: T-7283
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: trunk-red
created: 2026-11-27T10:00:45Z
updated: 2026-12-01T06:28:01Z
asked: derived
trigger: trunk-red
trigger_key: 6d0e59904de4b068
inferred_deps: [T-4301]
inferred_why: T-4301: named in its request
done_in: T-8335
---
# Trunk red: test_big_tiers.TiersUnchanged, test_cli.HelpRegistrations,…
## Raw request
> Trunk red: test_big_tiers.TiersUnchanged, test_cli.HelpRegistrations, test_design_lint.Site, test_docexamples.DocExamples, test_docs.PluginFiles, test_guard.KnownVars, test_kalevala_landed.Landed, test_map_room.MapRoom, 9 left out
> 
> The full suite fails these classes on trunk before 0829a765c (the verify of T-4301 found them red on its first parent as well). Fix them or find what turned them red; no merge is reverted for them.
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
- 2026-11-27T10:00:45Z created
- 2026-11-29T23:26:12Z batched into T-8335
- 2026-12-01T06:28:01Z done in T-8335 (batch)
## Follow-ups captured
