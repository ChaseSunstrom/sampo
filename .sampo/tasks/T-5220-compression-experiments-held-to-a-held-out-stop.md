---
id: T-5220
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/smaller.py, plugin/lib/sampo/cli.py, plugin/tests/test_smaller_squeeze.py]
depends_on: [T-5217, T-5219]
source: user
created: 2026-11-19T06:12:09Z
updated: 2026-11-26T01:51:17Z
parent: T-4318
big_key: squeeze
big_sig: bbb7468a
harness_plan: big
batched_in: T-6786
---
# Compression experiments held to a held-out stop rule
## Raw request
> Child squeeze of T-4318 (Smaller and as able): Compression experiments held to a held-out stop rule
## Interpretation
T-4318's Design, the interfaces this child touches:
- interface: plugin/lib/sampo/smaller.py (shim plugin/lib/fmsmaller.py) holds the verb sampo smaller ACTION with actions serve, pick, squeeze and report; no action calls a Claude model; serve and squeeze call only loopback local servers, under the GPU lease models.py already keeps (_gpu_take, _gpu_give)
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo smaller squeeze BASE descends the quantisation levels through models.quant_variant, probes each with the serve probe, answers the base held-out scenarios on the base gap row run through an injected exam runner, measures named variant profiles beside them, refuses a larger base before a smaller one has rows, and stops at the first variant whose paired pass rate falls more than the margin under its base — verify with `python3 plugin/tests/run.py test_smaller_squeeze`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests with a faked quant_variant, a fake runner and fixture gap rows: a q4 that holds, a q3 that drops past the margin and ends the descent, a quantised source refused, a named draft-server profile measured beside them, a larger base refused first  <- CURRENT
2. [ ] smaller.squeeze and its rows; the real runner is louhi.run_agent with split holdout and the base row answered ids, as louhi._loop_profile calls it
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:12:09Z created
- 2026-11-26T01:51:17Z batched into T-6786
## Follow-ups captured
