---
id: T-9483
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-01T15:43:54Z
updated: 2026-12-03T17:40:09Z
asked: derived
trigger: lane-stuck
trigger_key: b90ccabd654b1aca
inferred_deps: [T-5444]
inferred_why: T-5444: named in its request
---
# FIX: T-5444's lane stopped for good, and the runner won't resume it
## Raw request
> FIX: T-5444's lane stopped for good, and the runner won't resume it
> lane stuck: T-5444
> CONTEXT: lane ~/.claude/foreman.lanes/T-5444 at bbbd31e697ce holds its work. Its last reasons: - 2026-11-29T02:15:07Z blocked: step 2 (real surface, K-857D81) has no surface run: the land's throughput has no surface command (sampo shot/curl/smoke/concerns show/stories/flow or meta surface_commands), and the land log is not one; the one fix that unblocks the land is committed on this lane (bbbd31e697: fmfleet map bullets left by the fleet revert, test_docs red on trunk, every land stops at …
> DONE-WHEN: its work lands or its task is re-scoped (a person unblocks T-5444: fm task unblock resets its recovery count, so this FIX's builder never runs it)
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
- 2026-12-01T15:43:54Z created
- 2026-12-03T17:40:09Z dropped: stale: T-5444 is dropped, so its lane stops nothing
## Follow-ups captured
