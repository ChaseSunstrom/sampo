---
id: T-5217
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/models.py, plugin/tests/test_models_quant.py, docs/map/files-lib-1.md]
depends_on: [T-3516, T-5131]
source: user
created: 2026-11-19T06:12:09Z
updated: 2026-11-26T01:50:24Z
parent: T-4318
big_key: variant
big_sig: 86a6a74e
harness_plan: big
batched_in: T-6684
---
# Quantised variants an exam can run by name
## Raw request
> Child variant of T-4318 (Smaller and as able): Quantised variants an exam can run by name
## Interpretation
T-4318's Design, the interfaces this child touches:
- interface: plugin/lib/sampo/smaller.py (shim plugin/lib/fmsmaller.py) holds the verb sampo smaller ACTION with actions serve, pick, squeeze and report; no action calls a Claude model; serve and squeeze call only loopback local servers, under the GPU lease models.py already keeps (_gpu_take, _gpu_give)
- note: external dependency: T-3516 (active lane) rewrites the MASTER.md module index and docs/map/files-lib-1.md; serve adds one MASTER.md bullet and variant one files-lib-1.md line, so each names T-3516 and merges as one line
- note: review (2026-11-18): serve was six files and about 350 lines, so it is split into serve (home and footprint) and speed (counters under the lease); the variant maker moved into models.py as its own child, which runs beside serve; the MASTER.md bullet is now in serve files instead of a widened scope
## Assumptions (confidence)
## Acceptance criteria
- [ ] models.quant_variant makes BASE at a quantisation level with ollama create --quantize from an f16 or bf16 source only (an already quantised source refused, named, read from api/show), reuses a variant api/tags already lists, records it in FOREMAN_HOME/models-variants.json, and models.resolve finds it by name while profiles() and configured() never list it — verify with `python3 plugin/tests/run.py test_models_quant`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests with a fake ollama binary, a fake loopback api/show and api/tags and a temp FOREMAN_HOME: an f16 source made at q4_K_M, a q4 source refused, a listed variant reused, a resolve by name, a models.json profile of the same name winning, profiles() without the variant  <- CURRENT
2. [ ] models.quant_variant beside context_variant (the same Modelfile and argv shape, the same ModelError naming the manual command), the variants file read in resolve, and one fmmodels line in docs/map/files-lib-1.md
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:12:09Z created
- 2026-11-19T06:19:17Z set depends_on=['T-3516', 'T-5131']
- 2026-11-26T01:50:24Z batched into T-6684
## Follow-ups captured
