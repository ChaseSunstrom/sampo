---
id: T-3669
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-07T16:56:39Z
updated: 2026-11-26T01:49:34Z
steer_method_rate: 0.218
batched_in: T-6612
---
# When output leaks into the terminal (stray logs, escape codes, tool or agent chatter, or…
## Raw request
> why is it spilling into the terminal like this, and why is the agent not already aware of everything? monitor the other sampo session I have going on this machine, and again, why was this stuff not already fixed
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- When output leaks into the terminal (stray logs, escape codes, tool or agent chatter, or text from a background process that corrupts the display), find the root cause. Identify which stream (stdout, stderr or the TTY), which process and which code path writes it, reproduce it, and fix it at the so…
- Route diagnostics and agent logs to the log file or the structured channel, and keep the terminal for intended user-facing output. Add a test that fails if that output reaches the terminal again.
- The agent must start each session already aware of the project's state, conventions, known issues and prior fixes. When it lacks context it should have had, find why (missing memory, unloaded config, stale index, context not passed to sub-agents or sessions) and fix that loading path so the knowled…
- Before asking the user for facts the machine can answer, look them up: logs, config, running processes, repo history, memory, and the other session's state.
- Monitor the user's other Sampo session on this machine by locating it (process, session directory, log or transcript) and following its output. Keep this strictly read-only: don't send input to it, signal it, kill it, edit its files or take over its work without an explicit grant.
- Report what that session is doing as findings: errors, repeated failures, spills, missing context, and the same problems as in this session. Watch continuously for the task's duration and report notable changes as they happen.
- For each recurring problem, answer "why wasn't this fixed already?" with evidence: when it first appeared, what earlier attempts changed, why they didn't hold (symptom-only fix, no regression test, not shipped, not loaded, or never reported), and what in the process let it recur.
- Make every fix complete across all surfaces it touches: every code path that can emit the same leak, every session type and mode, config and defaults, docs, and the memory and context the agent loads. Add regression tests and verify against a real run, not only unit tests.
- Record durable lessons where future sessions will load them (memory, project instructions, known-issues doc) so the same gap doesn't need re-explaining.
- Act on in-scope fixes rather than only advising, and report outcomes faithfully, including what is still broken or unverified.
- Get explicit user approval before anything outward-facing, destructive or irreversible: restarting or killing sessions, deleting logs or state, pushing or publishing changes, or sending data off the machine.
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
- 2026-11-07T16:56:39Z created
- 2026-11-26T01:49:34Z batched into T-6612
## Follow-ups captured
