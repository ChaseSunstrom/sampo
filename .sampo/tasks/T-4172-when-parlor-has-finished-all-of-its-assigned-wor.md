---
id: T-4172
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-11T05:25:54Z
updated: 2026-11-26T01:49:37Z
steer_method_rate: 0.218
batched_in: T-6615
---
# When parlor has finished all of its assigned work, shut parlor down so nothing of it…
## Raw request
> when parlor finishes everything, make sure it stops running, after it pushes to github
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- When parlor has finished all of its assigned work, shut parlor down so nothing of it keeps running. Do this on every run, not only the current one.
- Order matters: the push to GitHub comes first. Stop parlor only after the push has completed and been confirmed (exit status 0, and the remote branch shows the pushed commit).
- If the push fails, is rejected, or is incomplete, do not stop parlor. Leave it running, report the failure with the output, and let the user decide.
- "Finishes everything" means no queued, pending or in-progress tasks remain and the final results are committed. Do not stop parlor while work is still outstanding.
- Stop parlor cleanly, trying graceful termination first (its own stop command, then SIGTERM). Escalate to SIGKILL only if it ignores the graceful request after a reasonable wait.
- Cover everything parlor started: the main process, its child and worker processes, background jobs, watchers, servers and listening ports, and any tmux/screen sessions, services, or scheduled or auto-restart hooks that would bring it back.
- Verify the shutdown. Check that no parlor process remains, that its ports are released, and that it does not respawn. Report the result plainly, including anything that could not be stopped.
- Limit termination to parlor and its own descendants. Never kill unrelated processes, other users' processes, or the shell or session you are working in.
- Do not widen the grant. The push itself stays within what the user already authorized for this workflow (the existing target repo and branch). Do not push elsewhere, force-push, or delete anything to make the shutdown happen.
- Take these steps yourself once the conditions are met, without asking for confirmation, since the user has set the rule. Finish with a short report covering what was pushed, what was stopped, and the verification outcome.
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
- 2026-11-11T05:25:54Z created
- 2026-11-26T01:49:37Z batched into T-6615
## Follow-ups captured
