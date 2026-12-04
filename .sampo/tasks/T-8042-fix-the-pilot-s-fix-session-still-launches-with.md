---
id: T-8042
type: FIX
tier: S
status: captured
priority: normal
scope: [plugin/lib/sampo/lanepilot.py]
depends_on: []
source: discovered
created: 2026-11-29T14:23:41Z
updated: 2026-11-29T23:28:24Z
asked: derived
batched_in: T-8446
---
# FIX: the pilot's fix session still launches with --agent sampo:fm-builder…
## Raw request
> FIX: the pilot's fix session still launches with --agent sampo:fm-builder (lanepilot.fix_argv, agent=True by default); under --setting-sources user the plugin agent is not found, the same failure as the judge's (T-8028). Check with a real fix-session argv and the reviewer role as --append-system-prompt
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
- 2026-11-29T14:23:41Z created
- 2026-11-29T23:28:24Z batched into T-8446
## Follow-ups captured
