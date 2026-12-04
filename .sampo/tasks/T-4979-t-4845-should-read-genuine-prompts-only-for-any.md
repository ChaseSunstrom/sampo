---
id: T-4979
type: FEATURE
tier: L
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-18T10:17:36Z
updated: 2026-11-18T11:48:10Z
done_in: T-4845
---
# T-4845 should read `genuine_prompts` only for any authorization decision.…
## Raw request
> T-4845 should read `genuine_prompts` only for any authorization decision. `away.py:20-24`, `selfaware.py:113` and `steer.py:297` read raw prompts, which is fine for statistics but not for trust
> (a follow-up captured on T-3327)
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
- 2026-11-18T10:17:36Z created
- 2026-11-18T11:48:10Z done in T-4845: its steer fix (only a hook-signed prompt is expanded) is in T-4845's lane with a test
## Follow-ups captured
