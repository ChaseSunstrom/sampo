---
id: T-6364
type: SECURITY
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-25T09:47:51Z
updated: 2026-11-26T01:51:52Z
asked: derived
inferred_deps: [T-6300]
inferred_why: T-6300: named in its request
batched_in: T-6850
---
# Two cut-before-redact leaks left after T-6300: hooks._stamp_lastcmd writes the raw last…
## Raw request
> SECURITY: two cut-before-redact leaks left after T-6300: hooks._stamp_lastcmd writes the raw last command to its lastcmd file with no redaction (T-6300's scan test exempts it), and lanepilot.py ~1605 calls c.redact((text or '')[:N]), cutting before redacting so a secret split at the cut escapes. Route both through core.cmd_for_log / redact-then-fit, and drop the scan test's exemption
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
- 2026-11-25T09:47:51Z created
- 2026-11-26T01:51:52Z batched into T-6850
## Follow-ups captured
