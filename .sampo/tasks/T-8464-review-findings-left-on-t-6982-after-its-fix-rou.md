---
id: T-8464
type: FIX
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/lanes.py, plugin/lib/sampo/claude.py, plugin/tests/test_lanes.py, plugin/tests/test_hooks.py, plugin/lib/sampo/hooks.py]
depends_on: []
source: discovered
created: 2026-11-29T23:31:55Z
updated: 2026-11-29T23:31:55Z
asked: derived
deferred_from: T-6982
---
# Review findings left on T-6982 after its fix rounds
## Raw request
> The lane pilot accepted T-6982 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - intent: MEDIUM plugin/lib/sampo/lanes.py:1531 The request says a builder_returned stamp newer than the builder's start must count as stopped, but stopped() also requires _quiet_since_return (lanes.py:2062: no file or commit in the lane newer than the return +2 s, or HEAD still at returned_tip). So a
> - intent: LOW plugin/lib/sampo/lanes.py:12677 The 60 s memo in _quiet_since_return keys only on the brief's stamps, not on the lane's contents, so a lane write after a cached 'quiet' answer is not seen for up to 60 s and stopped() keeps reading the builder as returned and quiet (the cache is a behavio
> - maintainer: MEDIUM plugin/lib/sampo/lanes.py:2193 stop_causes documents that fresh re-reads the lanes instead of the 60 s cache (lanes.py:2165), but the new ended test calls _quiet_since_return(b) (lanes.py:12673) without passing fresh, so a fresh=True call in a process that already asked stopped() 
> - maintainer: LOW plugin/lib/sampo/lanes.py:2192 The same three-part predicate (_returned_since_launch and _quiet_since_return and not _pilot_has_b) is written out twice, at stopped() (lanes.py:1531) and at stop_causes (lanes.py:2192-2193), so the next edit to one copy will drift from the other.
> - maintainer: LOW plugin/lib/sampo/lanes.py:12679 _quiet_since_return adds a fourth hand-rolled FM_STALL_CACHE_S TTL cache with its own env parse, alongside the parses in stalled (lanes.py:1548-1551), _returned_park (lanes.py:1765-1768) and core.py:9489, and it is named as a sibling of _returned_quiet
> - maintainer: LOW plugin/lib/sampo/lanes.py:2163 The stop_causes docstring still names _returned_quiet as the ended test, and the recover docstring at lanes.py:2434 does the same, but the code now uses _returned_since_launch and _quiet_since_return and not _pilot_has_b (lanes.py:2192-2193), so the doc
> - maintainer: LOW plugin/lib/sampo/lanes.py:2192 The stop_causes ended test now requires a strict launch (return after builder), where the old code used _returned_quiet's non-strict _builder_returned, so a relaunch sharing the return's second is no longer ended in stop_causes; the only test of that ca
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
- 2026-11-29T23:31:55Z created
## Follow-ups captured
