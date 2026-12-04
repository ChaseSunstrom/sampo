---
id: T-10496
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/bigmodel.py, plugin/tests/test_bigmodel_route.py]
depends_on: [T-10495]
source: discovered
created: 2026-12-03T19:02:19Z
updated: 2026-12-03T19:02:20Z
asked: derived
---
# sampo bigmodel route: expert-routing statistics into hot and cold experts and a precision plan that meets a footprint
## Raw request
> Child 2 of T-3011 (big-model abilities). Action route of sampo bigmodel.
## Interpretation
Reading 1 (chosen): read a routing log (JSONL of layer and chosen experts per token), compute per-expert hit share, mark hot and cold, and build a precision plan (hot 4 bit or more, cold 2 to 3 bit, merge or prune near zero) meeting a target GB or saying it cannot. Reading 2 (ruled out): capture the routing log from a live model here, because that needs a loaded 100B model; the verb takes any log of that shape.
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo bigmodel route LOG reports per-expert hit share, marks hot and cold experts and builds a precision plan (hot at 4 bit or more, cold at 2 to 3 bit, merged or pruned near zero) that meets a target footprint in GB or says it cannot; a skewed fixture log gives a plan of the expected size — verify with `python3 plugin/tests/run.py test_bigmodel_route`
## Non-goals
## Approach (options → choice → why)
Option 1: add route to bigmodel.py as pure functions; likely outcome: offline testable. Option 2: use-what-exists: a generic histogram helper elsewhere in sampo; likely outcome: none fits the per-layer expert shape. Option 3: do-less: hit shares only; fails if: no footprint-targeted plan, which is the point of the feature. Option 4: greedy versus knapsack precision assignment; fails if: knapsack over-engineered for a first cut. Choice 1 with greedy by hit share (75%): simple, deterministic, extendable.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing test test_bigmodel_route with a skewed routing-log fixture, a reachable and an unreachable target  <- CURRENT
2. [ ] route in plugin/lib/sampo/bigmodel.py: hit shares, hot and cold, greedy precision plan
3. [ ] run the test and sampo check --affected, then sampo task finish
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-12-03T19:02:19Z created
## Follow-ups captured
