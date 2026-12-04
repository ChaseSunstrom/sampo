---
id: T-6127
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-23T03:32:06Z
updated: 2026-11-26T01:51:30Z
asked: verbatim
batched_in: T-6810
---
# Cache-shaped prompts. Every Sampo-built prompt (builder briefs, reviewer lens prompts,…
## Raw request
> FEATURE: Cache-shaped prompts. Every Sampo-built prompt (builder briefs, reviewer lens prompts, fixer and resolver prompts, headless children) puts the bulk shared across calls first and byte-identical: conventions, the diff, the touched files' ranges. The role, lens or step goes last. The pilot starts lens 1, then the other lenses inside the cache TTL so they read lens 1's cache instead of each writing their own. Measure the cache-write share per reviewer before and after (37–41% today).
> CONTEXT: the user (2026-11-22): "I don't want to just integrate headroom, but remake its features in sampo if it would actually be useful… that's what I mean when I say decrease cost and token spend… genuinely groundbreaking ideas". Measured over 48 h of this project's transcripts by scratchpad tokmeasure.py. Cost is in input-token equivalents: cache read 0.1, cache write 1.25 (5 m) or 2 (1 h), output 5.
> DONE-WHEN: the 5 lens prompts for one diff share a byte-identical prefix covering at least 90% of their length, the lens text comes last, and the pilot staggers lenses 2–5 after lens 1's first reply :: python3 plugin/tests/run.py test_lanepilot -k CachePrefix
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
- 2026-11-23T03:32:06Z created
- 2026-11-26T01:51:30Z batched into T-6810
## Follow-ups captured
