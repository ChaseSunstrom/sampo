---
id: T-5566
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-22T05:37:23Z
updated: 2026-11-26T01:49:29Z
steer_method_rate: 0.218
batched_in: T-6606
---
# Act on your own ideas, proposals and improvements without asking the user to review or…
## Raw request
> I approve every idea, I dont need to review them, I trust you, and make sure it helps with your usage and context, etc. to help save your tokens, etc. same with the other things as well
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Act on your own ideas, proposals and improvements without asking the user to review or approve them first. This standing approval covers every kind of suggestion and decision, not only the idea they just heard.
- Prefer ideas that cut token and context usage, and apply them when they fit the work. Examples: concise output, targeted file reads and searches over whole-file dumps, no re-deriving established facts, parallel independent tool calls, trimmed tool output, and saving durable facts to memory so they …
- Don't offer menus of options or ask "should I?" about reversible, in-scope choices. Pick the best one, do it, and give a one-line recommendation or result.
- Carry each approved idea through every surface it touches: code, tests, docs, config and measures. Check it with a concrete verification, such as running tests or confirming that token or context use actually dropped.
- Report faithfully what was changed, what was verified, and what failed or was skipped.
- The standing approval does not cover outward-facing, destructive or irreversible actions. Confirm those first unless the user has explicitly authorized them. That includes publishing or sending content to external services, deleting or overwriting data, pushing, spending money, and sharing private …
- The approval also does not widen the scope of the user's task or override safety and permission rules. A tool call the user denied is not retried verbatim.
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
- 2026-11-22T05:37:23Z created
- 2026-11-26T01:49:29Z batched into T-6606
## Follow-ups captured
