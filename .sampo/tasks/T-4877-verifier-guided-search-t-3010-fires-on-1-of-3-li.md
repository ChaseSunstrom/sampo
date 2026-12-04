---
id: T-4877
type: FEATURE
tier: M
status: captured
priority: normal
scope: [plugin/lib/sampo/smith.py]
depends_on: []
source: discovered
created: 2026-11-17T06:17:08Z
updated: 2026-11-26T01:50:14Z
batched_in: T-6666
---
# Verifier-guided search (T-3010) fires on 1 of 3 live scenarios: gemma 12B spends its 64…
## Raw request
> Verifier-guided search (T-3010) fires on 1 of 3 live scenarios: gemma 12B spends its 64 turns before reaching a step whose check runs, so no candidates are drawn (research t3010-live-search). Trigger the search on a failing check of any step and when half the turn budget passes with no green check; rerun the arms on the frontier's 12 scenarios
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
- 2026-11-17T06:17:08Z created
- 2026-11-26T01:50:14Z batched into T-6666
## Follow-ups captured
- [ ] FEATURE: smith.py:2482 catching only `(ValueError, OSError)` means any uncaught card exception ends the run. A task to catch broad card failures there and return them as card errors is worth opening (f-5ed7190d discovered)
