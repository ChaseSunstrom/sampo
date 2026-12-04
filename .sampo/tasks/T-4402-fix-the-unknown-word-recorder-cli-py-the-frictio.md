---
id: T-4402
type: FIX
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: self
created: 2026-11-11T21:37:20Z
updated: 2026-11-30T00:12:39Z
done_in: T-6723
---
# FIX: the unknown-word recorder (cli.py, the friction digest's missing verbs and flags)…
## Raw request
> FIX: the unknown-word recorder (cli.py, the friction digest's missing verbs and flags) counts an option's free-text value as a flag: 'task ac --against RUN compares…' is prose. Take unknown flags from argparse's own leftover list, not from the raw argv; test: sampo task step 1 '--x is a word' writes no unknown_word event. Real misses it did find: 'lane status' has no pointer to 'lane list', 'task new --priority' none to 'capture --urgent'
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
- 2026-11-11T21:37:20Z created
- 2026-11-26T01:50:44Z batched into T-6723
- 2026-11-30T00:12:39Z done in T-6723 (batch)
## Follow-ups captured
