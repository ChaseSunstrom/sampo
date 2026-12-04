---
id: T-5218
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/smaller.py, plugin/tests/test_smaller_serve.py]
depends_on: [T-5216]
source: user
created: 2026-11-19T06:12:09Z
updated: 2026-11-26T01:51:17Z
parent: T-4318
big_key: speed
big_sig: ddafbc3a
harness_plan: big
batched_in: T-6786
---
# Load seconds and tokens per second from the server own counters, under the GPU lease
## Raw request
> Child speed of T-4318 (Smaller and as able): Load seconds and tokens per second from the server own counters, under the GPU lease
## Interpretation
T-4318's Design, the interfaces this child touches:
- interface: plugin/lib/sampo/smaller.py (shim plugin/lib/fmsmaller.py) holds the verb sampo smaller ACTION with actions serve, pick, squeeze and report; no action calls a Claude model; serve and squeeze call only loopback local servers, under the GPU lease models.py already keeps (_gpu_take, _gpu_give)
## Assumptions (confidence)
## Acceptance criteria
- [ ] each serve row carries load seconds and prompt and generation tokens per second from the server counters (Ollama load_duration, prompt_eval and eval counts over their durations, llama.cpp timings), else the wall clock marked wall, measured only while the GPU lease is held, and a lease held elsewhere waits or skips with its reason instead of probing — verify with `python3 plugin/tests/run.py test_smaller_serve`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests on the fake server api/chat counters, a fake llama.cpp timings reply, a reply with no counters (wall) and a lease held by another call; then the probe in smaller.py wrapped in models._gpu_take and models._gpu_give  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:12:09Z created
- 2026-11-26T01:51:17Z batched into T-6786
## Follow-ups captured
