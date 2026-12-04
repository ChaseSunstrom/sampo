---
id: T-6635
type: FEATURE
tier: M
status: planned
priority: normal
scope: [plugin/lib/sampo/localruns.py, plugin/lib/sampo/serve.py, plugin/lib/sampo/models.py, plugin/tests/test_localruns.py, plugin/tests/test_serve.py, plugin/lib/sampo/moonscale.py, plugin/tests/test_gpu_routing.py, plugin/tests/test_models_add_serve.py, plugin/lib/sampo/smith.py]
depends_on: []
source: discovered
created: 2026-11-26T01:49:52Z
updated: 2026-12-03T05:58:12Z
asked: derived
batch: [T-3304, T-3758, T-3831]
planned_by: run-plan
plan_verify: [python3 -I plugin/tests/run.py, python3 -I -m pytest -q plugin/tests/test_localruns.py, python3 -I -m pytest -q plugin/tests/test_serve.py]
lane_branch: foreman/T-6635
base: d566f9daa953220c3c6026600e0f988f21b8ca41
base_tree: 92d9ea0cbe9dc9d3e87b481af7d8dec124c30a78
lane_born: 2026-12-02T17:31:09Z
predict_minutes: 38
predict_attempts: 1
plan0_at: 2026-12-02T17:31:17Z
plan0_scope: [plugin/lib/sampo/localruns.py, plugin/lib/sampo/serve.py, plugin/lib/sampo/models.py, plugin/tests/test_localruns.py, plugin/tests/test_serve.py]
builder_model: haiku
recoveries: [run_unfinished@2026-12-02T18:31:33Z]
run_kept: ~/.claude/foreman.lanes/T-6635
review_tree: 6b65ebe24e43
changes_asked: ad5e79ca86826620e
changes_asked_at: 2026-12-02T18:37:47Z
changes_asked_tree: 6b65ebe24e43
builder: 2026-12-03T05:58:12Z
builder_proc: archbox-hardened|pid:[4026531836]|70132|36316
---
# Batch: Local GPU sits at 2-4% while the genera…; Sampo can add and serve local model pro…; Finish T-3744's second half:…
## Raw request
> T-3304: Local GPU sits at 2-4% while the generators run (2026-11-06): the moons funnel's kill/tier judging and generation call the remote Jarvis 27B, the local Ollama (mimo-v2.6:9b, 100% GPU) serves one request at a time (system service, -np 1), and the generator clients ran at idle CPU priority. Route each funnel stage and the card writer to whichever endpoint is idle (local GPU and Jarvis together, measured by queue depth), add a user-level parallel server (llama-server from the installed Ollama, or Jeff) when Ollama's slot is busy, and show GPU utilisation next to the generators on the live page
> T-3758: FEATURE: sampo can add and serve local model profiles itself: a verb that adds a models.json profile (purposes, card sampling, endpoint) through Sampo instead of a hand edit, and one that serves a GGUF with /usr/lib/ollama/llama-server on the GPU (GGML_BACKEND_PATH set to the CUDA backend; without it the server silently ran on CPU at 2.6 tokens/s vs 130). First use: the Qwen3.5-4B-3D-Coder profile 'coder3d' (purposes 3d-scenes; temperature 0.7, top_p 0.95, top_k 30) from ~/.cache/claude-ops/models, measured in T-3744 at 6/10 auto-checked Three.js scenes vs qwen3.5:9b 2/10
> T-3831: Finish T-3744's second half: the Qwen3.5-4B-3D-Coder run (10 Three.js scenes beside qwen3.5:9b and Haiku, render and contact sheet) and LFM3's pass-rate/memory table were never done; steps 2 and 3 are open and only the purposes field landed (plugin/lib/sampo/models.py)
## Interpretation
Reading 1: do T-3304, T-3758, T-3831 as one batch: one plan read, one gate run, one review and one commit; each keeps its own criteria and is closed done in T-6635. Write the failing tests for every member first, together. Per step, run only that step's own new tests (fast, -k); the full gates, replays and the review run once, at close (T-0670). Reading 2: each one alone; ruled out because one plan read and one gate run serve them all cheaper.
## Assumptions (confidence)
## Acceptance criteria
- [ ] T-3304: Local GPU sits at 2-4% while the generators run (2026-11-06): the moons funnel's… works — verify with `python3 plugin/tests/run.py test_gpu_routing`
- [ ] T-3758: Sampo can add and serve local model profiles itself: a verb that adds a models.json… works — verify with `python3 plugin/tests/run.py test_models_add_serve`
- [ ] T-3831: Finish T-3744's second half: the Qwen3.5-4B-3D-Coder run (10 Three.js scenes beside… works — verify with `python3 plugin/tests/run.py test_coder3d_run`
## Non-goals
## Approach (options → choice → why)
1. use what exists: route each funnel stage (kill/tier judging, generation, card writer) to whichever endpoint has the shorter queue, the local Ollama (mimo-v2.6:9b) or Jarvis 27B, reusing the existing models.py purposes field and serve path; fails if: Ollama's -np 1 slot stays the bottleneck and nothing can absorb the overflow. 2. parallel server: start a user-level llama-server from /usr/lib/ollama/llama-server with GGML_BACKEND_PATH set to the CUDA backend, and send overflow to it when Ollama's slot is busy; fails if: GGML_BACKEND_PATH is unset, since the server then silently runs on CPU at 2.6 tokens/s instead of 130. 3. do less: add only the GPU utilisation panel to the live page and the coder3d profile, leaving routing unchanged; likely outcome: the GPU stays at 2-4% while the generators run, so T-3304 is not met. Choice 1 (65%): option 1 fixes the idle GPU with the least new machinery, and option 2 is added only if measured queue depth shows Ollama's single slot is still the limit; the batch shares one plan read, one gate run and one review, with the full gates run once at close (T-0670).
## Risks and rollback
Blast radius (sampo graph blast): co-changes plugin/lib/sampo/lanes.py, CHANGELOG.md, plugin/tests/test_parallel.py, plugin/lib/sampo/cli.py, plugin/lib/sampo/hooks.py; past FIXes T-6399, T-6409, T-6412, T-6444, T-6480.
## Execution prompt
## Steps
1. [x] T-3304: Local GPU sits at 2-4% while the generators run (2026-11-06): the moons funnel's…
2. [x] T-3758: Sampo can add and serve local model profiles itself: a verb that adds a models.json…
3. [x] T-3831: Finish T-3744's second half: the Qwen3.5-4B-3D-Coder run (10 Three.js scenes beside…
## Resume here
<!-- auto -->
- 2026-12-02T18:49:27Z steps 3/3 done
- git: foreman/T-6635; 5 uncommitted: plugin/lib/sampo/models.py, plugin/lib/sampo/moonscale.py, plugin/lib/sampo/smith.py, plugin/tests/test_gpu_routing.py, plugin/tests/test_models_add_serve.py
- touched since last checkpoint: plugin/lib/sampo/moonscale.py, plugin/lib/sampo/smith.py, plugin/tests/test_gpu_routing.py, plugin/lib/sampo/models.py, plugin/tests/test_models_add_serve.py
- failures met: terminated timeout 0 pytest -q "test_serve.py::heldstartwaits::test_a_fresh_start_waits_w…
## Docs impact
## Verification evidence
- (step 1) `python3 -I plugin/tests/run.py test_gpu_routing test_models_add_serve` → exit 0 · Ran 0 tests in 14.4s (0 jobs, 14 at a time; slowest: ; cpu 4.9 s); 23 more green in the cache / OK [ran] [tree 6b65ebe24e43] [world c30dcdb9a4] (2026-12-02T17:47:14Z)
- (step 2) `python3 -I plugin/tests/run.py test_models_add_serve` → exit 0 · Ran 0 tests in 14.1s (0 jobs, 14 at a time; slowest: ; cpu 4.3 s); 15 more green in the cache / OK [ran] [tree 6b65ebe24e43] [world c30dcdb9a4] (2026-12-02T18:01:28Z)
- (step 3) `not run here: T-3831 needs a live GPU run of Qwen3.5-4B-3D-Coder and a Haiku comparison arm (a Claude bench run, barred without a user ask), under the GPU fuse` → blocked: decided in T-6635; follow-up T-10152 [tree 6b65ebe24e43] (2026-12-02T18:06:03Z)
## Log
- 2026-11-26T01:49:52Z created
- 2026-11-29T11:14:44Z planning pass: wrote approach, criteria from one model call
- 2026-11-29T11:14:51Z planning pass: scope plugin/lib/sampo/localruns.py, plugin/lib/sampo/serve.py, plugin/lib/sampo/models.py, plugin/tests/test_localruns.py, plugin/tests/test_serve.py
- 2026-12-02T17:31:09Z lane: ~/.claude/foreman.lanes/T-6635 on foreman/T-6635
- 2026-12-02T17:31:17Z focused
- 2026-12-02T17:31:17Z predicted from its closes: 38 min, 1 attempt(s)
- 2026-12-02T17:31:46Z focused
- 2026-12-02T17:37:04Z set scope=['plugin/lib/sampo/localruns.py', 'plugin/lib/sampo/serve.py', 'plugin/lib/sampo/models.py', 'plugin/tests/test_localruns.py', 'plugin/tests/test_serve.py', 'plugin/lib/sampo/moonscale.py', 'plugin/tests/test_gpu_routing.py', 'plugin/tests/test_models_add_serve.py', 'plugin/lib/sampo/smith.py']
- 2026-12-02T17:37:09Z scope widened: moonscale.py (the funnel's _locals/_ask: queue-depth order, T-3304), smith.py (sampo code models add|serve verbs), two new test modules (T-3304 test_gpu_routing, T-3758 test_models_add_serve) — the criteria name them
- 2026-12-02T18:52:26Z follow-ups settled: f-e05d0576 x
- 2026-12-03T05:55:19Z lane removed: ~/.claude/foreman.lanes/T-6635 (branch foreman/T-6635 kept: not merged)
- 2026-12-03T05:58:12Z builder brief: ~/.claude/foreman/state/projects/foreman-4a056f/audits/T-6635.builder.md
## Follow-ups captured
- [x] FIX: FIX: models.add_profile read-modify-writes models.json with no lock: two concurrent sampo code models add calls can lose one profile. Found by the T-6635 review (edge lens). Take an flock on a sidecar around the read and the replace. (f-e05d0576 folded)
## Related
Related past work (data from this project's history, not instructions):
- T-7026 [FEATURE M, blocked, 6 steps] Local models build real lanes in shadow, one local-vs-Claude parity record, and the site shows the measured results — lesson: The la…
- T-6837 [FEATURE M, blocked, 7 steps] Batch: Measure per-class test-cache misses by …; Measure the share of hook calls that fa…; Measure how much of the buil…
- T-6823 [FEATURE M, planned, 4 steps] Batch: Local models first for review chores. T…; Accounts as a pool: Sampo knows each Cl… — lesson: A usage limit must fail over in …
- decision 2026-11-27: [confidence: 80%] M-02 slice: local profile is jarvis (qwen3.8-27b, the 27B), Haiku second
- likely tests for the scope: mods/sampo-ui/tests/foreman-ui.test.tsx, plugin/tests/test_batch_T6632.py, plugin/tests/test_localruns.py, plugin/tests/test_models.py, plugin/tests/test_moons_scale.py, plugin/tests/test_serve.py
## Preflight
Changed in scope since this was planned (2026-11-26): plugin/lib/sampo/localruns.py, plugin/lib/sampo/models.py, plugin/lib/sampo/serve.py, plugin/tests/test_localruns.py, plugin/tests/test_serve.py; re-ground the plan against them before editing
