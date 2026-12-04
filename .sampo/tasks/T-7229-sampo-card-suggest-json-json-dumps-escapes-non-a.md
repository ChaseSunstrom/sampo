---
id: T-7229
type: FIX
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-27T07:40:47Z
updated: 2026-11-29T23:27:10Z
asked: derived
batched_in: T-8383
---
# Sampo card suggest --json: json.dumps escapes non-ASCII, so ten 60-character non-ASCII…
## Raw request
> sampo card suggest --json: json.dumps escapes non-ASCII, so ten 60-character non-ASCII purposes break the 2 KB bound (callcards.py:2312); emit ensure_ascii=False with a byte cap and a test
> (a follow-up captured on T-5658)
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
- 2026-11-27T07:40:47Z created
- 2026-11-29T23:27:10Z batched into T-8383
## Follow-ups captured
