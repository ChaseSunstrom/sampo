---
id: T-6087
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-23T02:20:36Z
updated: 2026-12-02T22:30:49Z
asked: derived
steer_method_rate: 0.218
batched_in: T-6595
---
# Route work to local models and JARVIS first: for each task (drafting, code generation,…
## Raw request
> can you try to use local models and JARVIS as much as possible? one, because usage is running low, and also, we want to make sure they match the same quality as you, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Route work to local models and JARVIS first: for each task (drafting, code generation, refactors, test writing, summarization, doc edits, review passes, search/triage), try the local model or JARVIS before using Claude, and fall back to Claude only when they are unavailable, fail, or cannot do the …
- Preserve Claude usage: keep Claude's own role to orchestration, planning, verification and the hard steps local models cannot handle; avoid spending Claude tokens on bulk reading, boilerplate or repeated generation that a local model can do.
- Discover what is available before delegating: check which local models and which JARVIS interfaces or endpoints are installed and reachable (list models, health-check), and pick the one suited to each task rather than assuming a default.
- Treat quality parity as the goal and measure it: for comparable tasks, check the local/JARVIS output against Claude's standard (run the tests, linters and type checks, review the diff, and where practical compare against Claude's own output on the same task), and record where they match and where t…
- Report the comparison: keep a running log of each delegated task (task, model or JARVIS used, outcome, pass/fail on checks, gaps versus Claude, any Claude fallback and why) and summarize it at the end of the work, so the user can judge whether local quality is sufficient.
- Do not silently accept weaker output: when a local or JARVIS result fails checks or is clearly below Claude's quality, fix or redo it (retry with a better prompt or model first, then Claude) and state that this happened, rather than shipping it as equivalent.
- Keep data local: send project content only to the local models and JARVIS, and do not move it to outside services beyond Claude itself without the user's grant; keep personal details such as the user's email out of prompts and requests to any outside service.
- Keep anything outward, destructive or irreversible (pushes, deploys, deletions, overwrites of unreviewed files, spending) behind the user's explicit grant, even when a local model or JARVIS proposes it; review such actions yourself before running them.
- Report usage honestly: say which parts were done by local models or JARVIS and which by Claude, and flag any step where delegation was skipped and why.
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
- 2026-11-23T02:20:36Z created
- 2026-11-26T01:49:23Z batched into T-6595
- 2026-12-02T22:30:49Z reported again on 2026-11-24T03:45:11Z (K-1ACB19, said 2x: cost and usage limits) while open; the work goes on
## Follow-ups captured
