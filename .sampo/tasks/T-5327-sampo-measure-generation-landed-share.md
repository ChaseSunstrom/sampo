---
id: T-5327
type: FEATURE
tier: S
status: planned
priority: normal
scope: [plugin/lib/sampo/measure.py, plugin/tests/test_measure_generation.py]
depends_on: [T-5005, T-4336, T-5286]
source: user
created: 2026-11-19T06:13:55Z
updated: 2026-11-26T01:51:19Z
parent: T-4337
big_key: c4
big_sig: c19c4343
harness_plan: big
batched_in: T-6791
---
# sampo measure generation-landed-share
## Raw request
> Child c4 of T-4337 (A generation is a GIANT task): sampo measure generation-landed-share
## Interpretation
T-4337's Design, the interfaces this child touches:
- interface: sampo measure generation-landed-share reads kalevala_landed events, one value per judged gen in the window, median held to --min, in its own unit (a share printed as a fraction, not minutes); it registers in MEASURES in the shape T-4336's inputs-measures child gives a project reader with its own unit (T-4319 c1 plans the same shape: whichever lands first), with no registry machinery of its own; measure.py itself is T-5005 (in flight)
## Assumptions (confidence)
## Acceptance criteria
- [ ] generation-landed-share prints the median landed share of the judged gens in the window from seeded kalevala_landed events as a fraction, exits 1 under --min and with no judged gen in the window, and accept-to-live still reads minutes — verify with `python3 plugin/tests/run.py test_measure_generation`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests first in plugin/tests/test_measure_generation.py  <- CURRENT
2. [ ] one reader and one MEASURES line in the registry shape T-4336 gives a project reader with its own unit; no registry machinery of its own
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:13:55Z created
- 2026-11-19T06:20:21Z set depends_on=['T-5005', 'T-4336', 'T-5286']
- 2026-11-26T01:51:19Z batched into T-6791
## Follow-ups captured
