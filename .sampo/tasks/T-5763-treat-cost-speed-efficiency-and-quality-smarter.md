---
id: T-5763
type: FEATURE
tier: S
status: captured
priority: normal
scope: []
depends_on: []
source: steer
created: 2026-11-22T08:15:22Z
updated: 2026-11-26T01:49:34Z
steer_method_rate: 0.218
batched_in: T-6612
---
# Treat cost, speed, efficiency and quality ("smarter") as standing goals for every part…
## Raw request
> And again, I want everything to be super super cheap, fast, efficient, smarter, etc. you can do brainstorms for all of these, and then implement as much as possible within the next 10 hours, without getting stuck in analysis paralysis and micro optimizations instead of genuine useful things and the rest of the queue and cards and skills and moons, etc.
> (fm exam steer: the user's words expanded into a standing rule by an expander whose held-out coverage is 22%; record it with fm decide --cites 'user steer' --check CMD and build that check)
## Interpretation
- Treat cost, speed, efficiency and quality ("smarter") as standing goals for every part of Sampo's work, including the queue, cards, skills, moons and the harness itself. Prefer the cheaper, faster, leaner option whenever outcomes are equal.
- Brainstorm improvements for each of these areas. Write the candidates down with a rough payoff (cost saved, time saved, errors avoided) and an effort estimate.
- Rank candidates by real payoff against effort. Pick and build the high-leverage ones first: cutting token and model spend, avoiding repeated or wasted work, caching, parallelism, shorter feedback loops, fewer failures and retries, and better routing of work to the cheapest model or tool that suffic…
- Implement as many of the chosen improvements as fit in the 10-hour window starting now. Act rather than propose, and finish each one end to end: code, tests, docs, and any queue, card, skill or moon definitions it touches.
- Prove each change helps. Take a before/after measure (tokens, dollars, wall-clock time, pass rate) or a concrete check, and drop or revert any change that doesn't beat what it replaced.
- Guard against analysis paralysis. Time-box each brainstorm and design step, and don't stall on micro-optimizations with negligible payoff. If a choice is unclear, make a recommendation and go.
- Keep the rest of the queue moving in parallel. Don't let the optimization work starve pending cards, skills or moon tasks, and keep their status current as work lands.
- Track progress against the 10-hour budget. Report what shipped, what was measured, what was skipped and why, and what remains, stating failures and skipped steps plainly.
- Stay within the spend budget and avoid optimizations that cost more to build or run than they save.
- Anything outward-facing, destructive or irreversible (publishing, pushing, deleting or overwriting, spending beyond the budget, changes to external services) stays behind the user's explicit grant. Everything local and reversible proceeds without asking.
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
- 2026-11-22T08:15:22Z created
- 2026-11-26T01:49:34Z batched into T-6612
## Follow-ups captured
