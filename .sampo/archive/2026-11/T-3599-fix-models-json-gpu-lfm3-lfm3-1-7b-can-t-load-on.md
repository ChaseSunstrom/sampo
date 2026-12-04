---
id: T-3599
type: FEATURE
tier: L
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-07T03:38:53Z
updated: 2026-11-08T13:08:15Z
---
# FIX models.json gpu-lfm3: lfm3:1.7b can't load on this Ollama ('unknown model…
## Raw request
> FIX models.json gpu-lfm3: lfm3:1.7b can't load on this Ollama ('unknown model architecture: lfm3', HTTP 500), yet something keeps trying it (llama-server starts for blob 3793e1 in the journal); drop or mark the profile and skip it (found in T-3588)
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
- 2026-11-07T03:38:53Z created
- 2026-11-08T01:41:03Z 2026-11-08: Ollama 0.40.15 (the user's update) loads lfm3:1.7b now (verified with think:false); what remains is the gpu-lfm3 profile itself, which waits on T-3758's profile purposes (tools/structured, think false)
- 2026-11-08T13:08:15Z dropped: premise gone: lfm3:1.7b loads and answers on this Ollama now (2026-11-08T13:07Z)
## Follow-ups captured
