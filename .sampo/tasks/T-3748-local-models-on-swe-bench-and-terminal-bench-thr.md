---
id: T-3748
type: RESEARCH
tier: M
status: deferred
priority: normal
scope: []
depends_on: [T-3746,T-3747]
source: user
created: 2026-11-07T22:27:21Z
updated: 2026-11-17T15:11:53Z
revisit: 2026-11-24
---
# Local models on SWE-bench and Terminal-Bench through Sampo, and Sampo improved from what they do: every local profile here (qwen3.5:9b, qwen3.5-4b, lfm3:1.7b, kev 4b/9b, mimo-v2.6:9b, ornith:9b, gemma4:e4b, gpt-oss:20b) plus Haiku as the bar, through sampo bench swe and tbench; a failure taxonomy from the trajectories (sampo exam taxonomy); then rounds where each top failure class becomes a Sampo change (scaffold, prompt, tool-call adapter, calling card, guard hint), re-run as an A/B, kept only when it gains, until a round finds nothing
## Raw request
> Local models on SWE-bench and Terminal-Bench through Sampo, and Sampo improved from what they do: every local profile here (qwen3.5:9b, qwen3.5-4b, lfm3:1.7b, kev 4b/9b, mimo-v2.6:9b, ornith:9b, gemma4:e4b, gpt-oss:20b) plus Haiku as the bar, through sampo bench swe and tbench; a failure taxonomy from the trajectories (sampo exam taxonomy); then rounds where each top failure class becomes a Sampo change (scaffold, prompt, tool-call adapter, calling card, guard hint), re-run as an A/B, kept only when it gains, until a round finds nothing
## Interpretation
## Assumptions (confidence)
## Acceptance criteria
- [ ] a scorecard of every local profile and Haiku on the SWE and TB subsets (resolved %, steps, tokens, time, the top failure classes), kept in state and shown by sampo bench runs — verify with `python3 plugin/bin/sampo bench runs`
- [ ] at least one round of failure-class fixes landed, each with its A/B gain on the subset and a test pinning the behaviour, and the next round's list — verify with `python3 plugin/tests/run.py test_bench_swe test_bench_tbench`
## Non-goals
## Approach (options → choice → why)
## Risks and rollback
## Execution prompt
## Steps
1. [ ] baseline runs for every profile, niced and one model at a time on the GPU  <- CURRENT
2. [ ] taxonomy of the failures from trajectories
3. [ ] round 1: a change per top class, A/B on the subset, keep the gains
4. [ ] the scorecard and next round in the report
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-07T22:27:21Z created
- 2026-11-07T22:27:40Z steer (user): 'use them for what theyre made for, not just whatever'. Run each model only on the benchmarks its card says it's built for: SWE-bench and Terminal-Bench for the code and agent models (qwen3.5 4b/9b, gpt-oss:20b, mimo-v2.6, ornith, kev, judged by their cards), not LFM3 (its card: not for agentic coding; vendor numbers only as a note) or embedders. Every profile gets purpose tags from its card, and Sampo routes each job to a model made for it, then by score
- 2026-11-07T22:51:22Z steer (user): bench both the bare model and the model with Sampo's harness; the scorecard shows both and the delta per model. T-3746 and T-3747 add --harness bare|sampo (default both)
- 2026-11-15T06:37:59Z deferred: Benchmark runs (docker tasks plus local models) under a four-lane merge train and another project's builds at load 160 would be spoiled the way four exam packs were on 2026-11-13 (T-4618); and a focus mid-train leaves the train's lanes for hand closes (T-4692). Run it on a quiet machine after the train (revisit 2026-11-15)
- 2026-11-17T15:11:53Z deferred: weekly usage at 71% against the 75% floor, with kith sharing the half; the in-flight lands, closes and ship come first (revisit 2026-11-24)
## Follow-ups captured
