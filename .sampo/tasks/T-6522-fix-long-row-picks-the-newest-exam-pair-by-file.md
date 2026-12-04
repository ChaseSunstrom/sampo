---
id: T-6522
type: FIX
tier: S
status: captured
priority: normal
scope: [plugin/lib/sampo/rune.py]
depends_on: []
source: discovered
created: 2026-11-25T19:52:55Z
updated: 2026-11-28T14:43:26Z
asked: derived
group: exam and yardstick file reading
batched_in: T-6660
---
# FIX: long_row picks the newest exam pair by file position, but sync.py merges exam.jsonl…
## Raw request
> FIX: long_row picks the newest exam pair by file position, but sync.py merges exam.jsonl line by line across machines, so the newest pair can be an older run (T-5323 review)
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
- 2026-11-25T19:52:55Z created
- 2026-11-26T01:50:11Z batched into T-6660
## Follow-ups captured
- [ ] FIX: other git archive reads are uncapped (control.py:53, debug.py:124, long.py:235, rune.py:3989, mint.py:252, bench.py:211): route them through redfirst._archive's cap (f-f9b0d1a2 discovered)
