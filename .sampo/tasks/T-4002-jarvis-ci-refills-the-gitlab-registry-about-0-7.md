---
id: T-4002
type: PERFORMANCE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-08T20:42:16Z
updated: 2026-11-08T20:42:16Z
---
# JARVIS CI refills the GitLab registry about 0.7 GB an hour: every pipeline pushes all…
## Raw request
> JARVIS CI refills the GitLab registry about 0.7 GB an hour: every pipeline pushes all seven images, jarvis (31 GB) and jarvis-cosyvoice (39 GB) carry model weights in their layers, so each rebuild adds gigabytes of new blobs (323 untagged manifests on 2026-11-08). In the JARVIS repo: build an image only when its inputs change, mount or download weights at run time instead of baking them in, and export the build cache with mode=min (T-3992)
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
- 2026-11-08T20:42:16Z created
## Follow-ups captured
