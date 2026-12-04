---
id: T-10459
type: FIX
tier: S
status: planned
priority: normal
scope: []
depends_on: []
source: discovered
created: 2026-12-03T16:58:41Z
updated: 2026-12-03T16:59:09Z
asked: derived
---
# Severity-weighted escalation and a route-mode floor after failed rounds
## Raw request
> Severity-weighted escalation and a route-mode floor after failed rounds
## Interpretation
Reading 1 (chosen): escalation() in lanes.py reads round_state's (rounds, sev), returns sonnet at once on a CRITICAL last round, and applies the ESCALATE_ROUNDS floor in route mode too (the caller already only asks when the chosen model is haiku and no --model is given). Reading 2 (ruled out): also change builder_effort or the route's own promotion logic, because the effort ladder already lifts on severity and the route state is a separate measured mechanism.
## Assumptions (confidence)
## Acceptance criteria
- [ ] A CRITICAL last round escalates the next builder to sonnet after one failed round; in route mode a haiku lane with two failed rounds is forced to sonnet; HIGH after one round and other cases unchanged — verify with `python3 plugin/tests/run.py test_lanes -k EscalationSeverityRoute`
## Non-goals
## Approach (options → choice → why)
Option 1: edit escalation() to take the severity and drop the route-mode early return; likely outcome: ~6 lines, the existing call site and ledger row work unchanged. Option 2: use-what-exists: reuse round_state (already returns rounds and sev) rather than a new ledger reader; likely outcome: no new reader, same cost. Option 3: do-less: only the route-mode floor without severity; fails if: a CRITICAL defect from a cheap builder still burns a second round. Option 4: a new setting for the thresholds; fails if: it adds config nobody tunes for a two-line rule. Choice 2 (85%): smallest change, reuses round_state, keeps the caller's haiku-only and --model guards.
## Risks and rollback
## Execution prompt
## Steps
1. [ ] Add red tests class EscalationSeverityRoute in plugin/tests/test_lanes.py: CRITICAL after 1 round escalates, HIGH after 1 does not, route mode with 2 rounds returns sonnet, route mode with 1 round returns None  <- CURRENT
2. [ ] In plugin/lib/sampo/lanes.py escalation(): use round_state for (n, sev); sonnet at once when sev is CRITICAL; drop the route-mode early return so the n >= ESCALATE_ROUNDS floor applies
3. [ ] Update the escalation docstring and call-site comment; run test_lanes and sampo check --affected
## Resume here
## Docs impact
## Verification evidence
- (ac 1) `python3 plugin/tests/run.py test_lanes -k EscalationSeverityRoute` → ✗ exit 1 · run.py: no test matches test_lanes with -k EscalationSeverityRoute [ran] [world c30dcdb9a4] (2026-12-03T16:59:09Z)
## Log
- 2026-12-03T16:58:41Z created
## Follow-ups captured
