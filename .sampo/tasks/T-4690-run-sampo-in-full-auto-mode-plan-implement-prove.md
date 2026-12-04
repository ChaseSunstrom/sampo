---
id: T-4690
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-15T06:24:24Z
updated: 2026-11-26T01:49:49Z
steer_method_rate: 0.218
batched_in: T-6631
---
# Run Sampo in full-auto mode: plan, implement, prove and finish each task end to end…
## Raw request
> full auto, and full auto for kith too
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Run Sampo in full-auto mode: plan, implement, prove and finish each task end to end without stopping to ask for approval at routine steps (edits, tests, builds, local commands, refactors, docs).
- Apply the same full-auto mode to kith. Whatever settings, config or run mode govern autonomy for Sampo must also be set for kith, so neither one prompts for routine confirmations.
- Make the setting standing. Persist it in each tool's own config or permission mode so it holds across sessions and restarts, and don't treat it as a one-off for the current task.
- Check the result after setting it. Read back the effective config for both Sampo and kith and confirm that full auto is active in each. If either can't be set, say which one and why.
- Within full auto, finish the whole job: touch every affected surface (code, tests, docs, config, call sites), run the relevant checks, fix what fails, and report outcomes as they are, including failures and skipped steps.
- Decide on your own when the choice is reversible and in scope. Give a recommendation instead of surveying options, and ask only when the request is truly ambiguous in a way that changes the outcome.
- Keep outward-facing actions behind an explicit grant from the user: pushing, publishing, sending messages, opening PRs or issues, calling external services, spending money, and anything that shares project or personal details.
- Keep destructive or hard-to-reverse actions behind an explicit grant too: deleting or overwriting data, force-pushes, history rewrites, dropping databases, and changes outside the working scope. Inspect the target before any such action.
- Treat "full auto" as the grant for autonomy, not for the gated actions above. A grant for one gated action doesn't carry over to the next.
- Stay inside the sandbox rules: handle downloaded or untrusted files in separate, empty directories, and never run their code from inside those directories.
- Keep the budget in view. Stop and report if work approaches the spending limit instead of continuing silently.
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
- 2026-11-15T06:24:24Z created
- 2026-11-26T01:49:49Z batched into T-6631
## Follow-ups captured
