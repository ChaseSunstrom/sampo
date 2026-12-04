---
id: T-3011
type: FEATURE
tier: L
status: blocked
priority: normal
scope: []
depends_on: []
source: user
created: 2026-11-04T19:34:08Z
updated: 2026-12-04T00:57:12Z
---
# Big-model abilities on this box (60 GB RAM + 16 GB VRAM): (1) run a ~100B open MoE whole…
## Raw request
> Big-model abilities on this box (60 GB RAM + 16 GB VRAM): (1) run a ~100B open MoE whole with experts offloaded to RAM (candidates gpt-oss-120b, Qwen3-Next-80B-A3B, GLM-4.5-Air; 4-bit, about 45-60 GB on /models) through Ollama/llama.cpp and bench it on Louhi against the 27B, gemma 12B and the frontier arm; (2) lossless speed: speculative decoding with an EAGLE-style draft trained on the big model's own outputs; (3) verified compression, new: profile expert routing on Sampo's verified workloads, keep hot experts at higher precision, quantize cold ones to 2-3 bit or merge/prune them, in a loop that stops when Louhi held-out pass rate drops past a set margin, aiming for a copy that fits the GPU; (4) logit distillation of the big model into a 4-9B for the fast tier. User: 'what about you compacting those big models while keeping their abilities? you can create new tech to do this, don't just say it's impossible'
## Interpretation
Reading 1 (chosen): build the box-independent core of the big-model work as one new verb, sampo bigmodel, with three actions that run here with no model loaded: fit (will a ~100B MoE serve on 16 GB VRAM + 60 GB RAM with attention and shared weights on the GPU and routed experts in RAM, and how fast at best), route (expert-routing statistics from a routing log into hot and cold experts and a per-expert precision plan that targets a footprint), squeeze (the verified loop that walks that plan down and stops when the held-out pass rate drops past a margin). The real llama.cpp runs and Louhi benches stay measurable later through the same verbs and injected runners. Phases 2 (speculative decoding) and 4 and 5 (distillation, frontier MoEs) are follow-ups T-10488 and T-10489. Reading 2 (ruled out): download and run a 100B model tonight and bench it on Louhi, because local AI here is capped (never at 100 percent), nothing may be pulled by a lead, and 2 tok/s was already measured so a Smith run cannot finish; the tooling must be proven on fixtures first.
## Assumptions (confidence)
## Acceptance criteria
- [ ] sampo bigmodel fit reads a model catalog (name, total and active parameters, expert count, layers, bits) and a box (VRAM and RAM from nvidia-smi and /proc/meminfo, or flags), and prints per model fits-whole, expert-offload (dense and shared weights on the GPU, routed experts in RAM, with GB on each side) or cannot-serve, plus a bandwidth-bound upper tokens per second; it loads and pulls nothing — verify with `python3 plugin/tests/run.py test_bigmodel_fit`
- [ ] sampo bigmodel route LOG reads a routing log (JSONL of layer and chosen experts per token), reports per-expert hit share, marks hot and cold experts, and builds a precision plan (hot at 4 bit or more, cold at 2 to 3 bit, or merged or pruned when near zero) that meets a target footprint in GB or says it cannot — verify with `python3 plugin/tests/run.py test_bigmodel_route`
- [ ] sampo bigmodel squeeze PLAN walks the precision plan down step by step through an injected runner on held-out scenarios, records one row per step (footprint, pass, n, paired wins and losses, sign-test p, Wilson bound) in research/models/bigsqueeze.jsonl, and stops at the first step whose pass rate falls more than the margin (default 5 points) under the base, reporting the last kept step and whether it fits the GPU — verify with `python3 plugin/tests/run.py test_bigmodel_squeeze`
- [ ] sampo bigmodel is a registered verb with --help and a docs how-to naming the three actions and the follow-ups T-10488 and T-10489 — verify with `python3 plugin/tests/run.py test_bigmodel_cli`
- [ ] speculative decoding (EAGLE-style draft) and logit distillation into a 4-9B, plus the frontier-MoE phase 5, are filed as separate tasks T-10488 and T-10489 and named in the bigmodel docs how-to, so none of the four requested abilities is dropped — verify with `python3 plugin/tests/run.py test_bigmodel_cli`
## Non-goals
## Approach (options → choice → why)
Option 1: one module plugin/lib/sampo/bigmodel.py with fit, route and squeeze, pure functions over catalog, routing-log and gap-row fixtures plus an injected runner, rows in the state research dir; likely outcome: all three verbs testable here, real models plug in later. Option 2: use-what-exists: extend T-4318's sampo smaller verb (serve, pick, squeeze); likely outcome: smaller.py is not on trunk yet (T-4318 planned, children T-5217 and T-5220 open) so this would block on or collide with that work; reuse models.wilson_lower and callcards.sign_test for the stop rule instead and leave a note to unify with smaller squeeze when it lands. Option 3: do-less: only the fit planner; fails if: the user asked for compression with a held-out stop rule, and a footprint table alone does not move toward a copy that fits the GPU. Option 4: build all five phases as one task with real llama.cpp runs; fails if: needs hours of GPU and downloads of 50 GB and more, cannot pass a gate here, and blows past tier L. Choice 1 (70%): smallest slice that is real, testable offline, and carries the user's novel part (verified expert-level compression); the rest are filed as T-10488 and T-10489.
## Risks and rollback
Risk: bandwidth-bound tok/s is an upper bound, not a measurement (the 2.1 tok/s Ollama probe was layer-split); labelled as such. Risk: overlap with T-4318 smaller squeeze when it lands; unify then. Risk: a routing log needs a llama.cpp build that emits router choices; the verb takes any JSONL of that shape. Rollback: new module and verb only; delete the module, its tests and its cli line.
## Execution prompt
## Steps
1. [ ] failing tests first: test_bigmodel_fit (catalog fixture with a 120B MoE, an 80B MoE and a 12B dense on a 16 GB VRAM + 60 GB RAM box, expecting offload, offload and fits-whole, a too-big one cannot-serve), test_bigmodel_route (routing-log fixture with skewed experts), test_bigmodel_squeeze (fake runner whose pass rate holds then drops past the margin), test_bigmodel_cli  <- CURRENT
2. [ ] plugin/lib/sampo/bigmodel.py: fit (footprint split and bandwidth bound), route (hit shares, hot and cold, precision plan against a target GB), squeeze (injected runner loop, rows, stop rule using models.wilson_lower and callcards.sign_test); no Claude model called, no download, GPU lease via models._gpu_take only where a real runner is wired
3. [ ] register the verb in plugin/lib/sampo/cli.py, write the docs how-to (the three actions, how a real llama.cpp expert-offload server and Louhi gap rows plug in, the follow-ups), run the four tests plus sampo check --affected, then close with sampo task finish
## Resume here
## Docs impact
## Verification evidence
## Log
- 2026-11-04T19:34:08Z created
- 2026-11-04T19:35:48Z steer (user: 'if the smaller models work with that compression, we can try the humungous frontier open source ones down to one that's runnable on a single gpu like what I have'): phase 5, gated on phase 3 holding on the ~100B MoE (held-out pass rate within the margin at a footprint that fits): the largest open MoEs (DeepSeek-class ~670B, Kimi ~1T, GLM's largest) profiled by streaming weights from /models NVMe through llama.cpp mmap (slow is fine for routing statistics on a few thousand tokens of verified workloads), then the same verified prune/quantize loop to a 16 GB VRAM + 60 GB RAM footprint; report retained ability per scenario kind against the frontier arm
- 2026-11-04T20:15:22Z phase 1 probe: qwen3-next:80b (50 GB) under Ollama on 16 GB VRAM + RAM, host load ~40: load 140 s, prompt 5.2 tok/s, generation 2.1 tok/s (200 tokens), think:false ignored (it reasons in prose). Ollama splits whole layers, not experts; next: a quiet-host rerun, then llama.cpp-style expert offload (attention and shared weights on GPU, routed experts in RAM) before any Louhi bench, since 2 tok/s cannot finish a Smith run
- 2026-12-03T19:02:37Z split into M children T-10495 (fit), T-10496 (route), T-10497 (squeeze + docs); follow-ups T-10488, T-10489
- 2026-12-04T00:57:12Z blocked: split into M children T-10495 (fit), T-10496 (route), T-10497 (squeeze+docs); T-10495 is building in the user wave (lane-fast wf_6d4234eb-e87); the parent closes when its children land
## Follow-ups captured
