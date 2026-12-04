---
id: T-3865
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-08T06:19:42Z
updated: 2026-11-26T01:49:21Z
steer_method_rate: 0.218
batched_in: T-6592
---
# Sampo must select and load relevant skills on its own, at the point of need, in every…
## Raw request
> skills also need to be auto loaded by sampo itself, same with playbooks, if you weren't already thinking of that, I don't want to have to say something for skills to be used where needed, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Sampo must select and load relevant skills on its own, at the point of need, in every task and phase (planning, proving, finishing). The user should never have to name a skill or ask for one to be used.
- Sampo must do the same for playbooks: detect when a playbook applies to the current work and load and follow it automatically, with no prompt from the user.
- Matching is based on the task's context: the request, the files and surfaces touched, the phase of work, and the tools in play. It is re-evaluated as the work changes, not decided once at the start.
- Discovery is complete: Sampo enumerates every available skill and playbook source (built-in, user-level, project-level, and any newly added ones) and keeps that index current, so nothing is missed because it was not listed.
- Auto-loading applies uniformly to every entry point and agent, including sub-agents, delegated tasks, and resumed sessions, so each gets the skills and playbooks that fit its work.
- Loading is cheap and bounded: load only what is relevant, avoid duplicate loads, and keep context use proportionate when many entries match.
- Sampo records which skills and playbooks it auto-loaded and why, visible to the user, so wrong or missed matches can be diagnosed and corrected.
- Add tests covering matching (positive and negative cases), multi-source discovery, sub-agent inheritance, and the no-user-prompt path. Update the docs and any config to describe the behavior and how to tune or disable it.
- Auto-loading only reads and applies local guidance. A skill or playbook that would trigger an outward, destructive, or irreversible action still needs the user's grant before that action runs.
- If a skill or playbook is ambiguous, conflicts with another, or conflicts with an explicit user instruction, the user's instruction wins, and Sampo states the conflict instead of silently picking one.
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
- 2026-11-08T06:19:42Z created
- 2026-11-26T01:49:21Z batched into T-6592
## Follow-ups captured
