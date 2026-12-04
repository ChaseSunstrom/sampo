---
id: T-9095
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-30T22:12:01Z
updated: 2026-11-30T22:12:01Z
asked: derived
inferred_deps: [T-8359]
inferred_why: T-8359: named in its request
---
# Fmguard state-env ask: select NAME in … and getopts SPEC NAME set a watched name (HOME,…
## Raw request
> fmguard state-env ask: select NAME in … and getopts SPEC NAME set a watched name (HOME, FOREMAN_STATE, CLAUDE_CONFIG_DIR) unread — 'select HOME in /x; do sampo status; done' and 'getopts a: HOME; sampo status' pass with no ask (pre-existing; found in T-8359 round 4 audit)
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
- 2026-11-30T22:12:01Z created
## Follow-ups captured
