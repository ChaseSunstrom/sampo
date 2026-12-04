---
id: T-3760
type: RESEARCH
tier: L
status: dropped
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-11-07T23:14:36Z
updated: 2026-12-03T06:09:04Z
---
# LFM3-1.7B can't load here: Ollama's bundled llama.cpp (0.7.0-dev) reports unknown model…
## Raw request
> RESEARCH: LFM3-1.7B can't load here: Ollama's bundled llama.cpp (0.7.0-dev) reports unknown model architecture lfm3 for lfm3:1.7b, and /usr/lib/ollama/llama-server fails the same. Track when the installed runtime supports it (same root as T-3599), then run the T-3744 tool/structured/agent exams with its card sampling (temperature 0.1, top_k 50, repeat_penalty 1.1); tell the user an Ollama update is what unblocks it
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
- 2026-11-07T23:14:36Z created
- 2026-11-07T23:24:46Z Ollama 0.40.13 added LFM3 on Linux (per release coverage); this machine runs ollama-cuda 0.40.11, Arch extra has 0.40.15 (checkupdates 2026-11-07). After the user's pacman -Syu and an ollama restart, rerun the T-3744 LFM3 exams
- 2026-11-07T23:30:57Z unblocked 2026-11-07 17:29: the user updated Ollama to 0.40.15; lfm3:1.7b loads on the GPU (~315 tok/s), answers valid JSON with think:false (with thinking on, a 40-token budget returned empty content). The T-3744 builder is running its tool/structured/agent exams
- 2026-12-03T06:09:04Z dropped: done on trunk: unblocked 2026-11-07 (Ollama 0.40.15 loads lfm3:1.7b, per its log); the T-3744 exams were handed to a builder
## Follow-ups captured
