---
id: T-7661
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-28T10:19:33Z
updated: 2026-11-29T23:28:12Z
asked: derived
inferred_deps: [T-3538]
inferred_why: T-3538: named in its request
batched_in: T-8436
---
# Sampo cost --vs-native gives the lead's spend to every lane whose window overlaps it:…
## Raw request
> sampo cost --vs-native gives the lead's spend to every lane whose window overlaps it: one ~$223 lead window is charged in full to T-3268, T-3538, T-3540 and T-3843, so the lead sums to $3,078 over 7 days against $1,549 actually spent (deduped by message id). Split a lead window across the lanes it overlaps, and dedupe usage lines by message.id everywhere cost.py sums transcripts
> (a follow-up captured on T-5908)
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
- 2026-11-28T10:19:33Z created
- 2026-11-29T23:28:12Z batched into T-8436
## Follow-ups captured
