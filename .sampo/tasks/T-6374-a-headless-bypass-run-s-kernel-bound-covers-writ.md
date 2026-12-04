---
id: T-6374
type: SECURITY
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-25T10:17:43Z
updated: 2026-11-26T01:50:42Z
asked: derived
inferred_deps: [T-6237]
inferred_why: T-6237: named in its request
batched_in: T-6719
---
# A headless bypass run's kernel bound covers writes only: its Bash can read the Claude…
## Raw request
> SECURITY: a headless bypass run's kernel bound covers writes only: its Bash can read the Claude login file under the config dir and send it over the network (adversary lens on T-6237). The run needs the network, so bound reads instead: deny reads of the login and credential files to the run's tools (guard rule plus a Landlock read bound that grants the config dir's needed files only), with a test that a confined child cannot read the login file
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
- 2026-11-25T10:17:43Z created
- 2026-11-26T01:50:42Z batched into T-6719
## Follow-ups captured
