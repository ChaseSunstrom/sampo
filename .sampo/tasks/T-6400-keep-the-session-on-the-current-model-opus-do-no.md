---
id: T-6400
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-25T13:23:29Z
updated: 2026-11-29T22:18:18Z
asked: derived
steer_method_rate: 0.218
group: user steers on cost and automation
done_in: T-6680
---
# Keep the session on the current model (Opus); do not switch models, and do not suggest…
## Raw request
> I'll keep you as opus, but just try to reduce turns and cost as much as possible, etc. So dont stop, but don't take turns, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Keep the session on the current model (Opus); do not switch models, and do not suggest or make model changes as a way to save cost.
- Minimize turns and cost across all work: batch independent tool calls in parallel in one response, and prefer a single well-aimed command or edit over many small exploratory steps.
- Use the cheapest adequate tool for each need (targeted Grep/Glob/Read with offsets or limits instead of whole-file reads or broad shell sweeps), and do not re-read or re-derive what is already known in the conversation.
- Keep output terse: no restating the task, no option surveys, no long recaps; give a recommendation or the result, with brief reporting of outcomes.
- Do not stop to ask or check in on routine decisions; keep working autonomously through the whole task to completion, making reasonable choices and proceeding without pausing for confirmation.
- Do not trade away correctness for savings: still verify work (run the relevant tests or checks once, at the right point) and report failures or skipped steps faithfully.
- Keep the exceptions: still confirm before outward-facing, destructive, or irreversible actions (pushing, publishing, deleting, overwriting, sending data to external services) unless the user has granted that explicitly.
- Delegate to subagents or spawn extra parallel work only when it clearly lowers total turns or cost, not by default.
- Apply this as a standing rule for the rest of the session, not just the current task.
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
- 2026-11-25T13:23:29Z created
- 2026-11-26T01:50:22Z batched into T-6680
- 2026-11-29T22:18:18Z done in T-6680 (batch)
## Follow-ups captured
