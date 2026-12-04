---
id: T-9615
type: FEATURE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-12-01T18:13:42Z
updated: 2026-12-03T18:04:11Z
asked: derived
inferred_deps: [T-5379]
inferred_why: T-5379: named in its request
---
# T-5379 intent note says the acceptance behaviours already exist in base (CHANGELOG line…
## Raw request
> T-5379 intent note says the acceptance behaviours already exist in base (CHANGELOG line ~6806); verify with a red-to-green proof
> (a follow-up captured on T-5379)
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
- 2026-12-01T18:13:42Z created
- 2026-12-03T18:04:11Z dropped: done on trunk: the T-5379 ask-before-state-env-set rule has red-to-green guard tests in plugin/tests/test_guard_sampo.py class StateEnvAsk (lines 194-218: FOREMAN_STATE/FOREMAN_HOME/SAMPO_HOME with sampo ask, SAMPO_HOME=/tmp/x true does not); test_guard_sampo is green on trunk now
## Follow-ups captured
