---
id: T-10002
type: SECURITY
tier: M
status: captured
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-12-02T10:16:20Z
updated: 2026-12-02T10:16:20Z
asked: derived
---
# The consent-fixture guard accepts a forged marker: a same-uid file reading 'sampo test…
## Raw request
> SECURITY: the consent-fixture guard accepts a forged marker: a same-uid file reading 'sampo test harness: <realpath of plugin/tests/helpers.py>' (no newline) makes harness_guard.refusal return '' so fm_trusting, hook_trusting, train_trusting and release_trusting grant a planted FOREMAN_HOME's standing/allow. Repro: refusal(home, default, tests) on a forged marker returns ''. Fix: keep the fixtures from patching consent_overridden for standalone runs (patch in-process in the runner, or a bypass the guard can't reach)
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
- 2026-12-02T10:16:20Z created
## Follow-ups captured
