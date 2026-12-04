---
id: T-5135
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/tests/test_purpose_named.py, plugin/lib/sampo/moonscale.py, plugin/lib/sampo/regen.py, plugin/lib/sampo/foresight.py]
depends_on: [T-5131]
source: user
created: 2026-11-19T06:10:55Z
updated: 2026-11-29T14:14:59Z
parent: T-4316
big_key: h3
big_sig: 4fb53ee0
harness_plan: big
batched_in: T-6778
---
# The purpose scan, and the shared local picker carries the job
## Raw request
> Child h3 of T-4316 (Hands): The purpose scan, and the shared local picker carries the job
## Interpretation
T-4316's Design, the interfaces this child touches:
- decision: smith.py is touched by h4 then h7; callcards.py by h6, h8, h10 and h10b in that order; test_purpose_named.py by h3 then h4; test_modelcard.py by h2 then h2b; test_card_render.py by h8 then h8b; test_cardgap.py and cli.py by h10 then h10b; so no two children in a wave share a file
## Assumptions (confidence)
## Acceptance criteria
- [ ] an AST scan of plugin/lib/sampo, with models imported under any name, finds no complete call without purpose outside an allowlist of the modules later children convert (ahead, steermeter, playbooks, selfaware, hooks, bench_swe, benchtb, callcards, smith, louhi), and a planted module with such a call fails the scan; moonscale's _locals, _local and _ask pick through route for the purpose they are given, and regen and foresight name theirs — verify with `python3 plugin/tests/run.py test_purpose_named`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] test_purpose_named with the alias-aware scan, the planted-module case and a stub route for the picker  <- CURRENT
2. [ ] purpose through moonscale's picker and _ask (text when left out), then at the regen and foresight call sites
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:10:55Z created
- 2026-11-26T01:51:12Z batched into T-6778
## Follow-ups captured
- [ ] FEATURE: regen.py: the slice writes ran true before any module runs, so a partial result file passes the criterion check; file ran only when every leaf is in (f-0b828043 discovered)
- [ ] FIX: test_moons_scale KeepGrow fails (6 errors): the test's grow() lacks the _held keyword moonscale.py passes (TypeError), on trunk before T-7781 (f-65e36518 discovered)
- [ ] FEATURE: - moonscale.py:1987 — `spent` list unbounded (T-6451 residual) (f-bedc4c07 discovered)
