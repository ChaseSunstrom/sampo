---
id: T-7526
type: FIX
tier: M
status: captured
priority: urgent
scope: []
depends_on: []
source: discovered
created: 2026-11-28T00:16:00Z
updated: 2026-11-28T00:16:00Z
asked: derived
---
# plugin/data/model-prices.json prices the 5.5 generation at previous-generation family…
## Raw request
> FIX: plugin/data/model-prices.json prices the 5.5 generation at previous-generation family rates (haiku 1/0.1/1.25/5 per M is Haiku 4.5; opus 5/0.5/6.25/25; sonnet 3/0.3/3.75/15). Verified list prices: Haiku 5.5 is 0.10 in / 0.50 out per M for prompts up to 100K tokens and 0.50 / 2.50 above; Sonnet 5.5 is 2 / 10, cache read 0.10; Opus 5.5 is 4 / 20, cache read 0.20; cache reads 5 percent of input, 5-minute cache writes 1.25x input. Effect: every token-priced Sampo cost (cost reports, ratchet, website figures, review_cost cross-checks) reads about 10x high for Haiku lanes and 1.25x high for Opus. Claude Code's own total_cost_usd (budget.result) is right. Fix: per-model rows keyed by model id (claude-haiku-5-5, claude-sonnet-5-5, claude-opus-5-5, plus the older ids), the Haiku 5.5 long-prompt tier per call, a test pinning each row, and a sweep of every reader of the table.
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
- 2026-11-28T00:16:00Z created
## Follow-ups captured
