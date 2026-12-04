---
id: T-3779
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-08T00:02:02Z
updated: 2026-11-26T01:50:26Z
batched_in: T-6688
---
# Pre-show critic from the user's own steers (C14, C15, C16, C17, C34). Before a reply is…
## Raw request
> FEATURE: Pre-show critic from the user's own steers (C14, C15, C16, C17, C34). Before a reply is sent, a UI change is shown or a task closes, a cheap local critic reads the output against the user's recorded steers and corrections and predicts the correction the user would make ('would the user have to say this?'); a hit is fixed before the user sees it, and the close report counts 'caught before you saw it'. It complements the [check: CMD] steer rules (hooks.py:4395), which only cover steers with a mechanical check. DONE-WHEN: on a replay of 2026-11-07's steers (the empty grid slot, 2 of 9 panels, the bad top bar, the cut words) the critic flags each before the user did, and its precision on clean outputs is reported.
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
- 2026-11-26T01:50:26Z batched into T-6688
## Follow-ups captured
