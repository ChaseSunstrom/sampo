---
id: T-5996
type: FEATURE
tier: M
status: done
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-22T21:32:05Z
updated: 2026-12-03T03:18:18Z
asked: derived
done_in: T-6808
---
# Builders run the cheap repo-shape scans (EnvClassified, left_out, docs) before their…
## Raw request
> Builders run the cheap repo-shape scans (EnvClassified, left_out, docs) before their final commit: T-5706's last round added FOREMAN_PILOT_MAIN and parked the land 15:30. sampo lane start/close should run the repo-shape classes on the tip commit itself and refuse a return whose tip fails them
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
- 2026-11-22T21:32:05Z created
- 2026-11-25T09:19:54Z steer: 2026-11-25 the land parked T-6310 after a 9-min train on test_rename_scan.RenameScan (a lane added two user-visible Foreman strings); the builder ran test_left_out and test_docs but not test_rename_scan. Pick the cheap scans from train.shape_classes(lane files) so the builder runs every class the land's shape stage would
- 2026-11-26T01:51:29Z batched into T-6808
- 2026-12-03T03:18:18Z done in T-6808 (batch)
## Follow-ups captured
