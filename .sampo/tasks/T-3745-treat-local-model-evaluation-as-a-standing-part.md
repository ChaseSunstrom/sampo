---
id: T-3745
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-07T22:26:39Z
updated: 2026-11-26T01:49:25Z
steer_method_rate: 0.218
batched_in: T-6599
---
# Treat local-model evaluation as a standing part of Sampo's development: run locally…
## Raw request
> and also test local models on SWE/terminal bench with sampo too, and improve smapo based on their behaviour
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Treat local-model evaluation as a standing part of Sampo's development: run locally hosted models (whichever are installed or configured) through Sampo on both SWE-bench (e.g. Verified/Lite) and Terminal-Bench, not as a one-off but whenever Sampo or the model set changes meaningfully.
- Run each benchmark through Sampo's real harness path (same planning, proving and finishing flow users get), not a bypass or a stripped-down scaffold, so the results reflect Sampo's actual behaviour.
- Record per run: model name and version, quantization, Sampo commit/config, benchmark and subset, seed/settings, pass/resolve rate, cost/time/token use, and full transcripts and logs, stored in a reproducible, comparable results location so runs can be diffed over time.
- Analyze the transcripts of failed and low-scoring tasks to find behavioural patterns specific to local models, such as malformed tool calls, looping, ignored instructions, premature stopping, context overflow, weak verification, or bad edits. Group them into concrete failure categories with counts …
- Act on the findings by improving Sampo itself: change prompts, tool schemas, output parsing and repair, retries and loop guards, context management, and verification and finishing steps to address each failure category, favoring general fixes over per-task or per-benchmark hacks.
- Do not overfit or cheat: no hardcoding benchmark answers, no leaking test or gold patches into the agent, no special-casing task IDs, and keep the harness's grading isolated from what the agent can see.
- Verify every improvement by re-running the affected tasks and then the full benchmark set against the baseline, reporting before and after numbers, and confirm that no regressions appear in Sampo's existing tests or in behaviour with hosted models. Keep a change only if it helps or is neutral, and …
- Iterate in a loop (run, analyze, fix, re-run) until gains plateau or a budget or time limit is reached. Act directly on local work such as running models, editing Sampo code and writing results, and keep changes in reviewable, separate commits or patches with the reasoning behind each.
- Stay within the budget and resource limits. Ask first before anything outward-facing or hard to reverse, including submitting to public leaderboards, pushing or publishing changes, downloading large models or datasets, spending money on paid APIs or cloud compute, and deleting or overwriting prior …
- Update Sampo's docs and tests to match each change, including documenting the benchmark procedure, the model and results table, and the known local-model failure modes with their mitigations, and add regression tests for each fixed failure category.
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
- 2026-11-07T22:26:39Z created
- 2026-11-26T01:49:25Z batched into T-6599
## Follow-ups captured
