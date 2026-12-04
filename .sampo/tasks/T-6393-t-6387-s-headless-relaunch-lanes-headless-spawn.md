---
id: T-6393
type: SECURITY
tier: L
status: captured
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-25T12:50:22Z
updated: 2026-11-25T12:50:22Z
asked: derived
inferred_deps: [T-6387]
inferred_why: T-6387: named in its request
---
# T-6387's headless relaunch (lanes._headless_spawn) starts claude -p without…
## Raw request
> SECURITY!: T-6387's headless relaunch (lanes._headless_spawn) starts claude -p without lanepilot.fix_argv's confinement (automated security review, 2 HIGH): no allow/deny rules from fix_rules, no --strict-mcp-config with an empty --mcp-config, no --max-budget-usd, no wall-clock timeout, env not from _fix_session_env. builder_proc is stamped after Popen, so two recovers can launch one builder twice, and the argv is untested against the live CLI. One shared headless-session argv builder for the pilot's fixers and relaunched builders (Bash kept for builders, deny rules applied), the stamp taken under a lock before Popen, a timeout watchdog; adversary lens. No headless relaunch runs until this lands.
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
- 2026-11-25T12:50:22Z created
## Follow-ups captured
