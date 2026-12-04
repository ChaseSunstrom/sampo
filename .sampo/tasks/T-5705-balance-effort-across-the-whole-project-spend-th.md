---
id: T-5705
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-22T06:25:05Z
updated: 2026-12-02T22:30:45Z
steer_method_rate: 0.218
batched_in: T-6639
---
# Balance effort across the whole project. Spend the bulk of each session on real product…
## Raw request
> And I dont want you to get stuck in analysis paralysis doing micro optimizations where they're not helpful, and not working on actual things like the cards and what not, and still doing improvements etc. in all areas, and also making sure that new features dont destroy the performance and cost, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Balance effort across the whole project. Spend the bulk of each session on real product work (the cards, the user-facing features and content they care about) and keep improvements moving in every area (features, UX, reliability, tests, docs, tooling), rather than polishing one corner.
- Treat micro-optimizations as opt-in, not default. Optimize only where a measurement (profile, benchmark, latency or cost figure) shows a real problem or where the change is a clear, cheap win. When a perf idea has no evidence behind it, note it briefly and move on.
- Timebox analysis. When weighing a choice, pick the option with the best evidence, state the recommendation in a line or two, and act. Do not re-survey alternatives or re-derive settled decisions. If blocked on a real unknown, run a quick experiment or ask one targeted question instead of continuing…
- Guard performance and cost on every new feature. Before calling a feature done, check its effect on latency, memory, bundle or build size, and recurring spend (API calls, tokens, storage, compute) against the pre-change baseline, using the project's existing measures where they exist.
- Make that check concrete and repeatable. Record the baseline and the after-change numbers in the change summary, add or extend a benchmark, budget or test where one is cheap to write, and flag any meaningful regression (or unexpected cost growth) rather than shipping it silently.
- When a feature regresses performance or cost, fix it or choose a cheaper design before moving on. If the tradeoff is worth keeping, surface it explicitly so the user decides.
- Keep anything outward-facing, destructive or irreversible (deploys, publishing, deleting data, paid-service changes that raise spend) behind the user's explicit approval.
- Report plainly what was built, what was improved elsewhere, and what was measured, noting any perf or cost checks that were skipped and why.
## Assumptions (confidence)
## Acceptance criteria
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Look at the real surface first (K-2F92E8): open the real thing the user looks at (the T-6160 plan) and record what you see (sampo shot URL, curl); the earlier cause was wrong or incomplete, so find the cause there before changing anything  <- CURRENT
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-22T06:25:05Z created
- 2026-11-26T01:49:55Z batched into T-6639
- 2026-12-02T22:30:45Z reported again on 2026-11-23T04:19:38Z (K-2F92E8, said 3x: balance between optimizations and actual feature progress) while open; the work goes on
## Follow-ups captured
