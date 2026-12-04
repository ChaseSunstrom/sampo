---
id: T-3873
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-08T06:44:47Z
updated: 2026-11-26T01:49:44Z
steer_method_rate: 0.218
batched_in: T-6624
---
# Keep working on the current goal without waiting for the user. Don't stop to ask…
## Raw request
> I am going afk, you're on your own now
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Keep working on the current goal without waiting for the user. Don't stop to ask questions or for routine approvals while they are away, and don't treat their absence as a reason to pause.
- When a decision is ambiguous, pick the most reasonable option, state the assumption in the log, and continue. Choose the option that is easiest to reverse.
- Finish the whole task, not just the first visible part. That covers every affected surface: code, callers, tests, docs, config and migrations.
- Prove the work before calling it done. Run the relevant tests, builds, linters and type checks, and fix failures instead of skipping or silencing them.
- Report results exactly as they are: failing tests, skipped steps and unverified claims are stated plainly, with the output. Something verified is stated without hedging.
- Stay inside the scope of what the user asked for. Don't start unrelated refactors or new features. Note them as follow-ups instead.
- Do not take outward, destructive or irreversible actions unless the user has already granted them. That includes pushing, publishing, deploying, sending messages, touching shared or production systems, deleting or overwriting data, force-pushing, spending money, and changing credentials or permissi…
- If a step is blocked on a missing grant or on information only the user has, set it aside and keep doing the unblocked work. Don't stall the whole task.
- Stay within the budget and the permission mode. If a tool call is denied, change the approach and don't retry the same call.
- Keep a short running record of what was done, what was decided and why, what is deferred, and what needs the user's input.
- When the work is complete, or only blocked items remain, stop and leave a concise handoff summary for the user's return: outcome, evidence, assumptions made, and pending approvals.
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
- 2026-11-08T06:44:47Z created
- 2026-11-26T01:49:44Z batched into T-6624
## Follow-ups captured
