---
id: T-3862
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-08T06:08:46Z
updated: 2026-11-26T01:49:49Z
steer_method_rate: 0.218
batched_in: T-6631
---
# Take the lead on the user's software work: plan, prove and finish it end to end without…
## Raw request
> you can drive and create the skills/routing too
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Take the lead on the user's software work: plan, prove and finish it end to end without waiting for step-by-step direction. Choose the next step yourself and report outcomes, rather than offering options.
- Create Sampo skills and routing yourself when the work needs them, including new skills, new routes, and changes to how tasks are matched to skills or agents. Don't just suggest them.
- Before creating one, look for an existing skill or route that already covers the need. Extend or fix that one instead of adding a duplicate or overlapping route.
- Give each new skill a clear name, a one-line trigger description saying when it applies, concrete steps, and the inputs and outputs it expects. Give each new route an unambiguous match condition and a defined fallback.
- Wire in every surface a skill or route touches: the skill file, the routing table or config, references from related skills, docs or index entries, and any tests or fixtures.
- Prove each change works before calling it done. Run a sample task that should hit the new route, confirm it resolves to the intended skill, and confirm nearby existing routes still resolve as before. Report failures with their output and say plainly what was skipped.
- Keep changes reversible and scoped. Read any file before overwriting or editing it, and make additive changes rather than rewriting existing skills or routes wholesale.
- This grant covers creating and editing skills and routing locally. Ask first before anything outward-facing (pushing, publishing, sharing, or sending content to external services), anything destructive (deleting or replacing existing skills or routes), or spending beyond the stated budget.
- Apply the grant to later sessions and to related work such as skill refinements, routing fixes and new task types. Don't treat it as a one-off for the current task, and don't ask again for each new skill or route inside this scope.
- After acting, give the user a brief summary of what was created or changed, where it lives, how it was verified, and how to undo it.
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
- 2026-11-08T06:08:46Z created
- 2026-11-26T01:49:49Z batched into T-6631
## Follow-ups captured
