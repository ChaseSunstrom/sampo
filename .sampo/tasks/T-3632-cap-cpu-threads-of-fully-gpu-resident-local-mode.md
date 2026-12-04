---
id: T-3632
type: PERFORMANCE
tier: M
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-07T06:25:27Z
updated: 2026-12-03T06:45:14Z
---
# Cap CPU threads of fully GPU-resident local models (T-3296 AC3, unbuilt): Sampo launches…
## Raw request
> PERFORMANCE: cap CPU threads of fully GPU-resident local models (T-3296 AC3, unbuilt): Sampo launches no llama-server itself, so find where the CPU share comes from (Ollama runner host threads) and measure a per-request num_thread on a GPU-resident model before and after; never change the user's Ollama service config or models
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
- 2026-11-07T06:25:27Z created
- 2026-12-03T06:45:14Z dropped: done on trunk: models.py GPU_THREADS=1 (line 489) sends num_thread on /api/chat for VRAM-resident local models, measured in its comment; commit db77ed3a7d (T-3588)
## Follow-ups captured
