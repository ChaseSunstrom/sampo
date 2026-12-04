---
id: T-3758
type: FEATURE
tier: M
status: captured
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-07T23:14:34Z
updated: 2026-11-26T01:49:52Z
batched_in: T-6635
---
# Sampo can add and serve local model profiles itself: a verb that adds a models.json…
## Raw request
> FEATURE: sampo can add and serve local model profiles itself: a verb that adds a models.json profile (purposes, card sampling, endpoint) through Sampo instead of a hand edit, and one that serves a GGUF with /usr/lib/ollama/llama-server on the GPU (GGML_BACKEND_PATH set to the CUDA backend; without it the server silently ran on CPU at 2.6 tokens/s vs 130). First use: the Qwen3.5-4B-3D-Coder profile 'coder3d' (purposes 3d-scenes; temperature 0.7, top_p 0.95, top_k 30) from ~/.cache/claude-ops/models, measured in T-3744 at 6/10 auto-checked Three.js scenes vs qwen3.5:9b 2/10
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
- 2026-11-07T23:14:34Z created
- 2026-11-07T23:37:33Z profiles to add once the verb exists (T-3744 results): lfm3 = lfm3:1.7b, purposes [tools, structured], think false, body {temperature 0.1, top_k 50, repeat_penalty 1.1} (not classification: 4/20; agent loops only with a fallback: 6/8); coder3d = Qwen3.5-4B-3D-Coder GGUF in ~/.cache/claude-ops/models, purposes [3d-scenes], body {temperature 0.7, top_p 0.95, top_k 30}, the card's system prompt
- 2026-11-26T01:49:52Z batched into T-6635
## Follow-ups captured
