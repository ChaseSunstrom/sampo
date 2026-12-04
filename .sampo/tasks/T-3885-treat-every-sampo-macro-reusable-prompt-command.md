---
id: T-3885
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-08T07:05:32Z
updated: 2026-11-26T01:49:24Z
steer_method_rate: 0.218
batched_in: T-6598
---
# Treat every Sampo macro (reusable prompt, command, skill or workflow template) as a…
## Raw request
> and those macros should work for small models too, i dont know, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Treat every Sampo macro (reusable prompt, command, skill or workflow template) as a contract that must work on small, weaker models as well as the largest ones. Capability is not assumed, and a macro that only works on a frontier model counts as broken.
- Cover every macro, including new and edited ones, and each surface it reaches: its prompt text, argument handling, tool-call format, output format and any chained or nested macros.
- Write macros for the weakest supported model. Use short, literal, unambiguous instructions. Give one task per step, explicit numbered steps, and a concrete output format with an example. Don't rely on inference, implied context, long-range memory or subtle wording.
- Keep the context a macro needs inside it or explicitly passed to it. Don't depend on a large context window, on the model remembering earlier turns, or on the model discovering conventions unaided.
- Make macro output checkable. Where a small model could drift, malformed output should be validated and either retried with a corrective message or failed visibly with a clear error, never accepted silently.
- Because the user doesn't know where small models break, find out by testing. Run each macro against the smallest supported model tier and at least one mid tier, using real inputs plus edge cases such as empty, long, malformed and ambiguous input. Record pass/fail per macro and per model.
- Fix failures at the macro. Simplify, split into steps, add examples or tighten the format. Don't gate the macro behind "large models only" unless that is a documented, deliberate limitation that the user has approved.
- Add regression tests so the small-model check runs with the normal test suite. A macro change must pass on the small-model tier before it counts as done.
- Document the supported model tiers for each macro, any known limits, and the small-model guidance for macro authors, in the same places the macros are already documented.
- Report results plainly: which macros pass on which models, which fail, what was changed, and what remains unverified, including anything not run for lack of model access.
- Run tests and make local edits without asking. Ask first before spending beyond the budget on large evaluation runs, calling paid or external model endpoints that haven't been authorized, or changing published or shared macros.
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
- 2026-11-08T07:05:32Z created
- 2026-11-26T01:49:24Z batched into T-6598
## Follow-ups captured
