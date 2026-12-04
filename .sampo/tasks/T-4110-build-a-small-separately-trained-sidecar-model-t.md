---
id: T-4110
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-10T14:17:13Z
updated: 2026-12-02T22:30:36Z
steer_method_rate: 0.218
batched_in: T-6606
---
# Build a small, separately trained "sidecar" model that takes over every non-code-writing…
## Raw request
> how can we make a small model to monitor the orchestrator or whatever? kind of like I was talking about earlier? and other things, like moons, etc.? basically everything besides writing code, and also, we can use HF training sets, etc. and make it so you don't need to plan tasks or worry about sampo stuff, you can just do, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Build a small, separately trained "sidecar" model that takes over every non-code-writing duty in the Sampo workflow, so the main coding agent only writes code and acts. Those duties are monitoring the orchestrator, task planning and decomposition, status and progress tracking, routing and dispatch,…
- Start by inventorying what exists. Read the orchestrator, the Sampo harness, and the moon components in the repo. List each non-coding duty with its inputs, outputs, and current owner, and mark which ones a small model can plausibly own. Treat this inventory as the spec, and fill the gaps by lookin…
- Give the monitor a concrete job and a measurable bar. It watches orchestrator state, logs, and events, and it detects stalls, loops, drift from the goal, failed or skipped verification, budget overruns, and unfinished work. It emits structured verdicts (ok, warn, intervene) with reasons. Measure it…
- Build the training data from real orchestrator traces, logs, and transcripts, including known failures, plus synthetic and augmented cases. Supplement with Hugging Face datasets (task planning, agent trajectories, tool-use, instruction-following, classification). For each dataset, check its license…
- Choose the smallest model that meets the bar. Start with a small open base model fine-tuned with LoRA or full fine-tuning, or with a cheap classifier head if the duty is just classification. Compare it against a prompted-baseline and a rules-only baseline, and ship it only if it beats them on the h…
- Integrate it so the coding agent no longer plans or handles Sampo overhead. The sidecar produces the plan, task state, and checks, and the coding agent receives instructions and executes. Hook it in through the existing hooks or orchestrator interfaces, with a clean fallback to the current behavior…
- Cover every surface this touches: the model code, the data pipeline, training and evaluation scripts, tests for each duty and for the fallback path, the orchestrator and hook wiring, config and versioning, and docs. Docs should cover how to retrain, evaluate, and roll back.
- Work autonomously. Do the inventory, data pipeline, baselines, and local training runs without asking at each step, and report results and failures faithfully, with evaluation numbers and not just "done".
- Ask first before anything outward-facing or hard to reverse: downloading large datasets or model weights, spending money on cloud GPUs or paid APIs (stay within the remaining budget and state the estimate beforehand), publishing models or data to the Hugging Face Hub, sending any trace data to exte…
- Keep the sidecar advisory at first (shadow mode). Log its decisions next to the existing behavior, compare, and promote it to authoritative control only after the shadow results meet the agreed thresholds and the user approves.
- Keep downloaded datasets and weights untrusted. Put each in its own empty directory, keep scripts elsewhere, pass paths as arguments, and run Python on that data with `-I`.
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Look at the real surface first (K-6C8308): open the real thing the user looks at (the model design) and record what you see (sampo shot URL, curl); the earlier cause was wrong or incomplete, so find the cause there before changing anything  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-10T14:17:13Z created
- 2026-11-26T01:49:29Z batched into T-6606
- 2026-12-02T22:30:36Z reported again on 2026-11-10T14:20:07Z (K-6C8308, said 2x: expanding model scope to monitoring and general orchestration) while open; the work goes on
## Follow-ups captured
