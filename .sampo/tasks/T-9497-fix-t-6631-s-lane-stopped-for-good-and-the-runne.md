---
id: T-9497
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:44:28Z
updated: 2026-12-01T15:44:28Z
asked: derived
trigger: lane-stuck
trigger_key: d86e1665327bd1fc
inferred_deps: [T-6631]
inferred_why: T-6631: named in its request
---
# FIX: T-6631's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-6631's lane stopped for good, and the runner won't resume it
> lane stuck: T-6631
> CONTEXT: lane ~/.claude/foreman.lanes/T-6631 at 6f55c5dc8d03 holds its work. Its last reasons: - 2026-11-29T22:25:22Z blocked: Steps 1, 2, 4-8 done with evidence (cpu cap and no-limit tests green; standing keys in plugin/data/sampo.conf). Step 3 (T-3322, sync state to git) cannot run from this lane: sampo sync on moves ~8k briefs into the repo's .sampo/ and must run from the main checkout after trunk unfreezes; the criterion's sampo_state/ path is not the sync's path. Enforcement of usage_…
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-6631: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:44:28Z created
## Follow-ups captured
