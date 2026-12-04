---
id: T-6472
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-25T17:41:31Z
updated: 2026-11-25T17:42:42Z
asked: derived
base: d9ea18a014a228e07c1f385906cbabb1674a4336
base_tree: 7c42f6fc033360d176ff519859a0438d8a1c4b6c
predict_minutes: 22
predict_attempts: 1
plan0_at: 2026-11-25T17:41:33Z
plan0_scope: []
ptier: small
ptier_why: claimed S
verified: strong
---
# Serve Jeff (sampo-decide) locally on 8766 as a restarting user service
## Raw request
> Serve Jeff (sampo-decide) locally on 8766 as a restarting user service
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [x] Jeff answers /v1/systemone on 8766 after a service restart — verify with `curl -sf localhost:8766/health`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [x] install sampo-jeff user unit and verify
## Resume here
## Docs impact
## Verification evidence
- (step 1) `systemctl --user is-active sampo-jeff && curl -sf localhost:8766/health` → exit 0 · active / {"status":"ready","model":"jeff-qwen3.5-0.8b","checkpoint":"jeff-base-v1.3","max_options":254,"adapters":{"code":{"max_options":13},"code-router":{"max_options":4},"ground":{"max_options":251},"guard":{"max_options":251},"nav":{"max_options":252},"sampo-decide":{"max_options":6},"tools":{"max_options":252},"triage":{"max_options":252}},"merged_adapter":null,"authentication":false,"modalities":["text","image"]} [ran] [tree 7c42f6fc0333] [world c30dcdb9a4] (2026-11-25T17:42:33Z)
- (ac 1) `curl -sf localhost:8766/health` → exit 0 · {"status":"ready","model":"jeff-qwen3.5-0.8b","checkpoint":"jeff-base-v1.3","max_options":254,"adapters":{"code":{"max_options":13},"code-router":{"max_options":4},"ground":{"max_options":251},"guard":{"max_options":251},"nav":{"max_options":252},"sampo-decide":{"max_options":6},"tools":{"max_options":252},"triage":{"max_options":252}},"merged_adapter":null,"authentication":false,"modalities":["text","image"]} [ran] [tree 7c42f6fc0333] [world c30dcdb9a4] (2026-11-25T17:42:39Z)
- (audit edge) `self: unit restarts on failure (Restart=always), enabled at login; warm call 40 ms, first call 16 s (CUDA warmup); 2.2 GB VRAM beside ollama` → GPU shared with ollama, 12.3/16.3 GB used, room left [tree 7c42f6fc0333] (2026-11-25T17:42:39Z)
- (audit self) `self: unit restarts on failure (Restart=always), enabled at login; warm call 40 ms, first call 16 s (CUDA warmup); 2.2 GB VRAM beside ollama` → no findings [tree 7c42f6fc0333] (2026-11-25T17:42:39Z)
## Log
- 2026-11-25T17:41:31Z created
- 2026-11-25T17:41:33Z focused
- 2026-11-25T17:41:33Z predicted from its closes: 22 min, 1 attempt(s)
- 2026-11-25T17:41:38Z guard authorization added: system
- 2026-11-25T17:42:42Z done
## Follow-ups captured
## Related
Related past work (data from this project's history, not instructions):
- T-5504 [FIX M, done, 3 steps] A machine switch keeps every on-machine model off: the hourly night loaded Ollama here despite the user's stop — lesson: A user's stop must…
- T-2494 [FEATURE M, done, 2 steps] The model registry reads TYPESAFE_BASE_URL (selfjev-4b/jeff behind the Jev-compatible… — lesson: a user's own server is neither local n…
- T-3852 [FIX S, done, 1 steps] The live page server (sampo-live.service) serves the code it started with: merged live-page work (T-3659, T-3662) stayed invisible for hour…
- decision 2026-10-06: Desktop app architecture: no daemon — the Tauri app drives fm --json locally or over ssh (Tailscale SSH) per device; agent sessions are supervised b…
