---
id: T-5414
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-20T21:44:40Z
updated: 2026-11-29T22:18:18Z
steer_method_rate: 0.218
done_in: T-6680
---
# Stop any local model inference currently running in this workspace or session: identify…
## Raw request
> can you stop running the local models here for now
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Stop any local model inference currently running in this workspace or session: identify local model processes (e.g. ollama, llama.cpp/llama-server, vLLM, text-generation-inference, LM Studio, or similar model servers and their runner/worker child processes) and any background jobs or scheduled task…
- Confirm after stopping that the processes are gone and that GPU/CPU memory and ports they held are freed; report plainly anything that would not stop.
- Do not start, restart or invoke local models for the remainder of the session, including via tests, scripts, evals, hooks, builds or tools that would load one implicitly, unless the user explicitly says to resume.
- When work would normally use a local model, pick a non-local alternative if one is available (a hosted API the user has already authorized, mocks or stubs, cached outputs) or skip that step and say so; do not call a new paid or outward-facing service without the user's grant.
- Leave models, weights, configs, caches and installed software untouched: stopping is not deleting or uninstalling, so nothing is removed or overwritten.
- Disable only what is needed to stop runs, such as pausing an autostart or loop. Do not remove services or schedules permanently, and note what was paused so it can be resumed.
- Treat the stop as temporary ("for now"): when the user asks to resume, restart what was stopped with its prior configuration.
- Report which processes, services and jobs were stopped or paused, and what was deliberately left alone.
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
- 2026-11-20T21:44:40Z created
- 2026-11-26T01:50:22Z batched into T-6680
- 2026-11-29T22:18:18Z done in T-6680 (batch)
## Follow-ups captured
