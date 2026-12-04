---
id: T-3457
type: RESEARCH
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-06T16:09:40Z
updated: 2026-11-27T02:12:46Z
friction_at: 2026-11-06T16:09:40Z
batched_in: T-6616
---
# Improve fm folder: sampo mission + sampo ideas from the user's friction
## Raw request
> why is there a .foreman and .sampo folder? also why was the rune page on the website not updated to be kalevala?and the demo video in the readme not rerecorded
> (the user's friction with fm folder: run fm mission --request on it, then sampo ideas, then a build round)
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
- 2026-11-06T16:09:40Z created
- 2026-11-26T01:49:37Z batched into T-6616
- 2026-11-27T02:12:46Z finding: .sampo is the mirrored briefs folder (README says so); no .foreman folder in this checkout. Demo recordings demo/demo.mp4 and demo/live.mp4 last changed in git 2026-11-08; re-recording runs a real Claude turn (record_live.py), so it needs a go-ahead under current usage pacing. site/genesis/index.html already has the Kalevala view toggle (vs-kalevala); the published copy needs a rebuild and deploy, which is outward-facing.
## Follow-ups captured
