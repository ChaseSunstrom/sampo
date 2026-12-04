---
id: T-4430
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-12T02:29:17Z
updated: 2026-12-03T17:50:02Z
done_in: T-5504
---
# FEATURE: sampo models local off|on: one machine-local switch that makes every profile on…
## Raw request
> FEATURE: sampo models local off|on: one machine-local switch that makes every profile on this machine (loopback address: the discovered server, gpu-*, jeff*) unavailable, with routing falling to the next profile and hooks skipping quietly; the user asked on 2026-11-11 to turn this machine's models off and Sampo had no switch (only a test-only variable that hides discovery)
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
- 2026-11-12T02:29:17Z created
- 2026-12-03T17:50:02Z done in T-5504: done on trunk: models.py:649 local_off(), cli.py:14490 sampo models local off|on, modelup.py:142
## Follow-ups captured
