---
id: T-5216
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/smaller.py, plugin/lib/fmsmaller.py, plugin/lib/sampo/cli.py, plugin/tests/test_smaller_serve.py, docs/map/files-lib-4.md, MASTER.md]
depends_on: [T-3516, T-5214]
source: user
created: 2026-11-19T06:12:09Z
updated: 2026-11-26T01:51:17Z
parent: T-4318
big_key: serve
big_sig: 903b6c9f
harness_plan: big
batched_in: T-6787
---
# The serve probe home and footprint: each local profile size and VRAM share, and cannot-serve for a model too big for this box
## Raw request
> Child serve of T-4318 (Smaller and as able): The serve probe home and footprint: each local profile size and VRAM share, and cannot-serve for a model too big for this box
## Interpretation
T-4318's Design, the interfaces this child touches:
- interface: plugin/lib/sampo/smaller.py (shim plugin/lib/fmsmaller.py) holds the verb sampo smaller ACTION with actions serve, pick, squeeze and report; no action calls a Claude model; serve and squeeze call only loopback local servers, under the GPU lease models.py already keeps (_gpu_take, _gpu_give)
- note: external dependency: T-3516 (active lane) rewrites the MASTER.md module index and docs/map/files-lib-1.md; serve adds one MASTER.md bullet and variant one files-lib-1.md line, so each names T-3516 and merges as one line
- note: review (2026-11-18): serve was six files and about 350 lines, so it is split into serve (home and footprint) and speed (counters under the lease); the variant maker moved into models.py as its own child, which runs beside serve; the MASTER.md bullet is now in serve files instead of a widened scope
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo smaller serve writes one row per local profile with its size and VRAM share from Ollama api/tags and api/ps, records a model whose size passes card memory plus most of free RAM as cannot-serve without loading or pulling it, and the new module is shimmed and mapped — verify with `python3 plugin/tests/run.py test_smaller_serve test_docs test_rename_aliases`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] failing tests on a fake loopback Ollama (api/tags, api/ps), a fake nvidia-smi and meminfo, and an oversized model the fake server sees no load or pull request for; then smaller.py with the footprint rows and the sampo smaller serve verb in cli.py  <- CURRENT
2. [ ] the fmsmaller.py shim, its docs/map/files-lib-4.md entry and its one bullet under the MASTER.md plugin/lib modules index (test_docs, test_rename_aliases); T-3516 rewrites that index in its lane, so the bullet stays one line
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-19T06:12:09Z created
- 2026-11-19T06:19:17Z set depends_on=['T-3516', 'T-5214']
- 2026-11-26T01:51:17Z batched into T-6787
## Follow-ups captured
