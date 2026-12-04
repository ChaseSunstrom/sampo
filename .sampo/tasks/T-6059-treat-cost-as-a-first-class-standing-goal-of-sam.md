---
id: T-6059
type: FEATURE
tier: S
status: done
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-23T00:44:04Z
updated: 2026-11-27T03:39:02Z
asked: derived
steer_method_rate: 0.218
done_in: T-6611
---
# Treat cost as a first-class, standing goal of Sampo: the target is to run at roughly one…
## Raw request
> and not just cost saving for you, but all subagents, etc. 10x cheaper than native claude code, as the goal, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Treat cost as a first-class, standing goal of Sampo: the target is to run at roughly one tenth (10x cheaper) of the cost of native Claude Code for the same work, measured against a stated baseline.
- Apply the cost goal to every consumer of spend, not only the main session: subagents, planners, provers, reviewers, finishers, background and parallel workers, retries, and any tool or model call the harness makes.
- Choose the cheapest model, effort level, and context size that still does the job well. Route simple, mechanical, or exploratory work to smaller models and low effort, and reserve the larger models for steps that need them.
- Keep context lean: pass subagents only the files, summaries, and instructions they need; avoid re-reading or re-deriving what is already established; reuse prompt caching and cached results wherever possible; summarize and trim long outputs before they re-enter context.
- Prefer deterministic, free tools (grep, tests, linters, scripts) over model calls whenever they can answer the question, and avoid redundant, duplicated, or speculative calls and unbounded loops or retries.
- Make cost visible and checkable: record token usage and dollar cost per agent, per step, and per task, compare the total to the native Claude Code baseline for the same task, and report the ratio, flagging any run that misses the 10x target and why.
- Set and enforce spend budgets per task and per subagent, stopping or downshifting when a budget is near, and never trade away correctness to hit the number: if a cost cut would cause failed proofs, broken tests, or worse results, say so and surface the tradeoff.
- When designing or changing any Sampo feature, prompt, agent, or workflow, include the cost impact in the change (code, config, docs, and tests or benchmarks) and treat a regression in cost-per-task as a defect to fix.
- Keep cost work within the user's grant: make these changes directly in the code and config, but do not take outward, destructive, or irreversible actions (changing billing, publishing benchmarks, or spending beyond the stated budget) without asking first.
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
- 2026-11-23T00:44:04Z created
- 2026-11-26T01:49:33Z batched into T-6611
- 2026-11-27T03:39:02Z done in T-6611 (batch)
## Follow-ups captured
