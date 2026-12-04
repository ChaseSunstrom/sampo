---
id: T-4176
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-11T05:29:20Z
updated: 2026-11-26T01:49:28Z
steer_method_rate: 0.218
batched_in: T-6604
---
# **Local first:** Route planning, coding, proving and finishing in Sampo to the local…
## Raw request
> you can use haiku/sonnet models to fix issues/tasks that are around the local models being bad, but I would like most things to be done by the local models so you can keep improving sampo to match your intelligence/capabilities with them, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- **Local first:** Route planning, coding, proving and finishing in Sampo to the local models by default. Claude does not take over a task just because it would be faster or easier.
- **Escalation trigger:** Use a hosted model only when a task is blocked by local-model weakness, such as repeated failed attempts, wrong or degenerate output, or a capability the local model plainly lacks. Try a reasonable local retry and re-prompt first.
- **Model ceiling:** Escalate to Haiku first and Sonnet only if Haiku isn't enough. Don't use Opus, Fable or any larger model without the user's explicit grant.
- **Narrow scope:** Send the hosted model only the smallest blocking subtask with minimal context. Hand the rest of the work back to the local model.
- **Treat each escalation as a defect report:** Record the task, the local model's failure symptom, the diagnosed cause, and what the hosted model did differently.
- **Close the gap in Sampo:** Fix the cause in the harness so the local model can handle that class of task next time. This can mean prompts, task decomposition, tool design, context handling, retries, validation checks, or the model or sampling config.
- **Generalize the fix:** Don't hardcode the hosted model's answer or special-case the one task. The fix must cover the whole pattern, not only the instance.
- **Prove it:** Add a regression test or eval that reproduces the failure, and re-run it on the local model after the change. Report honestly whether the gap closed, and leave it open if it didn't.
- **Keep records current:** Update the docs and notes covering escalations, known local-model gaps and the improvements made, so the trend toward fewer escalations is visible.
- **Honest attribution:** Never present a hosted-model result as local-model capability. State in reports which parts were done by which model.
- **Report each escalation:** Tell the user when it happened, why, which model was used and the approximate cost, and stay within the budget.
- **Privacy and limits:** Send hosted models only what the subtask needs, with no personal details. Anything outward-facing, destructive or irreversible still needs the user's grant.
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
- 2026-11-11T05:29:20Z created
- 2026-11-26T01:49:28Z batched into T-6604
## Follow-ups captured
