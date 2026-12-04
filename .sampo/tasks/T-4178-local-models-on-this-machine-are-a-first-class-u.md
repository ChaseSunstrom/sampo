---
id: T-4178
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-11T05:30:31Z
updated: 2026-11-29T22:18:18Z
steer_method_rate: 0.218
done_in: T-6680
---
# Local models on this machine are a first-class, user-approved resource for Sampo's work:…
## Raw request
> also you can run local models on this machine too, feel free to have as many builder lanes or whatever as you want with the local models, etc. and test their orchestration and such, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Local models on this machine are a first-class, user-approved resource for Sampo's work: use them freely as builder lanes, reviewers, testers and any other worker role, without asking each time.
- Discover what is available before using it: enumerate installed local models and runtimes (e.g. Ollama, llama.cpp, vLLM, or similar), and record each model's name, size, and hardware needs (GPU/CPU/RAM/VRAM).
- Run as many parallel lanes as the hardware sustains. Size the lane count to measured CPU, RAM and VRAM headroom, and back off or queue when load nears saturation, so the machine and the user's other work stay responsive.
- Treat orchestration itself as something to test: exercise planning, task splitting, lane dispatch, handoff, result merging, retries and failure handling using local-model lanes, and verify behavior by running it rather than assuming it works.
- Measure and report outcomes for local lanes: latency, throughput, output quality, failure and retry rates, and how they compare with hosted-model lanes. Use this to decide which work goes to which lane.
- Do not trust local-model output blindly. Build results get verified through tests, builds, linting and review before they count as done. Say plainly when a lane failed, produced weak output, or was skipped.
- Keep the work local and contained: do not send project code or personal details to outside services as part of local-model testing, and run lane work in isolated working directories (separate worktrees or scratch dirs) so parallel lanes don't collide.
- Cover every surface the orchestration touches: lane config and routing, model selection per role, resource limits, logs and traces, tests, and docs describing how local lanes are set up and used.
- Keep model downloads, installs, and anything outward-facing, destructive or irreversible (pulling large model weights, deleting models or data, changing system services, network exposure of model servers) behind the user's explicit grant. Using models already on the machine is pre-approved.
- Clean up after test runs: stop lane processes, free GPU/RAM, and remove scratch directories and temporary artifacts once results are recorded.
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
- 2026-11-11T05:30:31Z created
- 2026-11-26T01:50:22Z batched into T-6680
- 2026-11-29T22:18:18Z done in T-6680 (batch)
## Follow-ups captured
