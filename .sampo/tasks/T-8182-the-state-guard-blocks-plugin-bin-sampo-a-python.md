---
id: T-8182
type: FIX
tier: M
status: captured
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-29T19:00:17Z
updated: 2026-11-29T23:27:11Z
asked: derived
batched_in: T-8383
---
# The state guard blocks ./plugin/bin/sampo (a Python launcher) as 'a name built at run…
## Raw request
> FIX: the state guard blocks ./plugin/bin/sampo (a Python launcher) as 'a name built at run time': fmguard _state_read (line ~8498, reached from the path-program call at ~8598) walks a non-shell-shebang script's text as shell, so Python like == [...] reads as a computed name (line ~8521). Fix: skip _state_walk when _shebang_interp(head) names a non-shell interpreter, keeping Rule A and _state_code; test in test_guard (StateEnv): ./plugin/bin/sampo next gives no finding, a sh-shebang script setting FOREMAN_STATE still names it. Touches the same function as T-8155: build on top of it. Guard change: adversary review.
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
- 2026-11-29T19:00:17Z created
- 2026-11-29T23:27:11Z batched into T-8383
## Follow-ups captured
