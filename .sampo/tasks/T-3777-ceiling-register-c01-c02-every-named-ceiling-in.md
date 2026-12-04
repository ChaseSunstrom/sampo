---
id: T-3777
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-08T00:02:02Z
updated: 2026-11-26T01:50:26Z
batched_in: T-6687
---
# Ceiling register (C01, C02). Every named ceiling in the code (ponytail comments, 'X if Y…
## Raw request
> FEATURE: Ceiling register (C01, C02). Every named ceiling in the code (ponytail comments, 'X if Y starts to matter', 'add when …') becomes a row with a live measure of Y: synonym misses for the lexical lookups, file sizes, call counts, latency. sampo ceilings lists them with each measure against its threshold, and a ceiling that binds opens its own task with the numbers. First rows: recall.py:52 and which.py:12 ('embeddings if synonyms start to matter'), callcards.py:1081, run.py's cache parse note. DONE-WHEN: sampo ceilings lists every ponytail ceiling in plugin/ with a measure or 'unmeasured', and a test ceiling that binds opens a task.
> CONTEXT: From T-3765's brainstorm (research note brainstorm-2026-11-07-ai-pipelines: 500 ideas, 40 grounded clusters). The user asked why Sampo never used embeddings or rerankers though its code names them as the upgrade, what to add beside the classifier, what else AI and pipelines could do, and for quality output without needing failures or feedback first. Every feature degrades cleanly without Ollama or a GPU, keeps hook latency budgets, and is eval-gated: switched on only where it measurably wins.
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
- 2026-11-08T00:02:02Z created
- 2026-11-26T01:50:26Z batched into T-6687
## Follow-ups captured
