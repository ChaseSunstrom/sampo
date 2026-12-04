---
id: T-6549
type: FIX
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: trunk-red
created: 2026-11-25T23:34:18Z
updated: 2026-12-02T01:58:45Z
asked: derived
trigger: trunk-red
trigger_key: 2b138799c8f43014
inferred_deps: [T-3538]
inferred_why: T-3538: named in its request
group: trunk red, full-suite class failures
done_in: T-6826
---
# Trunk red: test_cli.HelpRegistrations, test_docexamples.DocExamples,…
## Raw request
> Trunk red: test_cli.HelpRegistrations, test_docexamples.DocExamples, test_docs.PluginFiles, test_kalevala_landed.Landed, test_map_room.MapRoom, test_night.KalevalaNight, test_panels_term.Look, test_panels_term.Width, 5 left out
> 
> The full suite fails these classes on trunk before 6f2cefc41 (the verify of T-3538 found them red on its first parent as well). Fix them or find what turned them red; no merge is reverted for them.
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
- 2026-11-25T23:34:18Z created
- 2026-11-26T01:51:39Z batched into T-6826
- 2026-12-02T01:58:45Z done in T-6826 (batch)
## Follow-ups captured
