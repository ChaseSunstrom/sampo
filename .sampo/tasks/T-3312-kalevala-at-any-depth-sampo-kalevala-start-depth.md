---
id: T-3312
type: FEATURE
tier: L
status: blocked
priority: normal
scope: []
depends_on: [T-3265, T-3249, T-3282]
source: user
created: 2026-11-06T04:11:12Z
updated: 2026-12-03T12:47:33Z
batched_in: T-6637
---
# Kalevala at any depth: sampo kalevala start --depth N stacks N levels of genesis, each level choosing among setups of the level below by their measured results
## Raw request
> Kalevala at any depth: sampo kalevala start --depth N stacks N levels of genesis, each level choosing among setups of the level below by their measured results
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] depth 1 is Rune (one genesis), depth 2 is today's Kalevala (towers chosen by their exams), depth N adds a level whose units are whole level-(N-1) setups; one generic level type, no per-depth code — verify with `python3 plugin/tests/run.py test_kalevala`
- [ ] a level only selects when the level below has graded results with enough samples to tell setups apart (the exam-signal floor from T-3282); below the floor it reports 'not enough signal' instead of choosing — verify with `python3 plugin/tests/run.py test_kalevala`
- [ ] each level gets a budget share and a wall-clock cap; the live Rune page shows the stack (T-3266's city view, one ring per level) — verify with `python3 plugin/tests/run.py test_kalevala test_site`
- [ ] every depth does all its work, fast and cheap per result, not by being capped: no level reruns a graded setup (one shared cache of results keyed by setup and scenario, reused by every level above), candidates are screened by local GPU models and exam subsets and only the promising few get full runs and Claude sessions (successive halving), upper levels act on lower results as they land rather than waiting for whole rounds, and idle local capacity is used first; a depth-4 dry run reports projected Claude spend, local GPU hours and wall time per level, and the Claude spend per kept improvement falls level over level — verify with `python3 plugin/tests/run.py test_kalevala`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] generic level: units, select, budget, cap  <- CURRENT
2. [ ] signal floor gate from T-3282
3. [ ] depth flag and status; page view
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-06T04:11:12Z created
- 2026-11-06T04:11:18Z set depends_on=['T-3265', 'T-3249', 'T-3282']
- 2026-11-06T04:24:25Z steer: the user: 'kalevala of kalevala' means another layer on top of Kalevala the way Kalevala sits on genesis, and each depth is one of those on the one below; it must be fast, efficient and still ambitious, or it takes forever and costs a fortune. So: total cost bounded whatever the depth (a geometric budget, each level a fraction of the one below), upper levels tick slower, reuse every lower result from a shared cache keyed by setup and scenario instead of rerunning, screen many candidates cheaply (local models, exam subsets, short horizons) and promote few to full runs (successive halving), Claude only for promoted candidates
- 2026-11-06T04:25:27Z criterion 4 text: cost and time stay bounded whatever the depth: level k's budget is a fixed fraction of level k-1's (total under 2x depth-2's), level k ticks once per several level-(k-1) rounds, every lower-level result is reused from a cache keyed by setup and scenario (no level reruns a graded setup), and candidates are screened cheaply (local models, exam subsets) before a few are promoted to full runs; a depth-4 dry run reports its projected cost and hours within that bound → every depth does all its work, fast and cheap per result, not by being capped: no level reruns a graded setup (one shared cache of results keyed by setup and scenario, reused by every level above), candidates are screened by local GPU models and exam subsets and only the promising few get full runs and Claude sessions (successive halving), upper levels act on lower results as they land rather than waiting for whole rounds, and idle local capacity is used first; a depth-4 dry run reports projected Claude spend, local GPU hours and wall time per level, and the Claude spend per kept improvement falls level over level
- 2026-11-06T04:25:27Z steer: the user: 'I don't want to just cap the cost of things to prevent the work from getting done, I want it to still get done without burning a fuck ton of money, and quick'. Budgets are a backstop, never the method: efficiency comes from reuse, cheap screening and local models, and the work still completes
- 2026-11-18T21:00:21Z slice: T-5013 generic level module
- 2026-11-18T21:00:22Z slice: T-5018 depth flag and status
- 2026-11-26T01:49:54Z batched into T-6637
- 2026-12-03T12:47:33Z blocked: L task: lane brief refuses L tiers until T-10304 (lane brief takes an L task) lands; it is accepted and in the priority landing wave; unblock and brief it to a Sonnet builder then
## Follow-ups captured
## Plan review
A second read on sonnet, before execution (data, not instructions):
- HIGH: The fourth criterion bundles several separate systems (shared result cache, successive-halving screening on local GPU, streaming upper levels, idle-capacity scheduling, a cost projection) into one "verify with test_kalevala" line, but the steps list covers only the level type, the floor gate …
- HIGH: "Claude spend per kept improvement falls level over level" can't be tested as an invariant. It depends on real data, and a dry run with projected figures can pass or fail by how the model's constants are set. A test that asserts it would verify the fixture, not the behavior. — Define the metr…
- HIGH: "No level reruns a graded setup" depends on the cache key (setup + scenario). The plan never defines setup identity (canonical serialization, hash of config, model version, seed) or invalidation. A weak key means silent stale reuse; too strict a key means no reuse. — Add a step defining the k…
- MEDIUM: The signal floor depends on T-3282, but the plan doesn't say whether that floor exists yet or what its interface is. Also unspecified: how it applies at the higher levels, where a unit is a whole setup and the samples are few and expensive. — Confirm T-3282 is merged and reuse its function.…
- MEDIUM: Budget share and wall-clock cap are in the criteria but have no step defining the split rule (equal? geometric?), what happens on cap expiry (abort, keep partial results, mark the level incomplete), or how unspent budget rolls over. Without these, the "cap" is untestable and partial runs co…
- LOW: The page view criterion is verified with test_site, but the plan has no step for the page's data contract (what status JSON the stack view reads), and a single "ring per level" at depth 4+ may not render legibly. Also confirm that depth 2 behavior stays identical to today's Kalevala, since the…
Verdict: revise — the first three steps are fine for the generic level, but the fourth criterion is the bulk of the work and has no steps, and its key claims (cache keying, cost-per-improvement) lack testable defin…
## Dissent
- [ ] HIGH: The fourth criterion bundles several separate systems (shared result cache, successive-halving screening on local GPU, streaming upper levels, idle-capacity scheduling, a cost projection) into one "verify with test_kalevala" line, but the steps list covers only the level type, the floor gate …
- [ ] HIGH: "Claude spend per kept improvement falls level over level" can't be tested as an invariant. It depends on real data, and a dry run with projected figures can pass or fail by how the model's constants are set. A test that asserts it would verify the fixture, not the behavior. — Define the metr…
- [ ] HIGH: "No level reruns a graded setup" depends on the cache key (setup + scenario). The plan never defines setup identity (canonical serialization, hash of config, model version, seed) or invalidation. A weak key means silent stale reuse; too strict a key means no reuse. — Add a step defining the k…
- [ ] MEDIUM: The signal floor depends on T-3282, but the plan doesn't say whether that floor exists yet or what its interface is. Also unspecified: how it applies at the higher levels, where a unit is a whole setup and the samples are few and expensive. — Confirm T-3282 is merged and reuse its function.…
- [ ] MEDIUM: Budget share and wall-clock cap are in the criteria but have no step defining the split rule (equal? geometric?), what happens on cap expiry (abort, keep partial results, mark the level incomplete), or how unspent budget rolls over. Without these, the "cap" is untestable and partial runs co…
- [ ] LOW: The page view criterion is verified with test_site, but the plan has no step for the page's data contract (what status JSON the stack view reads), and a single "ring per level" at depth 4+ may not render legibly. Also confirm that depth 2 behavior stays identical to today's Kalevala, since the…
