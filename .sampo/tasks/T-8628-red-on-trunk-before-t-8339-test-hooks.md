---
id: T-8628
type: FIX
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T06:01:18Z
updated: 2026-12-03T17:34:57Z
asked: derived
inferred_deps: [T-8339]
inferred_why: T-8339: named in its request
---
# Red on trunk before T-8339: test_hooks…
## Raw request
> FIX: red on trunk before T-8339: test_hooks PluginPins.test_GuardFriction_an_update_is_never_covered_by_a_pin and StopOnlyWaits (a monitor armed with nothing queued; builders running with nothing queued) fail at ea8e463860 too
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
- 2026-11-30T06:01:18Z created
- 2026-12-03T17:34:57Z dropped: stale: test_hooks.PluginPins and test_hooks.StopOnlyWaits green on trunk (run.py: reused from a green run at the same code, 47 green in the cache)
## Follow-ups captured
