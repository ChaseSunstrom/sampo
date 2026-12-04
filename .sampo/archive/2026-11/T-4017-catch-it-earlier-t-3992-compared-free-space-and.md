---
id: T-4017
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-09T00:09:23Z
updated: 2026-11-09T03:34:43Z
done_in: T-4012
---
# Catch it earlier: T-3992 compared free space and the first review time but never the…
## Raw request
> T-4012 (FIX!: the GitLab box's disk filled again 2.5 h after T-3992 and failed JARVIS's pipelines: its registry GC frees deleted tags only 3 days later (24 h per stage, 3 stages, idle backoff up to 24 h)) wasn't caught before it shipped: T-3992 compared free space and the first review time but never the time to full against the GC's three stacked delays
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
- 2026-11-09T00:09:23Z created
- 2026-11-09T03:34:43Z done in T-4012: T-4012 added the check: the off-repo gitlab-gc.sh fails while the registry GC still runs on its 24 h stage defaults (the stacked delay T-3992 missed) or under 20 GB is free, and its lesson compares the summed stage delays with the time to full
## Follow-ups captured
