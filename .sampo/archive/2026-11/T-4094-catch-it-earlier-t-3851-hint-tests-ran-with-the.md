---
id: T-4094
type: FEATURE
tier: S
status: dropped
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-09T16:42:49Z
updated: 2026-11-09T16:43:01Z
---
# Catch it earlier (T-3851): hint tests ran with the skills already present; nothing…
## Raw request
> T-3851 (A running session never learns a skill that landed after it started, nor one renamed under a new plugin name: parlor's session (started 2026-11-07 10:50, plugin still 'foreman') never listed readme-visuals (landed 19:59), so the README hint 'load: Skill sampo:readme-visuals' named a skill it couldn't load) wasn't caught before it shipped: hint tests ran with the skills already present; nothing modelled a session older than its plugin's skills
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
- 2026-11-09T16:42:49Z created
- 2026-11-09T16:43:01Z dropped: duplicate: the auto-captured catch-it-earlier note for T-3851; its test now models a session older than a skill
## Follow-ups captured
