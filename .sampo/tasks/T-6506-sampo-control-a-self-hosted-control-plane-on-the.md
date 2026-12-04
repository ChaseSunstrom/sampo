---
id: T-6506
type: FEATURE
tier: L
status: captured
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-25T19:09:46Z
updated: 2026-11-26T01:49:56Z
asked: verbatim
inferred_deps: [T-6504, T-6505]
inferred_why: T-6504: named in its request; T-6505: named in its request
batched_in: T-6640
---
# Sampo Control, a self-hosted control plane on the LAN: (1) sampo node, a daemon on each…
## Raw request
> FEATURE: Sampo Control, a self-hosted control plane on the LAN: (1) sampo node, a daemon on each machine reporting capacity, health, models and lanes; (2) a hub with auth that schedules lanes onto nodes (absorbs T-6505) under org/project budgets and roles (absorbs T-6504); (3) deploy and manage apps from any repo to nodes (compose/systemd/container targets, health checks, rollback, logs); (4) a modern animated web console (live fleet map, lane trains, spend, deploys, one-click actions) built on the sampo watch --web page, real data only, both themes, phone width; (5) works for any repo and in headless runs. Plan as a big programme with milestones; design first (3+ approaches: extend sampo serve vs separate hub vs on top of an existing orchestrator)
## Interpretation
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
- 2026-11-25T19:09:46Z created
- 2026-11-25T19:11:20Z steer: the console gets the liquid-glass look, Sampo logo, smooth animation (the restyle task is its base)
- 2026-11-26T01:49:56Z batched into T-6640
## Follow-ups captured
