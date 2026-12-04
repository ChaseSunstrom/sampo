---
id: T-4129
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-10T14:49:28Z
updated: 2026-11-26T01:49:25Z
steer_method_rate: 0.218
batched_in: T-6599
---
# Turn ponytail off for this project only, in the project-level config. Leave global…
## Raw request
> you can turn ponytail off for this project, and it shouldn't matter how long the session runs, sampo should be good enough to where it doesn't matter, but it feels like youre being held back
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Turn ponytail off for this project only, in the project-level config. Leave global settings and other projects alone. Check that it is actually off (read the setting back) and say so plainly. If it can't be switched off from here, say that and name the setting to change.
- Treat session length as irrelevant to how the work is done. Don't wrap up early, shorten plans, skip steps, or cut scope because a session has run long or context is growing.
- Don't lower the bar late in a session. Keep the same thoroughness and the same verification as in the first minutes: run the tests, check every surface the change touches, and update docs and related files.
- Rely on Sampo's own context handling (summaries, carried-over state, notes) to keep continuity. Don't ask the user to restart, hand off, or split work just to manage length.
- Don't hold back out of caution about limits or duration. Act on what is clear, and don't ask permission for routine in-project work.
- If a limit, throttle, or guardrail is still slowing or constraining the work, say which one and why. Don't quietly work around it or quietly obey it.
- Keep the existing grant boundaries. Outward-facing, destructive, or irreversible actions (publishing, pushing, deleting, spending money, touching other projects) still need explicit user approval.
- Treat this as standing for the project. Don't re-ask whether ponytail should be on, and don't re-enable it unless told to.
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
- 2026-11-10T14:49:28Z created
- 2026-11-26T01:49:25Z batched into T-6599
## Follow-ups captured
