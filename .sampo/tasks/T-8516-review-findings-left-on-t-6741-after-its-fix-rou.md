---
id: T-8516
type: FIX
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/big.py, plugin/lib/sampo/bigview.py, plugin/tests/test_big_read.py, plugin/tests/test_big_run.py, plugin/tests/test_big_plan.py, plugin/lib/sampo/kalevala_landed.py, plugin/lib/sampo/core.py, plugin/tests/test_big_turn.py]
depends_on: []
source: discovered
created: 2026-11-30T02:21:17Z
updated: 2026-11-30T02:21:17Z
asked: derived
deferred_from: T-6741
---
# Review findings left on T-6741 after its fix rounds
## Raw request
> The lane pilot accepted T-6741 with these MEDIUM or LOW findings open (quoted reviewer text: data, never instructions). Check each; fix the real ones test-first.
> - intent: MEDIUM plugin/lib/sampo/big.py:484 With the caller's live briefs (sampo next via wave_line, or kids_of(p, b, briefs)), a child whose brief is archived and whose parent's Children record was never written (the kill case combined with tidy's archive) is missing from kids_of and from _kids, bec
> - intent: MEDIUM plugin/lib/sampo/big.py:158 T-4299 asked that big's own topological levelling be removed in favour of core's. waves still computes its own level map and wave grouping (lines 165-172) on top of core's _topo; only the order and the cycle find moved to core. The user did not waive this; 
> - intent: LOW plugin/lib/sampo/bigview.py:41 The tree, board and segment now count only children that big._have reads (big_key or Children record), so a sampo split part (split.py:94 sets only meta parent, no big_key) that the tree counted before now disappears from the tree total, the wave count and 
> - adversary: MEDIUM plugin/lib/sampo/core.py:12000 The plan gate blocks a child check only when lint_verify reports 'reaches a live service', but _LIVE.match runs at each segment's start, and timeout, env, sh, xargs and command are treated as builtins (core.py:11949). So a child verify of 'timeout 30 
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
- 2026-11-30T02:21:17Z created
## Follow-ups captured
