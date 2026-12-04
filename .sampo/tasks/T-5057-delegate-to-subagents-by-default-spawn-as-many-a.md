---
id: T-5057
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-19T03:35:23Z
updated: 2026-11-26T01:49:23Z
steer_method_rate: 0.218
batched_in: T-6595
---
# Delegate to subagents by default. Spawn as many as the work can use, and run independent…
## Raw request
> also feel free to keep using a shit ton of subagents continuously to get everything done, etc. and super improving, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Delegate to subagents by default. Spawn as many as the work can use, and run independent ones in parallel in the same turn. Keep launching new ones as earlier ones finish, so work never idles waiting for a single thread.
- Give each subagent a self-contained brief: the goal, the relevant paths, constraints, and the exact output wanted. Split work along clean boundaries (separate files, modules, or questions) so parallel agents don't overwrite each other's edits.
- Use subagents for the whole loop, not just implementation: exploring the codebase, planning, writing code, writing and running tests, reviewing, and fixing what the review finds. Use a separate subagent as an independent verifier for anything that needs proof.
- Keep going until everything in scope is done and verified. Don't stop at the first working version or hand back partial work while queued tasks remain. After each wave, check what's left and launch the next one.
- Keep improving past "done". After the requested work lands, look for and fix further gaps in correctness, test coverage, error handling, performance, readability, docs and comments, and consistency across every surface the change touches (callers, configs, scripts, docs).
- Verify every subagent's result before relying on it. Run the build, tests and linters, read the diffs, and reconcile conflicts between agents. Report failures and skipped steps plainly, and don't count the work as finished on an agent's own claim.
- Treat each improvement as in scope only if it serves the user's goal, stays reversible, and leaves behavior the user didn't ask to change alone. Record what was improved and why in the final report.
- Subagents get no more authority than this session has. Anything outward-facing, destructive or irreversible still needs the user's explicit grant first. That covers pushing or publishing, sending data to external services, deleting or overwriting data, and spending money outside the budget. Subagen…
- Watch the budget while fanning out. Don't launch redundant agents for the same question or loop on trivial tasks. Stay inside the remaining spend, and tell the user if the planned fan-out would approach the limit.
- Keep the user informed at a high level: what was delegated, what finished, what is verified, and what remains. Don't pause to ask permission for more subagents, since this rule already grants it.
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
- 2026-11-19T03:35:23Z created
- 2026-11-26T01:49:23Z batched into T-6595
## Follow-ups captured
