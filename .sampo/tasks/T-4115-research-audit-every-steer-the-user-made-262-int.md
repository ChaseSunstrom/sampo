---
id: T-4115
type: RESEARCH
tier: L
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-10T14:30:30Z
updated: 2026-11-10T14:40:30Z
---
# RESEARCH: audit every steer the user made (262 interactive messages 2026-10-14..11-10,…
## Raw request
> RESEARCH: audit every steer the user made (262 interactive messages 2026-10-14..11-10, the logged steers, 870 user tasks): what each pointed out, the signal Sampo had, why nothing caught it unprompted (structural root, grounded in code), whether its fix held; roots ranked with a detector each, exists/partial/new; plus asks never delivered. CONTEXT: the user, 2026-11-10: "I will also want you to look through every steer I did, and why sampo never saw it or fixed it without me having to say something, and more". Sampo's miss ledger (selfaware.py, prompt-hook regexes since T-3126) has logged 13 misses in all, 0 catches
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
- 2026-11-10T14:30:30Z created
- 2026-11-10T14:35:17Z evidence (2026-11-10, found by hand): the JARVIS sync failed 11 times in a row from 06:47 ('not a valid object': the box's own session had committed a Sampo fix, 9d09d60c) and nothing surfaced it: the land loop prints the sync's last 2 lines into land.log, which nobody reads unless asked; the same shape as the jeff-serve outage (exam scored it as zeros). Root to rank: background jobs' failures land in logs no detector reads
- 2026-11-10T14:40:30Z audit delivered: research/steer-audit-2026-11-10.md (+ ~/.cache/claude-ops/steers/audit.jsonl, 134 rows); spot-checked: _KEEP_GOING anchored ^…$ (hooks.py:1719), _FULL_AUTO an exact set (core.py:3433), selfaware's sweep scheduled nowhere: all three hold. Roots filed: T-4118 (act and escalate), T-4119 (grants anywhere), T-4120 (idle capacity), T-4121 (ship lag), T-4122 (machine load), T-4123 (stale blocks), T-4124 (steers teach), T-4125 (child sessions); logged on T-3755 (UI self-QA), T-4108 (progress), T-4109 (monitor)
## Follow-ups captured
