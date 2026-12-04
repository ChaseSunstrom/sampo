---
id: T-8053
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-29T15:05:00Z
updated: 2026-11-29T23:26:49Z
asked: derived
batched_in: T-8366
---
# Catch it earlier (T-5796): test_rename_aliases, test_run.EnvClassified, test_left_out…
## Raw request
> T-5796 (Trunk shape reds after the night trains: alias shims (fmpulse, fmtargets, fmdeadfeatures, fmpilotsig), unclassified env names (LANE_PILOT, PILOT, PILOT_VERB, CARD_ORIGIN, PROCESS_TIER), silent cuts (lanes.py ~5009/5104, pulse.py ~142), rename_scan baseline 14 vs 13, workflow_stages namespace, fm-fixer/fm-resolver report cap) wasn't caught before it shipped: test_rename_aliases, test_run.EnvClassified, test_left_out and test_agent_report_cap would have caught each; lanes ran only their own modules and the shape stage ran after the merge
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
- 2026-11-29T15:05:00Z created
- 2026-11-29T23:26:49Z batched into T-8366
## Follow-ups captured
