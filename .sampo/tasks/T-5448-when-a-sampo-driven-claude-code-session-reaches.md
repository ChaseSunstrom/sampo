---
id: T-5448
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-21T20:40:25Z
updated: 2026-11-30T14:39:44Z
steer_method_rate: 0.218
done_in: T-6614
---
# When a Sampo-driven Claude Code session reaches a good stopping point (a task done and…
## Raw request
> can you restart/continue the sessions when they get to a good stopping point and have sampo use all claude code features from the newer versions if it isn't already, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- When a Sampo-driven Claude Code session reaches a good stopping point (a task done and verified, tests green, work committed or checkpointed, no edit or command mid-flight), restart or continue it automatically without waiting to be asked.
- Before restarting, save a handoff: what was done, what remains, the open decisions, the current branch and diff state, and the next concrete step. Resume with the session's own continue/resume mechanism where it exists, so the new session picks up from the handoff and nothing is re-derived.
- Don't restart mid-task, mid-edit, or while tests, builds or other long-running processes are running. If the stopping point is unclear, finish the current unit of work first.
- Verify after each restart that the new session is alive, has the handoff context, and is working on the next step. If it isn't, report that plainly instead of assuming success.
- Keep a queue of next tasks so a restarted session always has something concrete to continue with. If the queue is empty, say so rather than inventing work.
- Audit which Claude Code features Sampo currently uses against the installed and latest Claude Code version (changelog, `--help`, docs). Features to cover include hooks, subagents, skills, slash commands, MCP, memory and CLAUDE.md, plan mode, permission modes, session resume/continue, headless/SDK m…
- Adopt every feature that is missing and relevant, wiring it into Sampo's code, configuration, docs and tests. Update any pinned version or compatibility notes, and add tests or checks showing each adopted feature actually works.
- Re-run this audit whenever Claude Code updates, and when a session restarts, so Sampo doesn't fall behind again.
- Where a new feature replaces a workaround or deprecated behavior in Sampo, migrate to the new feature and remove the old code, rather than keeping both.
- Do all of this directly instead of just recommending it, but keep outward-facing, destructive or irreversible steps behind the user's explicit grant. That covers pushing, publishing, deleting sessions or state, upgrading the global Claude Code install, and spending beyond budget.
- Report at each restart and adoption what changed, what was verified, and what was skipped or failed.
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
- 2026-11-21T20:40:25Z created
- 2026-11-26T01:49:36Z batched into T-6614
- 2026-11-30T14:39:44Z done in T-6614 (batch)
## Follow-ups captured
