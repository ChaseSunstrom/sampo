---
id: T-5790
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: followup
created: 2026-11-22T09:14:45Z
updated: 2026-11-26T01:51:36Z
carried_from: T-5599
carried_line: no 'sampo peek' or file-range reads. no change to 'task show --story/--full/--json' for a single id beyond looping (a list with --json prints a json array; --story/--full with several ids prints each in turn). no change to what bare 'task ls' or 'task list' does (still queue, with the quiet note). no multi-id for other task verbs (ac, step, set, evidence).
batched_in: T-6821
---
# Left out of T-5599: No 'sampo peek' or file-range reads. No change to 'task show…
## Raw request
> Left out of T-5599 (Multi-id verbs: `sampo task show IDS --section X` and `sampo task ls IDS` take several…): No 'sampo peek' or file-range reads. No change to 'task show --story/--full/--json' for a single id beyond looping (a list with --json prints a JSON array; --story/--full with several ids prints each in turn). No change to what bare 'task ls' or 'task list' does (still queue, with the quiet note). No multi-id for other task verbs (ac, step, set, evidence).
> 
> The request asked for this: "166 loop turns and 124 throwaway helper-script writes in the lead (~0.5M a day)"
> The plan put it under Non-goals, so T-5599 closed without it. Build it, or drop it on purpose.
## Interpretation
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
- 2026-11-22T09:14:45Z created
- 2026-11-26T01:51:36Z batched into T-6821
## Follow-ups captured
